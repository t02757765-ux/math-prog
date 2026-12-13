"""
MathProg yorumlayıcısı (interpreter).

Görevi: parser'ın ürettiği AST'yi yürütmek. Yöntem: ağaç yürüme
(tree walking) — her AST düğümü için bir yöntem çağrılır.

Temel bileşenler:
  - Environment  : değişken tabloları (iç içe kapsamlar, lexical scope)
  - Builtin      : yerleşik fonksiyonlar (sqrt, sin, log ...)
  - Function     : kullanıcının 'fonk' ile tanımladığı fonksiyonlar
  - Sembolik ifadeler: sembolik.py'den Ifade düğümleri — turev, integral,
    coz gibi formlar ham AST'yi yakalayıp sembolik motora iletir
  - BreakSignal / ContinueSignal / ReturnSignal :
        döngü ve fonksiyon kontrol akışı için özel istisnalar

Dilin çalışma kuralları:
  - Sayılar Python int/float/Fraction'dır; 'dogru'/'yanlis' bool'dur.
  - '+' metinleri birleştirir; '*' metni çoğaltır ("a"*3 = "aaa").
  - 've'/'veya' kısa devre çalışır ve bool döndürür.
  - 'dondur' yalnızca fonksiyon gövdesinde kullanılabilir.
  - Sembolik formlar (turev, coz, acikla ...) argümanlarını DEĞERLENDİRMEZ;
    ham AST'yi sembolik ifadeye çevirir: turev(x^3 - 2x) çalışır.
"""

import math
from fractions import Fraction

from . import ast_nodes as ast
from . import cizim
from . import sembolik as sm
from .errors import EvalError
from .matrisler import Matris, MatrisHatasi, matris_metni


# ---- kontrol akışı sinyalleri ----------------------------------------

class BreakSignal(Exception):
    """'cik' çalıştırıldığında fırlatılır; döngü yakalar."""


class ContinueSignal(Exception):
    """'devam' çalıştırıldığında fırlatılır; döngü yakalar."""


class ReturnSignal(Exception):
    """'dondur' çalıştırıldığında fırlatılır; fonksiyon çağrısı yakalar."""

    def __init__(self, value):
        self.value = value


# ---- ortamlar (kapsamlar) --------------------------------------------

class Environment:
    """Değişken tablosu. parent ile iç içe kapsamlar oluşturulur."""

    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def _bul(self, name):
        env = self
        while env is not None:
            if name in env.vars:
                return env.vars[name]
            env = env.parent
        return None

    def get(self, name):
        """Değişkeni bu kapsamlar zincirinde arar; yoksa None döndürür."""
        return self._bul(name)

    def set(self, name, value):
        """Değişken varsa bulunduğu kapsama yazar, yoksa bu kapsama ekler."""
        env = self
        while env is not None:
            if name in env.vars:
                env.vars[name] = value
                return
            env = env.parent
        self.vars[name] = value


# ---- fonksiyon değerleri ---------------------------------------------

class Builtin:
    """Yerleşik fonksiyon sarmalayıcısı."""

    def __init__(self, name, min_args, max_args, fn):
        self.name = name
        self.min_args = min_args
        self.max_args = max_args   # None = sınırsız
        self.fn = fn


class Function:
    """Kullanıcının tanımladığı fonksiyon (kapanış ortamı ile saklanır)."""

    def __init__(self, name, params, body, closure):
        self.name = name
        self.params = params
        self.body = body
        self.closure = closure   # tanım ortamı (lexical scope)


# ---- yardımcılar ------------------------------------------------------

def format_value(v):
    """Değeri ekrana yazdırılacak metne çevirir."""
    if v is None:
        return "bos"
    if isinstance(v, bool):
        return "doğru" if v else "yanlış"
    if isinstance(v, sm.Ifade):
        return sm.metin(v)
    if isinstance(v, sm.CozumListesi):
        return _cozum_metni(v)
    if isinstance(v, Fraction):
        return f"{v.numerator}/{v.denominator}" if v.denominator != 1 else str(v.numerator)
    if isinstance(v, Matris):
        return matris_metni(v)
    if isinstance(v, float) and v.is_integer():
        return str(int(v))   # 5.0 -> 5  (matematik dostu çıktı)
    return str(v)


def _cozum_metni(c):
    if c.notlar and not c.degerler:
        return "; ".join(c.notlar)
    if len(c.degerler) == 1:
        return f"{c.degisken} = {sm.metin(c.degerler[0])}"
    degerler = ", ".join(sm.metin(d) for d in c.degerler)
    return f"{c.degisken} = {degerler}"


def _truthy(v):
    """Mantık testi için gerçeklik değeri."""
    if v is None:
        return False
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float, Fraction)):
        return v != 0
    if isinstance(v, str):
        return len(v) > 0
    return True


# Sembolik motorla eşleşen yerleşik fonksiyon adları (ham AST dönüşümü için)
_SEMBOLIK_FONK = {
    "sin": "sin", "cos": "cos", "tan": "tan",
    "asin": "asin", "acos": "acos", "atan": "atan",
    "ln": "ln", "log": "log", "exp": "exp",
    "karekok": "sqrt", "sqrt": "sqrt",
}

# Ham AST yakalayan sembolik formlar
_SEMBOLIK_FORMLAR = {
    "turev", "integral", "coz", "sadelestir", "genislet", "carpanla",
    "limit", "seri", "yerineKoy", "sayisal", "guzel", "latex",
}

# Çizim formları (v0.3): ilk argümanı serbest bırakır — ciz(x^2, -3, 3)
_CIZIM_FORMLAR = {
    "ciz", "plot", "cizNokta", "scatter", "cubuk", "bar",
    "cizKaydet", "savefig",
}


