"""
MathProg lexer (tokenleştirici).

Görevi: kaynak kod metnini token listesine dönüştürmek.
Bu, bir programlama dili uygulamasının ilk ve en temel aşamasıdır.

Örnek:
    "yaz 2 + 3.5"  ->  [PRINT, NUMBER(2), PLUS, NUMBER(3.5), NEWLINE, EOF]

Lexer el yazımıdır (regex kullanmaz); her karakter tek tek taranır.
Böylece hata mesajları satır/sütun bilgisiyle net verilebilir.
"""

from .errors import LexError
from .tokens import KEYWORDS, Token, TokenType

_DIGITS = "0123456789"

# Tek ve çift karakterli operatör tabloları
_TWO_CHAR_OPS = {
    "==": TokenType.EQEQ,
    "!=": TokenType.NEQ,
    "<=": TokenType.LE,
    ">=": TokenType.GE,
    # Eleman bazlı (MATLAB) — v0.4
    ".*": TokenType.DOTSTAR,
    "./": TokenType.DOTSLASH,
    ".^": TokenType.DOTCARET,
}
_ONE_CHAR_OPS = {
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.STAR,
    "/": TokenType.SLASH,
    "%": TokenType.PERCENT,
    "^": TokenType.CARET,
    "=": TokenType.EQ,
    "<": TokenType.LT,
    ">": TokenType.GT,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    ",": TokenType.COMMA,
    ";": TokenType.SEMI,
    ":": TokenType.COLON,
}

# Metin (string) kaçış dizileri
_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", '"': '"', "\\": "\\"}


class Lexer:
    """Kaynak kodu tarayıp token listesi üreten tarama motoru."""

    def __init__(self, source, filename="<kod>"):
        # Satır sonlarını birleştir (Windows \r\n dahil)
        self.source = source.replace("\r\n", "\n").replace("\r", "\n")
        self.filename = filename
        self.pos = 0       # imleç konumu (karakter dizisinde)
        self.line = 1      # mevcut satır numarası
        self.col = 1       # mevcut sütun numarası
        self.tokens = []

    # ---- yardımcılar -------------------------------------------------

    def _eof(self):
        return self.pos >= len(self.source)

    def _peek(self, adim=0):
        """İmleci oynatmadan ileriye bakar."""
        i = self.pos + adim
        return self.source[i] if i < len(self.source) else ""

    def _advance(self):
        """Bir karakter tüketir ve satır/sütun bilgisini günceller."""
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def _add(self, tip, deger):
        self.tokens.append(Token(tip, deger, self.line, self.col))

    def _error(self, mesaj, line=None, col=None, incomplete=False):
        hata = LexError(mesaj, line if line is not None else self.line,
                        col if col is not None else self.col)
        hata.incomplete = incomplete
        raise hata

    # ---- ana döngü ---------------------------------------------------

    def tokenize(self):
        """Kaynak kodun tamamını tarar ve token listesini döndürür."""
        while not self._eof():
            ch = self._peek()

            if ch == "\n":
                self._add(TokenType.NEWLINE, "\\n")
                self._advance()
            elif ch in " \t":
                self._advance()  # boşluklar atlanır
            elif ch == "#":
                self._skip_comment()
            elif ch in _DIGITS:
                self._read_number()
            elif ch == '"':
                self._read_string()
            elif ch.isalpha() or ch == "_":
                self._read_identifier()
            else:
                self._read_operator()

        self.tokens.append(Token(TokenType.EOF, None, self.line, self.col))
        return self.tokens

    # ---- alt tarama yöntemleri ---------------------------------------

    def _skip_comment(self):
        """# ile başlayan yorum satırlarını atlar (yeni satır hariç)."""
        while not self._eof() and self._peek() != "\n":
            self._advance()

    def _read_number(self):
        """Tam sayı veya ondalıklı sayı okur: 42, 3.14"""
        satir, sutun = self.line, self.col
        metin = ""
        while not self._eof() and self._peek() in _DIGITS:
            metin += self._advance()
        # Ondalık kısım: noktadan sonra en az bir rakam olmalı
        if self._peek() == "." and self._peek(1) in _DIGITS:
            metin += self._advance()  # '.'
            while not self._eof() and self._peek() in _DIGITS:
                metin += self._advance()
            deger = float(metin)
        else:
            deger = int(metin)  # tam sayı tam olarak korunur
        self.tokens.append(Token(TokenType.NUMBER, deger, satir, sutun))

    def _read_string(self):
        """Çift tırnaklı metin okur: "merhaba\\n" """
        satir, sutun = self.line, self.col
        self._advance()  # açılış tırnağı
        metin = ""
        while True:
            if self._eof():
                # Kullanıcı REPL'de yazmaya devam ediyor olabilir
                self._error("kapanmayan metin (çift tırnak bekleniyor)",
                            satir, sutun, incomplete=True)
            ch = self._advance()
            if ch == '"':
                break
            if ch == "\n":
                self._error("metin satır sonundan önce kapatılmalı",
                            satir, sutun)
            if ch == "\\":
                # Kaçış dizisi: \n \t \" \\
                if self._eof():
                    self._error("kapanmayan metin (kaçış dizisi yarım)",
                                satir, sutun, incomplete=True)
                esc = self._advance()
                metin += _ESCAPES.get(esc, esc)
            else:
                metin += ch
        self.tokens.append(Token(TokenType.STRING, metin, satir, sutun))

    def _read_identifier(self):
        """Tanımlayıcı veya anahtar kelime okur: toplam, fonk, yaz ..."""
        satir, sutun = self.line, self.col
        metin = ""
        while not self._eof() and (self._peek().isalnum() or self._peek() == "_"):
            metin += self._advance()
        # Önce birebir, sonra küçük harfle anahtar kelime tablosuna bak
        tip = KEYWORDS.get(metin) or KEYWORDS.get(metin.lower())
        if tip is not None:
            self.tokens.append(Token(tip, metin, satir, sutun))
        else:
            self.tokens.append(Token(TokenType.IDENT, metin, satir, sutun))

    def _read_operator(self):
        """Operatör ve ayracı okur; bilinmeyen karakterde hata verir."""
        satir, sutun = self.line, self.col
        iki = self._peek() + self._peek(1)
        if iki in _TWO_CHAR_OPS:
            self._advance()
            self._advance()
            self.tokens.append(Token(_TWO_CHAR_OPS[iki], iki, satir, sutun))
            return
        bir = self._peek()
        if bir in _ONE_CHAR_OPS:
            self._advance()
            self.tokens.append(Token(_ONE_CHAR_OPS[bir], bir, satir, sutun))
            return
        if bir == "!":
            self._error("'!' yalnızca '!=' (eşit değil) operatöründe kullanılır",
                        satir, sutun)
        self._error(f"geçersiz karakter {bir!r}", satir, sutun)
