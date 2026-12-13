"""
MathProg yorumlayıcısı (interpreter).

Görevi: parser'ın ürettiği AST'yi yürütmek. Yöntem: ağaç yürüme
(tree walking) — her AST düğümü için bir yöntem çağrılır.

Temel bileşenler:
  - Environment  : değişken tabloları (iç içe kapsamlar, lexical scope)
  - Builtin      : yerleşik fonksiyonlar (sqrt, sin, log ...)
  - Function     : kullanıcının 'fonk' ile tanımladığı fonksiyonlar
  - BreakSignal / ContinueSignal / ReturnSignal :
        döngü ve fonksiyon kontrol akışı için özel istisnalar

Dilin çalışma kuralları:
  - Sayılar Python int/float'ıdır; 'dogru'/'yanlis' bool'dur.
  - '+' metinleri birleştirir; '*' metni çoğaltır ("a"*3 = "aaa").
  - 've'/'veya' kısa devre çalışır ve bool döndürür.
  - 'dondur' yalnızca fonksiyon gövdesinde kullanılabilir.
"""

import math
import random

from . import ast_nodes as ast
from .errors import EvalError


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

    def get(self, name):
        """Değişkeni bu kapsamlar zincirinde arar; yoksa None döndürür."""
        env = self
        while env is not None:
            if name in env.vars:
                return env.vars[name]
            env = env.parent
        return None

    def has(self, name):
        return self.get(name) is not None or self._exists(name)

    def _exists(self, name):
        env = self
        while env is not None:
            if name in env.vars:
                return True
            env = env.parent
        return False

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
    if isinstance(v, float) and v.is_integer():
        return str(int(v))   # 5.0 -> 5  (matematik dostu çıktı)
    return str(v)


def _truthy(v):
    """Mantık testi için gerçeklik değeri."""
    if v is None:
        return False
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v != 0
    if isinstance(v, str):
        return len(v) > 0
    return True


class Interpreter:
    """AST'yi yürüten ana sınıf.

    input_fn  : kullanıcıdan satır okuma fonksiyonu (testlerde sahtelenebilir)
    output_fn : çıktı yazma fonksiyonu (testlerde sahtelenebilir)
    """

    def __init__(self, input_fn=None, output_fn=None):
        self.globals = Environment()
        self.input_fn = input_fn or input
        self.output_fn = output_fn or print
        self.builtins = _make_builtins()

    # ---- yardımcılar -------------------------------------------------

    def _emit(self, metin, end="\n"):
        self.output_fn(metin, end=end)

    def _error(self, mesaj, line):
        raise EvalError(mesaj, line)

    def _check_num(self, v, line, op):
        """Sayısal operatörler için bool olmayan sayı bekler."""
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            self._error(f"'{op}' operatörü sayı bekler, ancak "
                        f"{format_value(v)} bulundu", line)
        return v

    # ---- program çalıştırma ------------------------------------------

    def run(self, program):
        try:
            for stmt in program.statements:
                self.exec_stmt(stmt, self.globals)
        except ReturnSignal:
            raise EvalError("'dondur' yalnızca fonksiyon gövdesinde kullanılabilir",
                            getattr(program, "line", None))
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
            # Sayı girildiyse sayı olarak sakla; metin olarak kalabilir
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
            if _truthy(self.eval_expr(stmt.condition, env)):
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
        elif isinstance(stmt, ast.ExprStatement):
            self.eval_expr(stmt.expr, env)
        else:
            self._error(f"bilinmeyen durum: {type(stmt).__name__}", 0)

    def _exec_while(self, stmt, env):
        while _truthy(self.eval_expr(stmt.condition, env)):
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
        if isinstance(expr, ast.Unary):
            return self._eval_unary(expr, env)
        if isinstance(expr, ast.Binary):
            return self._eval_binary(expr, env)
        if isinstance(expr, ast.Call):
            return self._eval_call(expr, env)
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

        if op == "+":
            if isinstance(sol, bool) or isinstance(sag, bool):
                self._error("'+' operatöründe bool kullanılamaz", line)
            if isinstance(sol, (int, float)) and isinstance(sag, (int, float)):
                return sol + sag
            if isinstance(sol, str) and isinstance(sag, str):
                return sol + sag
            self._error("'+' yalnızca sayı+sayı veya metin+metin olabilir", line)

        if op == "-":
            return self._check_num(sol, line, op) - self._check_num(sag, line, op)
        if op == "*":
            # Metin çoğaltma: "a" * 3
            if isinstance(sol, str) and isinstance(sag, (int, float)) and not isinstance(sag, bool):
                return sol * int(sag)
            if isinstance(sag, str) and isinstance(sol, (int, float)) and not isinstance(sol, bool):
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
            # Karşılaştırma: iki sayı ya da iki metin
            ikisi_sayi = isinstance(sol, (int, float)) and isinstance(sag, (int, float))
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

    def _eval_call(self, expr, env):
        hedef = self._get_variable(expr.name, env, expr.line)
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
            except (ValueError, OverflowError, ZeroDivisionError):
                self._error(f"'{hedef.name}' için geçersiz argüman", expr.line)

        if isinstance(hedef, Function):
            return self._call_user_function(hedef, args, expr.line)

        self._error(f"'{expr.name}' bir fonksiyon değil", expr.line)

    def _call_user_function(self, fn, args, line):
        if len(args) != len(fn.params):
            self._error(f"'{fn.name}' fonksiyonu {len(fn.params)} parametre alır, "
                        f"{len(args)} verildi", line)
        # Yeni kapsam: tanım ortamının çocuğu (lexical scope)
        lokal = Environment(parent=fn.closure)
        for ad, deger in zip(fn.params, args):
            lokal.set(ad, deger)
        try:
            self.exec_block(fn.body, lokal)
        except ReturnSignal as sinyal:
            return sinyal.value
        return None   # 'dondur' yoksa bos döner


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

    reg(["ln"], 1, 1, math.log)                 # doğal logaritma
    reg(["log"], 1, 2, lambda x, t=10: math.log10(x) if t == 10 else math.log(x, t))

    reg(["sin"], 1, 1, math.sin)
    reg(["cos"], 1, 1, math.cos)
    reg(["tan"], 1, 1, math.tan)
    reg(["asin"], 1, 1, math.asin)
    reg(["acos"], 1, 1, math.acos)
    reg(["atan"], 1, 1, math.atan)
    reg(["derece"], 1, 1, math.degrees)          # radyan -> derece
    reg(["radyan"], 1, 1, math.radians)          # derece -> radyan

    reg(["min"], 1, None, min)
    reg(["max"], 1, None, max)
    reg(["uzunluk", "len"], 1, 1, lambda s: len(s) if isinstance(s, str) else len(format_value(s)))
    reg(["rastgele"], 1, 1, lambda n: random.randrange(int(n)))

    # Sabitler
    b["pi"] = math.pi
    b["tau"] = math.tau
    b["e"] = math.e

    return b
