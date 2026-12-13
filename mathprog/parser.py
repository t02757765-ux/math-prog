"""
MathProg parser (çözümleyici).

Görevi: lexer'ın ürettiği token listesini sözdizimi ağacına (AST)
dönüştürmek. Yöntem: özyinelemeli iniş (recursive descent) — her
sözdizimi kuralı için bir yöntem.

Sözdizimi özeti (EBNF benzeri):

    program      := (durum NEWLINE+)*
    durum        := fonk_tanimi | kosul | dongu | tekrar | dondur
                  | cik | devam | yaz | oku | atama | ifade_durumu
    fonk_tanimi  := "fonk" AD "(" [AD ("," AD)*] ")"
                    ( "=" ifade | NEWLINE+ blok "son" )
    kosul        := "eger" ifade NEWLINE+ blok
                    ( "degilse" "eger" ifade NEWLINE+ blok )*
                    ( "degilse" NEWLINE+ blok )? "son"
    dongu        := "dongu" ifade NEWLINE+ blok "son"
    tekrar       := "tekrar" ifade NEWLINE+ blok "son"
    blok         := durum*

    ifade        := mantik
    mantik       := karsilastirma (("ve"|"veya") karsilastirma)*
    karsilastirma:= kolon (("=="|"!="|"<"|"<="|">"|">=") kolon)?
    kolon        := toplama (":" toplama (":" toplama)?)?   (1:5, 1:2:9)
    toplama      := carpma (("+"|"-") carpma)*
    carpma       := isaret (("*"|"/"|"%") isaret)*
    isaret       := ("-"|"+") isaret | us
    us           := birincil ("^" isaret)?          (sağa bağlı)
    birincil     := SAYI | METIN | dogru | yanlis | AD "(" [ifade ("," ifade)*] ")"
                  | AD | "(" ifade ")"
                  | matris_ifadesi
    matris_ifadesi := ("matris"|"matrix") "(" satir (";" satir)* ")"
                  satır := ifade ("," ifade)*     örn. matris(1, 2; 3, 4)

Ek kurallar:
  * A(i, j) matris elemanı okur (1 tabanlı); A(i, j) = değer yazar.
"""

from . import ast_nodes as ast
from .errors import ParseError
from .tokens import TokenType