class Interpreter:
    """AST'yi yürüten ana sınıf.

    input_fn      : kullanıcıdan satır okuma fonksiyonu (testlerde sahtelenebilir)
    output_fn     : çıktı yazma fonksiyonu (testlerde sahtelenebilir)
    etkilesimli   : REPL modu — ifade ifadeleri güzel (2D) gösterilir
    """

    def __init__(self, input_fn=None, output_fn=None, etkilesimli=False):
        self.globals = Environment()
        self.input_fn = input_fn or input
        self.output_fn = output_fn or print
        self.etkilesimli = etkilesimli
        self.builtins = _make_builtins()

    # ---- yardımcılar -------------------------------------------------

    def _emit(self, metin, end="\n"):
        self.output_fn(metin, end=end)

    def _error(self, mesaj, line):
        raise EvalError(mesaj, line)

    def _check_num(self, v, line, op):
        """Sayısal operatörler için bool olmayan sayı bekler."""
        if isinstance(v, bool) or not isinstance(v, (int, float, Fraction)):
            self._error(f"'{op}' operatörü sayı bekler, ancak "
                        f"{format_value(v)} bulundu", line)
        return v

    # ---- program çalıştırma ------------------------------------------

    def run(self, program):
        try:
            for stmt in program.statements:
                self.exec_stmt(stmt, self.globals)
        except ReturnSignal:
            raise EvalError("'dondur' yalnızca fonksiyon gövdesinde kullanılabilir")
        except BreakSignal:
            raise EvalError("'cik' yalnızca dongu/tekrar içinde kullanılabilir")
        except ContinueSignal:
            raise EvalError("'devam' yalnızca dongu/tekrar içinde kullanılabilir")

    def exec_block(self, stmts, env):
        for stmt in stmts:
            self.exec_stmt(stmt, env)

    # ---- durumlar -----------------------------------------------------

    def exec_stmt(self, stmt, env):
        if isinstance(stmt, ast.Assign):
            env.set(stmt.name, self.eval_expr(stmt.value, env))
        elif isinstance(stmt, ast.Print):
            parcalar = [format_value(self.eval_expr(i, env)) for i in stmt.items]
            self._emit(" ".join(parcalar))
        elif isinstance(stmt, ast.Input):
            if stmt.prompt is not None:
                self._emit(stmt.prompt, end="")
            try:
                deger = self.input_fn("")
            except EOFError:
                self._error("girdi bekleniyordu ancak giriş sona erdi", stmt.line)
            try:
                if "." in deger.strip():
                    deger = float(deger.strip())
                else:
                    deger = int(deger.strip())
            except (ValueError, AttributeError):
                pass
            env.set(stmt.name, deger)
        elif isinstance(stmt, ast.FuncDef):
            env.set(stmt.name, Function(stmt.name, stmt.params, stmt.body, env))
        elif isinstance(stmt, ast.If):
            kosul = self.eval_expr(stmt.condition, env)
            if isinstance(kosul, (sm.Ifade, sm.CozumListesi)):
                self._error("koşullar sembolik olamaz; sayisal(...) ile değerlendirin",
                            stmt.line)
            if _truthy(kosul):
                self.exec_block(stmt.body, env)
            else:
                self.exec_block(stmt.else_body, env)
        elif isinstance(stmt, ast.While):
            self._exec_while(stmt, env)
        elif isinstance(stmt, ast.Repeat):
            self._exec_repeat(stmt, env)
        elif isinstance(stmt, ast.Return):
            deger = self.eval_expr(stmt.value, env) if stmt.value is not None else None
            raise ReturnSignal(deger)
        elif isinstance(stmt, ast.Break):
            raise BreakSignal()
        elif isinstance(stmt, ast.Continue):
            raise ContinueSignal()
        elif isinstance(stmt, ast.Acikla):
            try:
                self._acikla(stmt.expr, env)
            except ValueError as e:
                self._error(str(e), stmt.line)
        elif isinstance(stmt, ast.ExprStatement):
            deger = self.eval_expr(stmt.expr, env)
            # REPL'de sembolik sonuçlar güzel (2D) gösterilir — CAS hissi
            if self.etkilesimli and isinstance(deger, (sm.Ifade, sm.CozumListesi)):
                if isinstance(deger, sm.Ifade):
                    self._emit(sm.guzel_metin(deger))
                else:
                    self._emit(_cozum_metni(deger))
        elif isinstance(stmt, ast.AtIndex):
            self._indeks_atama(stmt, env)
        else:
            self._error(f"bilinmeyen durum: {type(stmt).__name__}", 0)

    def _exec_while(self, stmt, env):
        while True:
            kosul = self.eval_expr(stmt.condition, env)
            if isinstance(kosul, (sm.Ifade, sm.CozumListesi)):
                self._error("koşullar sembolik olamaz", stmt.line)
            if not _truthy(kosul):
                break
            try:
                self.exec_block(stmt.body, env)
            except BreakSignal:
                break
            except ContinueSignal:
                continue

    def _exec_repeat(self, stmt, env):
        n = self.eval_expr(stmt.count, env)
        self._check_num(n, stmt.line, "tekrar")
        if n != int(n):
            self._error("tekrar sayısı tam sayı olmalı", stmt.line)
        n = int(n)
        if n < 0:
            self._error("tekrar sayısı negatif olamaz", stmt.line)
        for _ in range(n):
            try:
                self.exec_block(stmt.body, env)
            except BreakSignal:
                break
            except ContinueSignal:
                continue

    # ---- ifadeler ------------------------------------------------------

    def eval_expr(self, expr, env):
        if isinstance(expr, ast.Number):
            return expr.value
        if isinstance(expr, ast.String):
            return expr.value
        if isinstance(expr, ast.Bool):
            return expr.value
        if isinstance(expr, ast.Variable):
            return self._get_variable(expr.name, env, expr.line)
        if isinstance(expr, ast.Esitlik):
            self._error("denklemler yalnızca coz() veya acikla() içinde kullanılabilir",
                        expr.line)
        if isinstance(expr, ast.Unary):
            return self._eval_unary(expr, env)
        if isinstance(expr, ast.Binary):
            return self._eval_binary(expr, env)
        if isinstance(expr, ast.Call):
            return self._eval_call(expr, env)
        if isinstance(expr, ast.CallExpr):
            return self._eval_call_expr(expr, env)
        if isinstance(expr, ast.MatrisLit):
            return self._eval_matris(expr, env)
        self._error(f"bilinmeyen ifade: {type(expr).__name__}", getattr(expr, "line", 0))

    def _get_variable(self, name, env, line):
        deger = env.get(name)
        if deger is not None:
            return deger
        if name in self.builtins:
            return self.builtins[name]
        self._error(f"tanımsız değişken: '{name}'", line)

    def _eval_unary(self, expr, env):
        v = self.eval_expr(expr.operand, env)
        if expr.op == "-":
            if isinstance(v, sm.Ifade):
                return sm.neg(v)
            return -self._check_num(v, expr.line, "-")
        if expr.op == "+":
            return self._check_num(v, expr.line, "+")
        if expr.op == "degil":
            return not _truthy(v)
        self._error(f"bilinmeyen tekli operatör: {expr.op}", expr.line)

    def _eval_binary(self, expr, env):
        op = expr.op

        # Kısa devre mantık operatörleri
        if op == "ve":
            return _truthy(self.eval_expr(expr.left, env)) and \
                _truthy(self.eval_expr(expr.right, env))
        if op == "veya":
            return _truthy(self.eval_expr(expr.left, env)) or \
                _truthy(self.eval_expr(expr.right, env))

        sol = self.eval_expr(expr.left, env)
        sag = self.eval_expr(expr.right, env)
        line = expr.line

        # Matris operandlar: doğrusal cebir işlemleri (v0.3)
        if isinstance(sol, Matris) or isinstance(sag, Matris):
            return self._matris_operator(op, sol, sag, line)

        # Sembolik operandlar: işlem sembolik motora devredilir
        if isinstance(sol, sm.Ifade) or isinstance(sag, sm.Ifade):
            return self._sembolik_operator(op, sol, sag, line)

        if op == "+":
            if isinstance(sol, bool) or isinstance(sag, bool):
                self._error("'+' operatöründe bool kullanılamaz", line)
            if isinstance(sol, (int, float, Fraction)) and isinstance(sag, (int, float, Fraction)):
                return sol + sag
            if isinstance(sol, str) and isinstance(sag, str):
                return sol + sag
            self._error("'+' yalnızca sayı+sayı veya metin+metin olabilir", line)

        if op == "-":
            return self._check_num(sol, line, op) - self._check_num(sag, line, op)
        if op == "*":
            if isinstance(sol, str) and isinstance(sag, (int, float, Fraction)) and not isinstance(sag, bool):
                return sol * int(sag)
            if isinstance(sag, str) and isinstance(sol, (int, float, Fraction)) and not isinstance(sol, bool):
                return sag * int(sol)
            return self._check_num(sol, line, op) * self._check_num(sag, line, op)
        if op == "/":
            self._check_num(sol, line, op)
            self._check_num(sag, line, op)
            if sag == 0:
                self._error("sıfıra bölme!", line)
            return sol / sag
        if op == "%":
            self._check_num(sol, line, op)
            self._check_num(sag, line, op)
            if sag == 0:
                self._error("sıfıra bölme (mod alma)", line)
            return sol % sag
        if op == "^":
            return self._check_num(sol, line, op) ** self._check_num(sag, line, op)

        if op in ("==", "!="):
            esit = _values_equal(sol, sag)
            return esit if op == "==" else not esit

        if op in ("<", "<=", ">", ">="):
            ikisi_sayi = isinstance(sol, (int, float, Fraction)) and \
                isinstance(sag, (int, float, Fraction))
            ikisi_metin = isinstance(sol, str) and isinstance(sag, str)
            if isinstance(sol, bool) or isinstance(sag, bool):
                self._error("bool değerler karşılaştırılamaz", line)
            if not (ikisi_sayi or ikisi_metin):
                self._error("karşılaştırma iki sayı ya da iki metin ister", line)
            if op == "<":
                return sol < sag
            if op == "<=":
                return sol <= sag
            if op == ">":
                return sol > sag
            return sol >= sag

        self._error(f"bilinmeyen operatör: {op}", line)

    def _sembolik_operator(self, op, sol, sag, line):
        """Sembolik değerler üzerinde + - * / ^ ve == işlemleri."""
        if op in ("+", "-", "*", "/", "^"):
            try:
                a, b = sm.cevir(sol), sm.cevir(sag)
                if op == "+":
                    return sm.topla(a, b)
                if op == "-":
                    return sm.topla(a, sm.neg(b))
                if op == "*":
                    return sm.carp(a, b)
                if op == "/":
                    return sm.bolme(a, b)
                return sm.us_al(a, b)
            except ValueError as e:
                self._error(str(e), line)
        if op in ("==", "!="):
            esit = sm.metin(sm.cevir(sol)) == sm.metin(sm.cevir(sag))
            return esit if op == "==" else not esit
        self._error(f"'{op}' sembolik ifadelerle karşılaştırılamaz; sayisal(...) kullanın", line)

    def _eval_call(self, expr, env):
        # 1) Sembolik formlar: argümanlar ham AST olarak yakalanır
        if expr.name in _SEMBOLIK_FORMLAR:
            return self._sembolik_form(expr, env)

        # 1b) Çizim formları: ciz(x^2, -3, 3) — ilk argüman serbesttir
        if expr.name in _CIZIM_FORMLAR:
            return self._cizim_form(expr, env)

        hedef = self._get_variable(expr.name, env, expr.line)

        # 2) Sembolik ifade çağrısı: f(2) -> yerine koyma
        if isinstance(hedef, sm.Ifade):
            return self._sembolik_cagri(hedef, expr, env)

        args = [self.eval_expr(a, env) for a in expr.args]

        if isinstance(hedef, Builtin):
            if len(args) < hedef.min_args or \
                    (hedef.max_args is not None and len(args) > hedef.max_args):
                beklenen = f"{hedef.min_args}" if hedef.max_args == hedef.min_args \
                    else f"{hedef.min_args}-{hedef.max_args}"
                self._error(f"'{hedef.name}' {beklenen} argüman alır, "
                            f"{len(args)} verildi", expr.line)
            try:
                return hedef.fn(*args)
            except MatrisHatasi as e:
                self._error(str(e), expr.line)
            except (ValueError, OverflowError, ZeroDivisionError, TypeError):
                self._error(f"'{hedef.name}' için geçersiz argüman", expr.line)

        if isinstance(hedef, Function):
            return self._call_user_function(hedef, args, expr.line)

        # Matris indeksleme: A(1, 2) → eleman, A(k) → vektörde gezinme
        if isinstance(hedef, Matris):
            return self._matris_indeks(hedef, args, expr.line)

        self._error(f"'{expr.name}' bir fonksiyon değil", expr.line)

    def _eval_call_expr(self, expr, env):
        """İfade sonucunun çağrılması: turev(f)(2), matris(1, 2)(1, 1)"""
        hedef = self.eval_expr(expr.hedef, env)
        if isinstance(hedef, sm.Ifade):
            return self._sembolik_cagri(hedef, expr, env)
        if isinstance(hedef, Matris):
            args = [self.eval_expr(a, env) for a in expr.args]
            return self._matris_indeks(hedef, args, expr.line)
        self._error("bu ifade çağrılamaz", expr.line)

    # ---- matrisler (v0.3) ---------------------------------------------

    def _eval_matris(self, expr, env):
        """matris(1, 2; 3, 4) ifadesini Matris değerine çevirir."""
        satirlar = []
        for satir in expr.satirlar:
            degerler = []
            for a in satir:
                v = self.eval_expr(a, env)
                if isinstance(v, bool) or not isinstance(v, (int, float, Fraction)):
                    self._error("matris elemanları sayı olmalı", expr.line)
                degerler.append(v)
            satirlar.append(degerler)
        try:
            return Matris(satirlar)
        except MatrisHatasi as e:
            self._error(str(e), expr.line)

    def _matris_operator(self, op, sol, sag, line):
        """Matris + - * / ^ ve == != işlemleri."""
        try:
            if op == "+":
                return sol + sag
            if op == "-":
                return sol - sag
            if op == "*":
                return sol * sag
            if op == "/":
                return sol / sag
            if op == "^":
                if not isinstance(sol, Matris):
                    raise MatrisHatasi("üs operatöründe taban matris olmalı")
                return sol.kuvvet(sag)
            if op in ("==", "!="):
                esit = sol == sag
                return esit if op == "==" else not esit
            raise MatrisHatasi(f"'{op}' matrislerle kullanılamaz")
        except MatrisHatasi as e:
            self._error(str(e), line)

    def _matris_indeks(self, matris, args, line):
        """A(1, 2) veya A(k) — 1 tabanlı eleman okuma."""
        try:
            if len(args) == 2:
                return matris.al(args[0], args[1])
            if len(args) == 1:
                return matris.tek_al(args[0])
            raise MatrisHatasi("indeks için A(i, j) veya A(k) yazın")
        except MatrisHatasi as e:
            self._error(str(e), line)

    def _indeks_atama(self, stmt, env):
        """A(1, 2) = değer — matris elemanı yazma."""
        hedef = stmt.hedef
        if isinstance(hedef, ast.Call):
            m = self._get_variable(hedef.name, env, stmt.line)
            args = [self.eval_expr(a, env) for a in hedef.args]
        elif isinstance(hedef, ast.CallExpr):
            m = self.eval_expr(hedef.hedef, env)
            args = [self.eval_expr(a, env) for a in hedef.args]
        else:
            self._error("bu ifadeye atama yapılamaz", stmt.line)
        if not isinstance(m, Matris):
            self._error("indeks ataması yalnızca matrislerle yapılabilir: "
                        "A(i, j) = değer", stmt.line)
        deger = self.eval_expr(stmt.deger, env)
        if isinstance(deger, bool) or not isinstance(deger, (int, float, Fraction)):
            self._error("matris elemanı sayı olmalı", stmt.line)
        try:
            if len(args) == 2:
                m.koy(args[0], args[1], deger)
            elif len(args) == 1:
                m.tek_koy(args[0], deger)
            else:
                raise MatrisHatasi("atama için A(i, j) = değer veya A(k) = değer")
        except MatrisHatasi as e:
            self._error(str(e), stmt.line)

    # ---- çizim formları (v0.3) ----------------------------------------

    def _cizim_form(self, expr, env):
        """ciz / plot / cizNokta / cubuk / cizKaydet — Matplotlib tadı."""
        ad = expr.name
        try:
            if ad in ("cizNokta", "scatter"):
                if len(expr.args) not in (2, 3):
                    self._error("cizNokta 2 veya 3 argüman alır: "
                                "cizNokta(X, Y [, baslik])", expr.line)
                x = self._deger_veri(expr.args[0], env, expr.line)
                y = self._deger_veri(expr.args[1], env, expr.line)
                if len(x) != len(y):
                    self._error("cizNokta için X ve Y aynı uzunlukta olmalı",
                                expr.line)
                baslik = self._baslik_al(expr, env, 2) if len(expr.args) == 3 else None
                self._emit(cizim.ciz_nokta_ekran(x, y, baslik))
                return None

            if ad in ("cubuk", "bar"):
                if len(expr.args) not in (1, 2):
                    self._error("cubuk 1 veya 2 argüman alır: "
                                "cubuk(degerler [, baslik])", expr.line)
                d = self._deger_veri(expr.args[0], env, expr.line)
                baslik = self._baslik_al(expr, env, 1) if len(expr.args) == 2 else None
                self._emit(cizim.cubuk_ekran(d, baslik))
                return None

            if ad in ("ciz", "plot"):
                f, bas, bit, baslik = self._ciz_parametre(expr, env)
                self._emit(cizim.ciz_ekran(cizim.ornekler(f, bas, bit), baslik))
                return None

            # cizKaydet / savefig — Matplotlib'deki savefig gibi
            if len(expr.args) not in (4, 5):
                self._error("cizKaydet 4 veya 5 argüman alır: "
                            "cizKaydet(ifade, bas, bit, dosya [, baslik])",
                            expr.line)
            f, bas, bit, baslik = self._ciz_parametre(expr, env, yol_arg=3)
            yol = self.eval_expr(expr.args[3], env)
            if not isinstance(yol, str):
                self._error("dosya yolu metin olmalı", expr.line)
            cizim.svg_yaz(cizim.ornekler(f, bas, bit), yol, baslik)
            return yol
        except ValueError as e:
            self._error(str(e), expr.line)

    def _ciz_parametre(self, expr, env, yol_arg=None):
        """ciz/cizKaydet ortak argümanları: hedef, bas, bit [, baslik]."""
        ad = expr.name
        beklenen = "cizKaydet(ifade, bas, bit, dosya [, baslik])" if yol_arg \
            else "ciz(ifade, bas, bit [, baslik])"
        if len(expr.args) not in (3, 4) and yol_arg is None:
            self._error(f"'{ad}' için {beklenen}", expr.line)
        f = self._ornek_fonk(expr.args[0], env, expr.line)
        bas = self._sayisal(self.eval_expr(expr.args[1], env), expr.line)
        bit = self._sayisal(self.eval_expr(expr.args[2], env), expr.line)
        if bas >= bit:
            self._error("başlangıç değeri bitişten küçük olmalı", expr.line)
        baslik = None
        if yol_arg is None and len(expr.args) == 4:
            baslik = self._baslik_al(expr, env, 3)
        elif yol_arg is not None and len(expr.args) == 5:
            baslik = self._baslik_al(expr, env, 4)
        return f, bas, bit, baslik

    def _baslik_al(self, expr, env, indeks):
        baslik = self.eval_expr(expr.args[indeks], env)
        if not isinstance(baslik, str):
            self._error("grafik başlığı metin olmalı", expr.line)
        return baslik

    def _deger_veri(self, node, env, line):
        """Argümanı düz sayı listesine çevirir (matris vektörü ya da sayı)."""
        v = self.eval_expr(node, env)
        if isinstance(v, Matris):
            try:
                return v.veriler()
            except MatrisHatasi as e:
                self._error(str(e), line)
        if isinstance(v, bool) or not isinstance(v, (int, float, Fraction)):
            self._error("grafik verisi matris (vektör) olmalı", line)
        return [v]

    def _ornek_fonk(self, node, env, line):
        """ciz hedefini örneklenabilir f(x) fonksiyonuna çevirir.

        Üç biçim desteklenir:
          ciz(x^2, -3, 3)       — serbest değişkenli ifade (x veya t ...)
          ciz(f, -3, 3)         — fonk ile tanımlı fonksiyon veya sembolik ifade
          ciz(sin(x)/x, ...)    — yerleşik fonksiyonlu ifade
        """
        serbest = [ad for ad in _ast_degiskenler(node)
                   if env.get(ad) is None or isinstance(env.get(ad), (int, float, Fraction))]

        if len(serbest) == 1:
            ad = serbest[0]
            if isinstance(node, ast.Variable) and env.get(ad) is not None:
                pass  # tek değişken ve değeri var: aşağıdaki değere göre bak
            else:
                def f(x, ad=ad, node=node, env=env):
                    lokal = Environment(parent=env)
                    lokal.set(ad, x)
                    return self._sayisal(self.eval_expr(node, lokal), line)
                return f

        if len(serbest) > 1:
            self._error("grafik için tek serbest değişken gerekli; "
                        f"bulunanlar: {', '.join(sorted(serbest))}", line)

        # Serbest değişken yok: fonksiyon/sembolik/sayı değeri denenir
        deger = self.eval_expr(node, env)
        if isinstance(deger, Function):
            def f(x, deger=deger):
                return self._sayisal(self._call_user_function(deger, [x], line), line)
            return f
        if isinstance(deger, sm.Ifade):
            simgeler = sm.serbest_simgeler(deger) - {"pi", "e", "tau", "C"}
            if len(simgeler) > 1:
                self._error("sembolik ifade için tek değişken gerekli", line)
            if simgeler:
                ad = next(iter(simgeler))
                def f(x, ad=ad, deger=deger):
                    sonuc = sm.sadelestir(sm.yerine_koy(deger, ad, sm.cevir(x)), None)
                    return self._sayisal(sonuc, line)
                return f
            sabit = self._sayisal(deger, line)
            return lambda x: sabit
        if isinstance(deger, bool):
            self._error("grafik hedefi sayısal olmalı", line)
        if isinstance(deger, (int, float, Fraction)):
            sabit = float(deger)
            return lambda x: sabit
        self._error("grafik hedefi ifade, fonksiyon veya sembolik form olmalı",
                    line)

    def _sayisal(self, v, line):
        """Değeri float'a çevirir; sembolik ise sayısal değerlendirilir."""
        if isinstance(v, sm.Ifade):
            try:
                v = sm.degerlendir(v)
            except ValueError:
                self._error("ifade sayısal değerlendirilemedi", line)
        if isinstance(v, bool) or not isinstance(v, (int, float, Fraction)):
            self._error("grafik için sayısal değer gerekli", line)
        return float(v)

    def _sembolik_cagri(self, ifade, expr, env):
        """Sembolik ifadeyi çağır: tek serbest değişkene değer koyar."""
        simgeler = sm.serbest_simgeler(ifade) - {"pi", "e", "tau", "C"}
        args = [self.eval_expr(a, env) for a in expr.args]
        if len(args) == 1 and len(simgeler) == 1:
            ad = next(iter(simgeler))
            try:
                return sm.sadelestir(sm.yerine_koy(ifade, ad, sm.cevir(args[0])), None)
            except ValueError as e:
                self._error(str(e), expr.line)
        if len(args) == len(simgeler) and len(simgeler) > 0:
            sonuc = ifade
            try:
                for ad, d in zip(sorted(simgeler), args):
                    sonuc = sm.yerine_koy(sonuc, ad, sm.cevir(d), None)
                return sm.sadelestir(sonuc, None)
            except ValueError as e:
                self._error(str(e), expr.line)
        self._error(f"çağrı için {len(simgeler)} argüman gerekli "
                    f"(veya yerineKoy kullanın)", expr.line)

    def _call_user_function(self, fn, args, line):
        if len(args) != len(fn.params):
            self._error(f"'{fn.name}' fonksiyonu {len(fn.params)} parametre alır, "
                        f"{len(args)} verildi", line)
        lokal = Environment(parent=fn.closure)
        for ad, deger in zip(fn.params, args):
            lokal.set(ad, deger)
        try:
            self.exec_block(fn.body, lokal)
        except ReturnSignal as sinyal:
            return sinyal.value
        return None   # 'dondur' yoksa bos döner

    # ---- sembolik form işleme ------------------------------------------

    def _sembolik_form(self, expr, env):
        """turev, coz, acikla ... — ham AST'yi sembolik motora çevirir."""
        ad = expr.name
        try:
            if ad in ("turev", "integral"):
                return self._tur_int(expr, env, ad)
            if ad == "coz":
                return self._coz_form(expr, env)
            if ad == "limit":
                self._en_az(expr, 3)
                f = self._cevir_arg(expr.args[0], env, self._degisken_ad(expr.args[1]))
                x = self._degisken_ad(expr.args[1])
                a = self._cevir_arg(expr.args[2], env, x)
                return sm.limit_al(f, x, a)
            if ad == "seri":
                self._en_az(expr, 4)
                x = self._degisken_ad(expr.args[1])
                f = self._cevir_arg(expr.args[0], env, x)
                a = self._cevir_arg(expr.args[2], env, x)
                n = self.eval_expr(expr.args[3], env)
                return sm.seri_ac(f, x, a, sm.cevir(n))
            if ad == "yerineKoy":
                self._en_az(expr, 3)
                x = self._degisken_ad(expr.args[1])
                f = self._cevir_arg(expr.args[0], env, x)
                deger = self.eval_expr(expr.args[2], env)
                return sm.yerine_koy(f, x, sm.cevir(deger))
            if ad in ("sadelestir", "genislet", "carpanla"):
                self._en_az(expr, 1)
                f = self._cevir_arg(expr.args[0], env)
                return {"sadelestir": sm.sadelestir, "genislet": sm.genislet,
                        "carpanla": sm.carpanla}[ad](f)
            if ad == "sayisal":
                self._en_az(expr, 1)
                f = self._cevir_arg(expr.args[0], env)
                sonuc = sm.degerlendir(f)
                return float(sonuc)
            if ad == "latex":
                self._en_az(expr, 1)
                f = self._cevir_arg(expr.args[0], env)
                return sm.latex_metni(f)
            if ad == "guzel":
                self._en_az(expr, 1)
                f = self._cevir_arg(expr.args[0], env)
                self._emit(sm.guzel_metin(f))
                return None
        except ValueError as e:
            self._error(str(e), expr.line)
        self._error(f"'{ad}' formu işlenemedi", expr.line)

    def _tur_int(self, expr, env, ad, iz=None):
        self._en_az(expr, 1)
        if len(expr.args) >= 2:
            x = self._degisken_ad(expr.args[1])
            f = self._cevir_arg(expr.args[0], env, x)
        else:
            x, f = self._degisken_bul(expr.args[0], env, ad)
        if ad == "turev":
            return sm.turev(f, x, iz)
        return sm.integral(f, x, iz)

    def _degisken_bul(self, node, env, ad):
        """Türev/integral değişkenini ham AST'deki adaylardan seçer.

        Kural: önce ortamda TANIMSIZ adlara bak; yoksa sayısal olarak
        tanımlı tek ada; o da yoksa ifadenin tek serbest sembolüne.
        """
        ozel = {"pi", "e", "tau", "C", "sonsuz"}
        adaylar = _ast_degiskenler(node) - ozel
        tanimsiz = [a for a in sorted(adaylar)
                    if env.get(a) is None and a not in self.builtins]
        x = None
        if len(tanimsiz) == 1:
            x = tanimsiz[0]
        elif len(tanimsiz) == 0:
            sayisal_aday = [a for a in sorted(adaylar)
                            if isinstance(env.get(a), (int, float, Fraction))
                            and not isinstance(env.get(a), bool)]
            if len(sayisal_aday) == 1:
                x = sayisal_aday[0]
        if x is None:
            # İfadenin tek serbest sembolü varsa o kullanılır
            f0 = self._cevir_arg(node, env)
            serbest = sm.serbest_simgeler(f0) - ozel
            if len(serbest) == 1:
                x = next(iter(serbest))
        if x is None:
            if not adaylar:
                x = "x"
            else:
                raise ValueError(
                    f"değişken belirsiz: {ad}(f, x) ile değişkeni belirtin")
        return x, self._cevir_arg(node, env, x)

    def _coz_form(self, expr, env):
        self._en_az(expr, 1)
        x = self._degisken_ad(expr.args[1]) if len(expr.args) >= 2 else None
        ilk = expr.args[0]
        if isinstance(ilk, ast.Esitlik):
            denk = sm.Denklem(self._cevir_arg(ilk.sol, env, x),
                              self._cevir_arg(ilk.sag, env, x))
        else:
            denk = self._cevir_arg(ilk, env, x)
        return sm.coz(denk, x)

    def _acikla(self, hedef, env):
        """Adım adım anlatım — MathProg'e özgü özellik."""
        adimlar = []
        sonuc = None

        if isinstance(hedef, ast.Esitlik):
            sonuc = self._acikla_coz(hedef, env, adimlar)
        elif isinstance(hedef, ast.Call) and hedef.name in _SEMBOLIK_FORMLAR:
            if hedef.name in ("sadelestir", "genislet", "carpanla"):
                f = self._cevir_arg(hedef.args[0], env)
                sonuc = {"sadelestir": lambda: sm.sadelestir(f, adimlar),
                         "genislet": lambda: sm.genislet(f, adimlar),
                         "carpanla": lambda: sm.carpanla(f, adimlar)}[hedef.name]()
            elif hedef.name in ("turev", "integral"):
                sonuc = self._acikla_tur_int(hedef, env, adimlar)
            elif hedef.name == "coz":
                sonuc = self._acikla_coz_form(hedef, env, adimlar)
            else:
                # limit, seri, sayisal ... adım desteklemeyen formlar
                deger = self._sembolik_form(hedef, env)
                adimlar.append(f"'{hedef.name}' uygulandı")
                sonuc = deger
        else:
            # Serbest değişken varsa sembolik sadeleştirme anlatılır;
            # tamamen sayısal ise aritmetik adımlar gösterilir.
            ifade = None
            try:
                ifade = self._cevir_arg(hedef, env)
                serbest = sm.serbest_simgeler(ifade) - {"pi", "e", "tau", "C", "sonsuz"}
            except ValueError:
                serbest = set()
            if ifade is not None and serbest:
                sonuc = sm.sadelestir(ifade, adimlar)
            else:
                sonuc = self._izli_degerlendir(hedef, env, adimlar)

        for i, a in enumerate(adimlar, 1):
            self._emit(f"{i}) {a}")
        self._emit(f"Sonuç: {format_value(sonuc)}")
        return sonuc

    def _acikla_tur_int(self, hedef, env, adimlar):
        """turev/integral için adım adım çalıştırma."""
        return self._tur_int(hedef, env, hedef.name, adimlar)

    def _acikla_coz_form(self, hedef, env, adimlar):
        x = self._degisken_ad(hedef.args[1]) if len(hedef.args) >= 2 else None
        ilk = hedef.args[0]
        if isinstance(ilk, ast.Esitlik):
            denk = sm.Denklem(self._cevir_arg(ilk.sol, env, x),
                              self._cevir_arg(ilk.sag, env, x))
        else:
            denk = self._cevir_arg(ilk, env, x)
        return sm.coz(denk, x, adimlar)

    def _acikla_coz(self, esitlik, env, adimlar):
        x = None
        denk = sm.Denklem(self._cevir_arg(esitlik.sol, env, x),
                          self._cevir_arg(esitlik.sag, env, x))
        return sm.coz(denk, x, adimlar)

    def _acikla_ifade(self, hedef, env, adimlar):
        """Sayısal ifadeyi adım adım değerlendirir: '2 + 3*4' -> önce 3*4=12 ..."""
        return self._izli_degerlendir(hedef, env, adimlar)

    def _izli_degerlendir(self, expr, env, adimlar):
        if isinstance(expr, (ast.Number, ast.String, ast.Bool)):
            return self.eval_expr(expr, env)
        if isinstance(expr, ast.Variable):
            return self.eval_expr(expr, env)
        if isinstance(expr, ast.Unary):
            v = self._izli_degerlendir(expr.operand, env, adimlar)
            sonuc = self._eval_unary(ast.Unary(expr.op, _sabit_ast(v), expr.line), env)
            adimlar.append(f"{expr.op}{format_value(v)} = {format_value(sonuc)}")
            return sonuc
        if isinstance(expr, ast.Binary):
            sol = self._izli_degerlendir(expr.left, env, adimlar)
            sag = self._izli_degerlendir(expr.right, env, adimlar)
            islem = ast.Binary(expr.op, _sabit_ast(sol), _sabit_ast(sag), expr.line)
            sonuc = self._eval_binary(islem, env)
            adimlar.append(f"{format_value(sol)} {expr.op} {format_value(sag)} = "
                           f"{format_value(sonuc)}")
            return sonuc
        if isinstance(expr, ast.Call):
            args = [self._izli_degerlendir(a, env, adimlar) for a in expr.args]
            gecici = ast.Call(expr.name, [_sabit_ast(a) for a in args], expr.line)
            sonuc = self._eval_call(gecici, env)
            arg_metin = ", ".join(format_value(a) for a in args)
            adimlar.append(f"{expr.name}({arg_metin}) = {format_value(sonuc)}")
            return sonuc
        return self.eval_expr(expr, env)

    # ---- sembolik yardımcılar -------------------------------------------

    def _en_az(self, expr, n):
        if len(expr.args) < n:
            self._error(f"'{expr.name}' en az {n} argüman alır", expr.line)

    def _degisken_ad(self, node):
        """Değişken adı argümanını okur: x ya da 'x'."""
        if isinstance(node, ast.Variable):
            return node.name
        if isinstance(node, ast.String):
            return node.value
        self._error("değişken adı bekleniyor", getattr(node, "line", 0))

    def _cevir_arg(self, node, env, zorunlu=None):
        """Ham AST'yi sembolik ifadeye çevirir.

        zorunlu: bu addaki değişken ortamda tanımlı OLSA BİLE sembol kalır
        (turev(x^2) -> x, x=5 iken bile d/dx anlamına gelir).
        """
        deger = lambda n: self.eval_expr(n, env)  # noqa: E731
        return _cevir_ast(node, env, zorunlu, deger)


