"""
MathProg sözdizimi ağacı (AST) düğümleri.

Parser, token listesini bu düğümlerden oluşan bir ağaca dönüştürür.
İfadeler (expression) ve durumlar (statement) ayrı düğüm türleridir.
Her düğüm, hata mesajlarında kullanılmak üzere kaynak satırını taşır.
"""

from dataclasses import dataclass, field


# ---- İfadeler (değer üreten düğümler) --------------------------------

@dataclass
class Number:
    value: object   # int veya float
    line: int


@dataclass
class String:
    value: str
    line: int


@dataclass
class Bool:
    value: bool
    line: int


@dataclass
class Variable:
    """Değişken okuma: x"""
    name: str
    line: int


@dataclass
class Binary:
    """İki operandlı operatör: a + b, x == y ..."""
    op: str        # '+', '-', '*', '/', '%', '^', '==', '!=', '<', '<=', '>', '>=', 've', 'veya'
    left: object
    right: object
    line: int


@dataclass
class Unary:
    """Tek operandlı operatör: -x, degil x"""
    op: str        # '-' veya '+'
    operand: object
    line: int


@dataclass
class Call:
    """Fonksiyon çağrısı: karekok(9)"""
    name: str
    args: list
    line: int


@dataclass
class MatrisLit:
    """Matris ifadesi: matris(1, 2; 3, 4) — ';' satırları ayırır.

    satirlar: ifade listelerinin listesi (her iç liste bir satır).
    """
    satirlar: list
    line: int


# ---- Durumlar (eylem yapan düğümler) --------------------------------

@dataclass
class Assign:
    """Atama: x = 5"""
    name: str
    value: object
    line: int


@dataclass
class AtIndex:
    """Eleman ataması: A(1, 2) = 5  (hedef Call/CallExpr düğümüdür)"""
    hedef: object
    deger: object
    line: int


@dataclass
class Print:
    """Ekrana yazma: yaz "a", x"""
    items: list
    line: int


@dataclass
class Input:
    """Kullanıcıdan değer okuma: oku "İsim: ", isim"""
    name: str
    prompt: object   # str veya None
    line: int


@dataclass
class FuncDef:
    """Fonksiyon tanımı (gövde durum listesidir)."""
    name: str
    params: list
    body: list
    line: int


@dataclass
class If:
    """Koşullu: eger ... degilse ... son  (iç içe zincirleme destekli)"""
    condition: object
    body: list
    else_body: list = field(default_factory=list)
    line: int = 0


@dataclass
class While:
    """Koşullu döngü: dongu kosul ... son"""
    condition: object
    body: list
    line: int


@dataclass
class Repeat:
    """Sayaçlı döngü: tekrar N ... son"""
    count: object
    body: list
    line: int


@dataclass
class Return:
    """Fonksiyondan dönme: dondur deger"""
    value: object   # None olabilir
    line: int


@dataclass
class Break:
    """Döngüyü kırma: cik"""
    line: int


@dataclass
class Continue:
    """Döngünün sonraki adımına geçme: devam"""
    line: int


@dataclass
class CallExpr:
    """İfade sonucu üzerine çağrı: turev(f)(2)"""
    hedef: object
    args: list
    line: int


@dataclass
class Acikla:
    """Adım adım anlatım durumu: acikla ifade"""
    expr: object
    line: int


@dataclass
class Esitlik:
    """Eşitlik ifadesi: sol = sag (coz/acikla içinde kullanılır)."""
    sol: object
    sag: object
    line: int


@dataclass
class ExprStatement:
    """İfadeyi değerlendirip sonucu atma (yalnızca yan etki için)."""
    expr: object
    line: int


@dataclass
class Program:
    """Bütün program: durum listesi."""
    statements: list