class Parser:
    """Token listesini alıp AST üreten özyinelemeli iniş çözümleyici."""

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # ---- token yönetimi ----------------------------------------------

    def peek(self):
        return self.tokens[self.pos]

    def previous(self):
        return self.tokens[self.pos - 1]

    def at_end(self):
        return self.peek().type == TokenType.EOF

    def advance(self):
        tok = self.peek()
        if not self.at_end():
            self.pos += 1
        return tok

    def check(self, *types):
        return self.peek().type in types

    def match(self, *types):
        """Eğer mevcut token türlerden biriyse tüketir, değilse None."""
        if self.check(*types):
            return self.advance()
        return None

    def expect(self, type_, mesaj):
        if self.check(type_):
            return self.advance()
        self._hata(mesaj)

    def match_newlines(self):
        n = 0
        while self.match(TokenType.NEWLINE):
            n += 1
        return n

    def expect_newline(self):
        """Durumlar arası satır sonu zorunluluğu (blok açan durumlar hariç)."""
        if self.match_newlines() == 0 and not self.check(
            TokenType.EOF, TokenType.END, TokenType.ELSE
        ):
            raise ParseError("yeni satır bekleniyor", self.peek().line, self.peek().col)

    def _hata(self, mesaj):
        """ParseError üretir. Hata noktadaysa (EOF) REPL 'incomplete' sayar."""
        hata = ParseError(mesaj, self.peek().line, self.peek().col)
        hata.incomplete = self.check(TokenType.EOF)
        raise hata

    # ---- program ve bloklar -------------------------------------------

    def parse(self):
        """Programın tamamını çözer."""
        stmts = []
        self.match_newlines()
        while not self.at_end():
            stmts.append(self.parse_statement())
            self.expect_newline()
            self.match_newlines()
        return ast.Program(stmts)

    def parse_block(self, *stop_tokens):
        """stop_tokens gelene kadar durumları toplar (son/degilse gibi)."""
        stmts = []
        self.match_newlines()
        while not self.at_end() and not self.check(*stop_tokens):
            stmts.append(self.parse_statement())
            self.expect_newline()
            self.match_newlines()
        return stmts

    # ---- durumlar -----------------------------------------------------

    def parse_statement(self):
        tok = self.peek()

        if tok.type == TokenType.FUNC:
            return self.parse_func()
        if tok.type == TokenType.IF:
            return self.parse_if()
        if tok.type == TokenType.WHILE:
            return self.parse_while()
        if tok.type == TokenType.REPEAT:
            return self.parse_repeat()
        if tok.type == TokenType.RETURN:
            self.advance()
            if self.check(TokenType.NEWLINE, TokenType.EOF,
                          TokenType.END, TokenType.ELSE):
                return ast.Return(None, tok.line)
            return ast.Return(self.parse_expr(), tok.line)
        if tok.type == TokenType.BREAK:
            self.advance()
            return ast.Break(tok.line)
        if tok.type == TokenType.CONTINUE:
            self.advance()
            return ast.Continue(tok.line)
        if tok.type == TokenType.PRINT:
            return self.parse_print()
        if tok.type == TokenType.ACIKLA:
            return self.parse_acikla()
        if tok.type == TokenType.INPUT:
            return self.parse_input()
        if tok.type == TokenType.IDENT:
            # Atama mı, yoksa ifade mi?  (IDENT '=' ise atama; '==' değil!)
            if self.tokens[self.pos + 1].type == TokenType.EQ:
                return self.parse_assign()
            if self.tokens[self.pos + 1].type == TokenType.LPAREN:
                # Çağrı olabilir; sonunda '=' varsa eleman atamasıdır:
                #   A(1, 2) = 5
                hedef = self.parse_or()
                if self.check(TokenType.EQ):
                    op = self.advance()
                    deger = self.parse_expr()
                    return ast.AtIndex(hedef, deger, op.line)
                return ast.ExprStatement(hedef, hedef.line)
            return self.parse_expr_statement()
        if tok.type in (TokenType.NUMBER, TokenType.STRING, TokenType.LPAREN,
                        TokenType.TRUE, TokenType.FALSE, TokenType.NOT,
                        TokenType.MINUS, TokenType.PLUS):
            return self.parse_expr_statement()

        self._hata(f"beklenmeyen ifade: {tok.value!r}")

    def parse_expr_statement(self):
        """İfadeyi değerlendirip sonucu atar (ör. yalnızca fonksiyon çağrısı)."""
        expr = self.parse_expr()
        return ast.ExprStatement(expr, expr.line)

    def parse_assign(self):
        ad = self.advance()          # IDENT
        self.expect(TokenType.EQ, "atama için '=' bekleniyor")
        deger = self.parse_expr()
        return ast.Assign(ad.value, deger, ad.line)

    def parse_print(self):
        tok = self.advance()         # yaz / print
        items = []
        if not self.check(TokenType.NEWLINE, TokenType.EOF,
                          TokenType.END, TokenType.ELSE):
            items.append(self.parse_expr())
            while self.match(TokenType.COMMA):
                items.append(self.parse_expr())
        return ast.Print(items, tok.line)

    def parse_acikla(self):
        """acikla ifade — ifade DEĞERLENDİRİLMEZ, adım adım anlatılır."""
        tok = self.advance()         # acikla / explain
        if self.check(TokenType.NEWLINE, TokenType.EOF,
                      TokenType.END, TokenType.ELSE):
            self._hata("acikla sonrası bir ifade bekleniyor")
        return ast.Acikla(self.parse_expr(), tok.line)

    def parse_input(self):
        tok = self.advance()         # oku / input
        prompt = None
        # Biçim 1: oku "Soru: ", degisken   Biçim 2: oku degisken
        if self.check(TokenType.STRING) and \
                self.tokens[self.pos + 1].type == TokenType.COMMA:
            prompt = self.advance().value
            self.expect(TokenType.COMMA, "',' bekleniyor")
        ad = self.expect(TokenType.IDENT, "oku sonrası değişken adı bekleniyor")
        return ast.Input(ad.value, prompt, tok.line)

    def parse_func(self):
        self.advance()               # fonk / fn
        ad = self.expect(TokenType.IDENT, "fonk sonrası fonksiyon adı bekleniyor")
        self.expect(TokenType.LPAREN, "fonksiyon adından sonra '(' bekleniyor")
        params = []
        if not self.check(TokenType.RPAREN):
            p = self.expect(TokenType.IDENT, "parametre adı bekleniyor")
            params.append(p.value)
            while self.match(TokenType.COMMA):
                p = self.expect(TokenType.IDENT, "parametre adı bekleniyor")
                params.append(p.value)
        self.expect(TokenType.RPAREN, "')' bekleniyor")

        if self.match(TokenType.EQ):
            # Tek satırık gövde:  fonk kare(x) = x ^ 2
            expr = self.parse_expr()
            body = [ast.Return(expr, expr.line)]
        else:
            # Blok gövde:  fonk f(x)  ...  son
            if self.match_newlines() == 0:
                self._hata("fonksiyon gövdesi için yeni satır veya '=' bekleniyor")
            body = self.parse_block(TokenType.END)
            self.expect(TokenType.END, "fonk bloğu 'son' ile kapatılmalı")
        return ast.FuncDef(ad.value, params, body, ad.line)

    def parse_if(self):
        """eger ... [degilse eger ...]* [degilse ...] son  zincirini çözer."""
        self.advance()               # eger / if
        return self.parse_if_tail()

    def parse_if_tail(self):
        """Koşul + gövde + (degilse zinciri). Zincirin 'son'unu tek yerde tüketir."""
        kosul = self.parse_expr()
        if self.match_newlines() == 0:
            self._hata("koşul sonrası yeni satır bekleniyor")
        govde = self.parse_block(TokenType.END, TokenType.ELSE)

        else_govde = []
        if self.match(TokenType.ELSE):
            if self.match(TokenType.IF):
                # degilse eger ...  -> iç içe If düğümü
                else_govde = [self.parse_if_tail()]
            else:
                if self.match_newlines() == 0:
                    self._hata("degilse sonrası yeni satır bekleniyor")
                else_govde = self.parse_block(TokenType.END)
                self.expect(TokenType.END, "eger bloğu 'son' ile kapatılmalı")
        else:
            self.expect(TokenType.END, "eger bloğu 'son' ile kapatılmalı")

        return ast.If(kosul, govde, else_govde, kosul.line)

    def parse_while(self):
        tok = self.advance()         # dongu / while
        kosul = self.parse_expr()
        if self.match_newlines() == 0:
            self._hata("koşul sonrası yeni satır bekleniyor")
        govde = self.parse_block(TokenType.END)
        self.expect(TokenType.END, "dongu bloğu 'son' ile kapatılmalı")
        return ast.While(kosul, govde, tok.line)

    def parse_repeat(self):
        tok = self.advance()         # tekrar / repeat
        sayac = self.parse_expr()
        if self.match_newlines() == 0:
            self._hata("sayı sonrası yeni satır bekleniyor")
        govde = self.parse_block(TokenType.END)
        self.expect(TokenType.END, "tekrar bloğu 'son' ile kapatılmalı")
        return ast.Repeat(sayac, govde, tok.line)

    # ---- ifadeler (öncelik merdiveni) ---------------------------------

    def parse_expr(self):
        """En düşük öncelik: eşitlik (`=`). Yalnızca coz/acikla içinde anlamlıdır."""
        sol = self.parse_or()
        if self.check(TokenType.EQ):
            op = self.advance()
            sag = self.parse_or()
            return ast.Esitlik(sol, sag, op.line)
        return sol

    def parse_or(self):
        """veya / or — en düşük öncelikli mantık operatörü"""
        sol = self.parse_and()
        while self.check(TokenType.OR):
            op = self.advance()
            sag = self.parse_and()
            sol = ast.Binary("veya", sol, sag, op.line)
        return sol

    def parse_and(self):
        """ve / and"""
        sol = self.parse_not()
        while self.check(TokenType.AND):
            op = self.advance()
            sag = self.parse_not()
            sol = ast.Binary("ve", sol, sag, op.line)
        return sol

    def parse_not(self):
        """degil / not — tekli mantık operatörü"""
        if self.check(TokenType.NOT):
            op = self.advance()
            return ast.Unary("degil", self.parse_not(), op.line)
        return self.parse_comparison()

    def parse_comparison(self):
        """Karşılaştırmalar zincirlenemez: 1 < 2 < 3 geçersizdir."""
        sol = self.parse_colon()
        if self.check(TokenType.EQEQ, TokenType.NEQ, TokenType.LT,
                      TokenType.LE, TokenType.GT, TokenType.GE):
            op = self.advance()
            sag = self.parse_colon()
            if self.check(TokenType.EQEQ, TokenType.NEQ, TokenType.LT,
                          TokenType.LE, TokenType.GT, TokenType.GE):
                self._hata("karşılaştırmalar zincirlenemez; 've' kullanın")
            return ast.Binary(op.value, sol, sag, op.line)
        return sol

    def parse_colon(self):
        """MATLAB kolonu (v0.4): 1:5 veya 1:2:9 → kolon(1, 5) çağrısı.

        Öncelik: aritmetikten zayıf, karşılaştırmadan güçlü (MATLAB ile aynı).
        """
        sol = self.parse_additive()
        if self.check(TokenType.COLON):
            parcalar = [sol]
            while self.match(TokenType.COLON):
                parcalar.append(self.parse_additive())
            if len(parcalar) > 3:
                self._hata("kolon en fazla iki nokta alır: "
                           "bas:bit veya bas:adim:bit")
            return ast.Call("kolon", parcalar, sol.line)
        return sol

    def parse_additive(self):
        sol = self.parse_multiplicative()
        while self.check(TokenType.PLUS, TokenType.MINUS):
            op = self.advance()
            sag = self.parse_multiplicative()
            sol = ast.Binary(op.value, sol, sag, op.line)
        return sol

    def parse_multiplicative(self):
        sol = self.parse_carpan()
        while True:
            if self.check(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT,
                          TokenType.DOTSTAR, TokenType.DOTSLASH):
                op = self.advance()
                sag = self.parse_carpan()
                sol = ast.Binary(op.value, sol, sag, op.line)
            else:
                break
        return sol

    def parse_carpan(self):
        """Örtük çarpım (juxtaposition): 2x, 2(x+1), (x+1)(x-1), 120 km.

        * ve / 'den SIKI bağlanır — birim cebri için kritik:
        120 km / 1.5 sa = (120*km) / (1.5*sa),  sol-birleşik (120*km/1.5)*sa DEĞİL.
        Üs (^) her çarpanın içinde daha sıkı kalır: 2x^2 = 2*(x^2).
        """
        sol = self.parse_unary()
        while self.check(TokenType.IDENT, TokenType.NUMBER, TokenType.LPAREN):
            sag = self.parse_unary()
            sol = ast.Binary("*", sol, sag, sol.line)
        return sol

    def parse_unary(self):
        """Tekli eksi/artı ve 'degil' dışarıda; üs operatöründen düşük öncelikli."""
        if self.check(TokenType.MINUS, TokenType.PLUS):
            op = self.advance()
            return ast.Unary(op.value, self.parse_unary(), op.line)
        return self.parse_power()

    def parse_power(self):
        """^ sağa bağlıdır: 2^3^2 = 2^(3^2). Üs tarafı tekli eksi alabilir: 2^-1

        .^ eleman bazlı üs (v0.4) aynı öncelikte: A .^ 2
        """
        sol = self.parse_primary()
        if self.match(TokenType.CARET):
            sag = self.parse_unary()
            return ast.Binary("^", sol, sag, sol.line)
        if self.match(TokenType.DOTCARET):
            sag = self.parse_unary()
            return ast.Binary(".^", sol, sag, sol.line)
        return sol

    def parse_primary(self):
        tok = self.peek()

        if self.match(TokenType.NUMBER):
            return ast.Number(tok.value, tok.line)
        if self.match(TokenType.STRING):
            return ast.String(tok.value, tok.line)
        if self.match(TokenType.TRUE):
            return ast.Bool(True, tok.line)
        if self.match(TokenType.FALSE):
            return ast.Bool(False, tok.line)

        if self.match(TokenType.LPAREN):
            expr = self.parse_expr()
            self.expect(TokenType.RPAREN, "parantez ')' ile kapatılmalı")
            return expr

        if self.match(TokenType.IDENT):
            if self.match(TokenType.LPAREN):
                # Matris ifadesi: matris(1, 2; 3, 4) — ';' satırları ayırır
                if tok.value in ("matris", "matrix"):
                    dugum = self._parse_matris(tok)
                    # Zincirleme çağrı: matris(1, 2)(1, 2) → eleman okuma
                    while self.check(TokenType.LPAREN):
                        self.advance()
                        args2 = []
                        if not self.check(TokenType.RPAREN):
                            args2.append(self.parse_expr())
                            while self.match(TokenType.COMMA):
                                args2.append(self.parse_expr())
                        self.expect(TokenType.RPAREN, "')' bekleniyor")
                        dugum = ast.CallExpr(dugum, args2, tok.line)
                    return dugum
                # Fonksiyon çağrısı
                args = []
                if not self.check(TokenType.RPAREN):
                    args.append(self.parse_expr())
                    while self.match(TokenType.COMMA):
                        args.append(self.parse_expr())
                self.expect(TokenType.RPAREN, "fonksiyon çağrısı ')' ile kapatılmalı")
                dugum = ast.Call(tok.value, args, tok.line)
                # Zincirleme çağrı: turev(f)(2) — sonuç yine çağrılabilir
                while self.check(TokenType.LPAREN):
                    self.advance()
                    args2 = []
                    if not self.check(TokenType.RPAREN):
                        args2.append(self.parse_expr())
                        while self.match(TokenType.COMMA):
                            args2.append(self.parse_expr())
                    self.expect(TokenType.RPAREN, "')' bekleniyor")
                    dugum = ast.CallExpr(dugum, args2, tok.line)
                return dugum
            return ast.Variable(tok.value, tok.line)

        self._hata(f"ifade bekleniyor, ancak {tok.value!r} bulundu")

    def _parse_matris(self, tok):
        """matris(a, b; c, d) — ';' satırları ayırır, ',' elemanları.

        Tek satır: matris(1, 2, 3) → 1×3
        Tek sütun: matris(1; 2; 3) → 3×1
        """
        satirlar = []
        satir = [self.parse_expr()]
        while True:
            if self.match(TokenType.COMMA):
                satir.append(self.parse_expr())
            elif self.match(TokenType.SEMI):
                satirlar.append(satir)
                satir = []
                satir.append(self.parse_expr())
            else:
                break
        satirlar.append(satir)
        self.expect(TokenType.RPAREN, "matris ')' ile kapatılmalı")
        return ast.MatrisLit(satirlar, tok.line)