def _ast_degiskenler(node):
    """Ham AST'de geçen değişken adlarını toplar (fonksiyon çağrıları hariç)."""
    adlar = set()
    if isinstance(node, ast.Variable):
        adlar.add(node.name)
    elif isinstance(node, ast.Binary):
        adlar |= _ast_degiskenler(node.left)
        adlar |= _ast_degiskenler(node.right)
    elif isinstance(node, ast.Unary):
        adlar |= _ast_degiskenler(node.operand)
    elif isinstance(node, ast.Esitlik):
        adlar |= _ast_degiskenler(node.sol)
        adlar |= _ast_degiskenler(node.sag)
    elif isinstance(node, ast.Call):
        for a in node.args:
            adlar |= _ast_degiskenler(a)
    elif isinstance(node, ast.CallExpr):
        adlar |= _ast_degiskenler(node.hedef)
        for a in node.args:
            adlar |= _ast_degiskenler(a)
    elif isinstance(node, ast.MatrisLit):
        for satir in node.satirlar:
            for a in satir:
                adlar |= _ast_degiskenler(a)
    return adlar


def _sabit_ast(v):
    """Değeri sabit AST düğümüne çevirir (izli değerlendirme için)."""
    if isinstance(v, str):
        return ast.String(v, 0)
    if isinstance(v, bool):
        return ast.Bool(v, 0)
    return ast.Number(v, 0)


def _cevir_ast(node, env, zorunlu=None, deger=None):
    """Parser AST'sini sembolik Ifade'ye çevirir.

    - Tanımlı sayılar Sabit olur; tanımsız adlar Sembol.
    - zorunlu ad her koşulda Sembol kalır.
    - Fonksiyon çağrıları gövdeyle yer değiştirir (satır içi).
    - deger: iç içe sembolik formları (turev, coz ...) çağıran geri çağırma.
    """
    if isinstance(node, ast.Number):
        return sm.Sabit(node.value)
    if isinstance(node, ast.String):
        raise ValueError("sembolik ifadeler metin içeremez")
    if isinstance(node, ast.Bool):
        raise ValueError("sembolik ifadeler bool içeremez")
    if isinstance(node, ast.Variable):
        return _cevir_degisken(node.name, env, zorunlu, deger)
    if isinstance(node, ast.Unary):
        alt = _cevir_ast(node.operand, env, zorunlu, deger)
        if node.op == "-":
            return sm.neg(alt)
        if node.op == "+":
            return alt
        raise ValueError("sembolik ifadelerde 'degil' kullanılamaz")
    if isinstance(node, ast.Binary):
        sol = _cevir_ast(node.left, env, zorunlu, deger)
        sag = _cevir_ast(node.right, env, zorunlu, deger)
        if node.op == "+":
            return sm.topla(sol, sag)
        if node.op == "-":
            return sm.topla(sol, sm.neg(sag))
        if node.op == "*":
            return sm.carp(sol, sag)
        if node.op == "/":
            return sm.bolme(sol, sag)
        if node.op == "^":
            return sm.us_al(sol, sag)
        raise ValueError(f"'{node.op}' sembolik ifadede kullanılamaz")
    if isinstance(node, ast.Esitlik):
        return sm.Denklem(_cevir_ast(node.sol, env, zorunlu, deger),
                          _cevir_ast(node.sag, env, zorunlu, deger))
    if isinstance(node, ast.CallExpr):
        if deger is None:
            raise ValueError("zincirleme çağrı burada kullanılamaz")
        sonuc = deger(node)
        if isinstance(sonuc, sm.Ifade):
            return sonuc
        raise ValueError("çağrı sonucu sembolik değil")
    if isinstance(node, ast.Call):
        # İç içe sembolik formlar: latex(turev(x^2)) gibi — önce değerlendir
        if node.name in _SEMBOLIK_FORMLAR:
            if deger is None:
                raise ValueError(f"'{node.name}' burada kullanılamaz")
            sonuc = deger(node)
            if isinstance(sonuc, sm.Ifade):
                return sonuc
            raise ValueError(f"'{node.name}' sembolik bir sonuç vermedi")
        return _cevir_cagri(node, env, zorunlu, deger)
    raise ValueError(f"sembolik ifadeye çevrilemedi: {type(node).__name__}")


def _cevir_degisken(ad, env, zorunlu, deger=None):
    if zorunlu is not None and ad == zorunlu:
        return sm.Sembol(ad)
    if ad in ("pi", "e", "tau", "C", "sonsuz"):
        return sm.Sembol(ad)
    deger_ = env.get(ad)
    if deger_ is None and ad in _SEMBOLIK_FONK:
        raise ValueError(f"'{ad}' fonksiyon çağrı olarak kullanılmalı")
    if isinstance(deger_, sm.Ifade):
        return deger_
    if isinstance(deger_, (int, float, Fraction)) and not isinstance(deger_, bool):
        return sm.Sabit(deger_)
    if isinstance(deger_, Function):
        return _fonk_ifade(deger_, zorunlu, deger)
    if deger_ is None:
        return sm.Sembol(ad)
    raise ValueError(f"'{ad}' sembolik ifadeye çevrilemez")


def _fonk_ifade(fn, zorunlu=None, deger=None):
    """Fonksiyonun gövdesini sembolik ifadeye çevirir (tek satır/dondur)."""
    if len(fn.body) != 1 or not isinstance(fn.body[0], ast.Return) or fn.body[0].value is None:
        raise ValueError(f"'{fn.name}' fonksiyonunun gövdesi tek 'dondur' olmalı")
    if len(fn.params) != 1:
        raise ValueError(f"'{fn.name}' tek parametreli olmalı")
    return _cevir_ast(fn.body[0].value, fn.closure, fn.params[0], deger)


def _cevir_cagri(node, env, zorunlu, deger=None):
    ad = node.name
    if ad in _SEMBOLIK_FONK:
        argumanlar = [_cevir_ast(a, env, zorunlu, deger) for a in node.args]
        return sm.fonk_kur(_SEMBOLIK_FONK[ad], argumanlar)
    if ad in ("pi", "e", "tau"):
        raise ValueError(f"'{ad}' çağrılamaz")
    deger_ = env.get(ad)
    if isinstance(deger_, Function):
        if len(deger_.params) != len(node.args):
            raise ValueError(f"'{ad}' {len(deger_.params)} parametre alır")
        if len(deger_.params) == 1:
            ifade = _fonk_ifade(deger_, zorunlu, deger)
            return sm.yerine_koy(ifade, deger_.params[0],
                                 _cevir_ast(node.args[0], env, zorunlu, deger))
        return _cevir_cok_param(deger_, node.args, env, zorunlu, deger)
    raise ValueError(f"'{ad}' sembolik ifadede çağrılamaz")


def _cevir_cok_param(fn, arg_nodes, env, zorunlu, deger=None):
    """Çok parametreli fonksiyonu satır içi açar."""
    if len(fn.body) != 1 or not isinstance(fn.body[0], ast.Return) or fn.body[0].value is None:
        raise ValueError(f"'{fn.name}' gövdesi tek 'dondur' olmalı")
    ifade = _cevir_ast(fn.body[0].value, fn.closure, zorunlu, deger)
    for ad, arg in zip(fn.params, arg_nodes):
        ifade = sm.yerine_koy(ifade, ad, _cevir_ast(arg, env, zorunlu, deger))
    return ifade


def _values_equal(a, b):
    """== karşılaştırması: bool ile sayı birbirine eşit değildir."""
    if isinstance(a, bool) != isinstance(b, bool):
        return False
    return a == b


# ---- yerleşik fonksiyonlar ve sabitler --------------------------------

def _make_builtins():
    b = {}

    def reg(isimler, min_a, max_a, fn):
        for isim in isimler:
            b[isim] = Builtin(isim, min_a, max_a, fn)

    reg(["karekok", "sqrt"], 1, 1, math.sqrt)
    reg(["mutlak", "abs"], 1, 1, abs)
    reg(["us", "pow"], 2, 2, lambda x, y: x ** y)
    reg(["yuvarla", "round"], 1, 2, lambda x, n=0: round(x, int(n)))
    reg(["taban", "floor"], 1, 1, math.floor)
    reg(["tavan", "ceil"], 1, 1, math.ceil)
    reg(["tamsayi", "int"], 1, 1, int)
    reg(["yazi", "str"], 1, 1, format_value)

    reg(["ln"], 1, 1, math.log)
    reg(["exp"], 1, 1, math.exp)
    reg(["log"], 1, 2, lambda x, t=10: math.log10(x) if t == 10 else math.log(x, t))

    reg(["sin"], 1, 1, math.sin)
    reg(["cos"], 1, 1, math.cos)
    reg(["tan"], 1, 1, math.tan)
    reg(["asin"], 1, 1, math.asin)
    reg(["acos"], 1, 1, math.acos)
    reg(["atan"], 1, 1, math.atan)
    reg(["derece"], 1, 1, math.degrees)
    reg(["radyan"], 1, 1, math.radians)

    reg(["min"], 1, None, min)
    reg(["max"], 1, None, max)
    reg(["uzunluk", "len"], 1, 1, lambda s: len(s) if isinstance(s, str) else len(format_value(s)))
    reg(["rastgele"], 1, 1, lambda n: random.randrange(int(n)))

    # Yeni: kesin kesirler ve sembolik yardımcılar
    reg(["kesir"], 2, 2, lambda p, q: Fraction(int(p), int(q)))
    reg(["sembol"], 1, 1, lambda ad: sm.Sembol(str(ad)))

    # ---- v0.3: matrisler (SymPy Matrix / MATLAB esintili) ----
    def _matris_mi(v, ad):
        if not isinstance(v, Matris):
            raise MatrisHatasi(f"'{ad}' bir matris ister")
        return v

    reg(["birimMatris", "eye"], 1, 1, lambda n: Matris.birim(int(n)))
    reg(["sifirMatris", "zeros"], 1, 2,
        lambda m, n=None: Matris.bos(int(m), int(n) if n is not None else int(m)))
    reg(["birlerMatris", "ones"], 1, 2,
        lambda m, n=None: Matris.dolu(int(m), int(n) if n is not None else int(m)))
    reg(["aralik", "linspace"], 3, 3, lambda a, b, n: Matris.aralik(a, b, n))
    reg(["det"], 1, 1, lambda A: _matris_mi(A, "det").det())
    reg(["ters", "inv"], 1, 1, lambda A: _matris_mi(A, "ters").ters())
    reg(["transpoze", "transpose"], 1, 1,
        lambda A: _matris_mi(A, "transpoze").transpoze())
    reg(["mertebe", "rank"], 1, 1, lambda A: _matris_mi(A, "mertebe").mertebe())
    reg(["iz", "trace"], 1, 1, lambda A: _matris_mi(A, "iz").iz())
    reg(["satirlar", "rows"], 1, 1, lambda A: _matris_mi(A, "satirlar").satir)
    reg(["sutunlar", "cols"], 1, 1, lambda A: _matris_mi(A, "sutunlar").sutun)
    reg(["sistemCoz", "linsolve"], 2, 2,
        lambda A, b: _matris_mi(A, "sistemCoz").sistemCoz(b))

    def _matris_cagri_hatasi(*_a):
        raise MatrisHatasi("matris(...) sözdizimini kullanın — "
                           "örn. matris(1, 2; 3, 4)")
    reg(["matris", "matrix"], 1, None, _matris_cagri_hatasi)

    # Sabitler
    b["pi"] = math.pi
    b["tau"] = math.tau
    b["e"] = math.e

    return b


import random  # noqa: E402  (rastgele için; sonda tutuldu)
