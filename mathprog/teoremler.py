"""
Hazır teorem ve formül kütüphanesi (v0.5).

Fikir: her teorem bir denklem ailesidir; bilinenleri verin, bilinmeyeni
çözsün. Örnek:

    yaz teorem("pisagor", "a", 3, "b", 4)      # c = 5
    yaz teorem("cemberAlan", "r", 2)           # alan = 12.5663706144
    yaz teorem("hiz", "mesafe", 120, "zaman", 1.5)   # hiz = 80
    yaz teoremListesi()                        # bütün formüller

Kural: `teorem(ad, "değişken", değer, ...)` — değişken adları ve değerler
çiftler halinde verilir. Tek bir bilinmeyen bırakılırsa o çözülür; birden
çok bilinmeyen varsa hangilerinin gerekli olduğu açıkça söylenir.
"""

import math

from .sembolik import CozumListesi


class TeoremHatasi(ValueError):
    pass


class Teorem:
    """Bir formül ailesi: ad, formül metni, değişkenler, çözüm fonksiyonları.

    `cozuculer`: her bilinmeyen için λ(bilinenler sözlüğü) → değer.
    """

    __slots__ = ("ad", "aliaslar", "formul", "degiskenler", "cozuculer", "bilgi")

    def __init__(self, ad, aliaslar, formul, degiskenler, cozuculer, bilgi=""):
        self.ad = ad
        self.aliaslar = aliaslar
        self.formul = formul
        self.degiskenler = degiskenler
        self.cozuculer = cozuculer
        self.bilgi = bilgi


def _t(*adlar):
    """Yardımcı: teoremi kaydet ve döndür."""
    t = Teorem(*adlar)
    return t


import math as _m

_KAYIT = {}


def _kaydet(t):
    _KAYIT[t.ad] = t
    for a in t.aliaslar:
        _KAYIT[a] = t
    return t


def _var(v, ad):
    if ad not in v:
        raise TeoremHatasi(f"'{ad}' değeri gerekli")
    return v[ad]


# Dostça değişken takma adları (teorem_coz bunları kanonik ada çevirir)
_VAR_TAKMA = {
    "kilo": "kutle", "agirlik": "kutle", "weight": "kutle", "mass": "kutle",
    "metre": "boy", "height": "boy", "yukseklik": "boy",
}


# ---------------------------------------------------------------------------
# Geometri
# ---------------------------------------------------------------------------

_kaydet(Teorem(
    "pisagor", ["pythagoras", "pythagorean"],
    "c^2 = a^2 + b^2", ("a", "b", "c"),
    {"a": lambda v: _m.sqrt(_var(v, "c") ** 2 - _var(v, "b") ** 2),
     "b": lambda v: _m.sqrt(_var(v, "c") ** 2 - _var(v, "a") ** 2),
     "c": lambda v: _m.sqrt(_var(v, "a") ** 2 + _var(v, "b") ** 2)},
    "Dik üçgenin kenar bağıntısı"))

_kaydet(Teorem(
    "ucgenAlan", ["triangleArea"],
    "alan = taban * yukseklik / 2", ("taban", "yukseklik", "alan"),
    {"taban": lambda v: 2 * _var(v, "alan") / _var(v, "yukseklik"),
     "yukseklik": lambda v: 2 * _var(v, "alan") / _var(v, "taban"),
     "alan": lambda v: _var(v, "taban") * _var(v, "yukseklik") / 2}))

_kaydet(Teorem(
    "ucgenCevre", ["trianglePerimeter"],
    "cevre = a + b + c", ("a", "b", "c", "cevre"),
    {"a": lambda v: _var(v, "cevre") - _var(v, "b") - _var(v, "c"),
     "b": lambda v: _var(v, "cevre") - _var(v, "a") - _var(v, "c"),
     "c": lambda v: _var(v, "cevre") - _var(v, "a") - _var(v, "b"),
     "cevre": lambda v: _var(v, "a") + _var(v, "b") + _var(v, "c")}))

_kaydet(Teorem(
    "dikdortgenAlan", ["rectangleArea"],
    "alan = kisa * uzun", ("kisa", "uzun", "alan"),
    {"kisa": lambda v: _var(v, "alan") / _var(v, "uzun"),
     "uzun": lambda v: _var(v, "alan") / _var(v, "kisa"),
     "alan": lambda v: _var(v, "kisa") * _var(v, "uzun")}))

_kaydet(Teorem(
    "dikdortgenCevre", ["rectanglePerimeter"],
    "cevre = 2 * (kisa + uzun)", ("kisa", "uzun", "cevre"),
    {"kisa": lambda v: _var(v, "cevre") / 2 - _var(v, "uzun"),
     "uzun": lambda v: _var(v, "cevre") / 2 - _var(v, "kisa"),
     "cevre": lambda v: 2 * (_var(v, "kisa") + _var(v, "uzun"))}))

_kaydet(Teorem(
    "kareAlan", ["squareArea"],
    "alan = a^2", ("a", "alan"),
    {"a": lambda v: _m.sqrt(_var(v, "alan")),
     "alan": lambda v: _var(v, "a") ** 2}))

_kaydet(Teorem(
    "kareCevre", ["squarePerimeter"],
    "cevre = 4*a", ("a", "cevre"),
    {"a": lambda v: _var(v, "cevre") / 4,
     "cevre": lambda v: 4 * _var(v, "a")}))

_kaydet(Teorem(
    "cemberAlan", ["circleArea"],
    "alan = pi*r^2", ("r", "alan"),
    {"r": lambda v: _m.sqrt(_var(v, "alan") / _m.pi),
     "alan": lambda v: _m.pi * _var(v, "r") ** 2}))

_kaydet(Teorem(
    "cemberCevre", ["circlePerimeter", "cevre"],
    "cevre = 2*pi*r", ("r", "cevre"),
    {"r": lambda v: _var(v, "cevre") / (2 * _m.pi),
     "cevre": lambda v: 2 * _m.pi * _var(v, "r")}))

_kaydet(Teorem(
    "kureHacim", ["sphereVolume"],
    "hacim = 4/3*pi*r^3", ("r", "hacim"),
    {"r": lambda v: (3 * _var(v, "hacim") / (4 * _m.pi)) ** (1 / 3),
     "hacim": lambda v: 4 / 3 * _m.pi * _var(v, "r") ** 3}))

_kaydet(Teorem(
    "kureYuzey", ["sphereSurface"],
    "alan = 4*pi*r^2", ("r", "alan"),
    {"r": lambda v: _m.sqrt(_var(v, "alan") / (4 * _m.pi)),
     "alan": lambda v: 4 * _m.pi * _var(v, "r") ** 2}))

_kaydet(Teorem(
    "silindirHacim", ["cylinderVolume"],
    "hacim = pi*r^2*h", ("r", "h", "hacim"),
    {"r": lambda v: _m.sqrt(_var(v, "hacim") / (_m.pi * _var(v, "h"))),
     "h": lambda v: _var(v, "hacim") / (_m.pi * _var(v, "r") ** 2),
     "hacim": lambda v: _m.pi * _var(v, "r") ** 2 * _var(v, "h")}))

_kaydet(Teorem(
    "koniHacim", ["coneVolume"],
    "hacim = pi*r^2*h/3", ("r", "h", "hacim"),
    {"r": lambda v: _m.sqrt(3 * _var(v, "hacim") / (_m.pi * _var(v, "h"))),
     "h": lambda v: 3 * _var(v, "hacim") / (_m.pi * _var(v, "r") ** 2),
     "hacim": lambda v: _m.pi * _var(v, "r") ** 2 * _var(v, "h") / 3}))

_kaydet(Teorem(
    "kutuHacim", ["boxVolume"],
    "hacim = a*b*c", ("a", "b", "c", "hacim"),
    {"a": lambda v: _var(v, "hacim") / (_var(v, "b") * _var(v, "c")),
     "b": lambda v: _var(v, "hacim") / (_var(v, "a") * _var(v, "c")),
     "c": lambda v: _var(v, "hacim") / (_var(v, "a") * _var(v, "b")),
     "hacim": lambda v: _var(v, "a") * _var(v, "b") * _var(v, "c")}))

_kaydet(Teorem(
    "dikUcgenAlan", ["rightTriangleArea"],
    "alan = a*b/2", ("a", "b", "alan"),
    {"a": lambda v: 2 * _var(v, "alan") / _var(v, "b"),
     "b": lambda v: 2 * _var(v, "alan") / _var(v, "a"),
     "alan": lambda v: _var(v, "a") * _var(v, "b") / 2}))

_kaydet(Teorem(
    "mesafe2d", ["distance2d"],
    "mesafe = sqrt((x2-x1)^2 + (y2-y1)^2)", ("x1", "y1", "x2", "y2", "mesafe"),
    {"x1": lambda v: _var(v, "x2") - _m.sqrt(max(_var(v, "mesafe") ** 2 - (_var(v, "y2") - _var(v, "y1")) ** 2, 0)),
     "x2": lambda v: _var(v, "x1") + _m.sqrt(max(_var(v, "mesafe") ** 2 - (_var(v, "y2") - _var(v, "y1")) ** 2, 0)),
     "y1": lambda v: _var(v, "y2") - _m.sqrt(max(_var(v, "mesafe") ** 2 - (_var(v, "x2") - _var(v, "x1")) ** 2, 0)),
     "y2": lambda v: _var(v, "y1") + _m.sqrt(max(_var(v, "mesafe") ** 2 - (_var(v, "x2") - _var(v, "x1")) ** 2, 0)),
     "mesafe": lambda v: _m.sqrt((_var(v, "x2") - _var(v, "x1")) ** 2 + (_var(v, "y2") - _var(v, "y1")) ** 2)}))

_kaydet(Teorem(
    "egim", ["slope"],
    "egim = (y2-y1)/(x2-x1)", ("x1", "y1", "x2", "y2", "egim"),
    {"x1": lambda v: _var(v, "x2") - (_var(v, "y2") - _var(v, "y1")) / _var(v, "egim"),
     "x2": lambda v: _var(v, "x1") + (_var(v, "y2") - _var(v, "y1")) / _var(v, "egim"),
     "y1": lambda v: _var(v, "y2") - _var(v, "egim") * (_var(v, "x2") - _var(v, "x1")),
     "y2": lambda v: _var(v, "y1") + _var(v, "egim") * (_var(v, "x2") - _var(v, "x1")),
     "egim": lambda v: (_var(v, "y2") - _var(v, "y1")) / (_var(v, "x2") - _var(v, "x1"))}))

# ---------------------------------------------------------------------------
# Fizik
# ---------------------------------------------------------------------------

_kaydet(Teorem(
    "hiz", ["speed", "surat"],
    "hiz = mesafe / zaman", ("hiz", "mesafe", "zaman"),
    {"hiz": lambda v: _var(v, "mesafe") / _var(v, "zaman"),
     "mesafe": lambda v: _var(v, "hiz") * _var(v, "zaman"),
     "zaman": lambda v: _var(v, "mesafe") / _var(v, "hiz")}, "s = v·t"))

_kaydet(Teorem(
    "ivme", ["acceleration"],
    "ivme = (v - v0) / t", ("v0", "v", "t", "ivme"),
    {"v0": lambda v: _var(v, "v") - _var(v, "ivme") * _var(v, "t"),
     "v": lambda v: _var(v, "v0") + _var(v, "ivme") * _var(v, "t"),
     "t": lambda v: (_var(v, "v") - _var(v, "v0")) / _var(v, "ivme"),
     "ivme": lambda v: (_var(v, "v") - _var(v, "v0")) / _var(v, "t")}))

_kaydet(Teorem(
    "kuvvet", ["force"],
    "kuvvet = kutle * ivme", ("kutle", "ivme", "kuvvet"),
    {"kutle": lambda v: _var(v, "kuvvet") / _var(v, "ivme"),
     "ivme": lambda v: _var(v, "kuvvet") / _var(v, "kutle"),
     "kuvvet": lambda v: _var(v, "kutle") * _var(v, "ivme")}, "F = m·a"))

_kaydet(Teorem(
    "is", ["work"],
    "is = kuvvet * mesafe", ("kuvvet", "mesafe", "is"),
    {"kuvvet": lambda v: _var(v, "is") / _var(v, "mesafe"),
     "mesafe": lambda v: _var(v, "is") / _var(v, "kuvvet"),
     "is": lambda v: _var(v, "kuvvet") * _var(v, "mesafe")}, "W = F·d"))

_kaydet(Teorem(
    "kinetikEnerji", ["kineticEnergy"],
    "enerji = kutle*hiz^2/2", ("kutle", "hiz", "enerji"),
    {"kutle": lambda v: 2 * _var(v, "enerji") / _var(v, "hiz") ** 2,
     "hiz": lambda v: _m.sqrt(2 * _var(v, "enerji") / _var(v, "kutle")),
     "enerji": lambda v: _var(v, "kutle") * _var(v, "hiz") ** 2 / 2}))

_kaydet(Teorem(
    "potansiyelEnerji", ["potentialEnergy"],
    "enerji = kutle*ivme*yukseklik", ("kutle", "ivme", "yukseklik", "enerji"),
    {"kutle": lambda v: _var(v, "enerji") / (_var(v, "ivme") * _var(v, "yukseklik")),
     "ivme": lambda v: _var(v, "enerji") / (_var(v, "kutle") * _var(v, "yukseklik")),
     "yukseklik": lambda v: _var(v, "enerji") / (_var(v, "kutle") * _var(v, "ivme")),
     "enerji": lambda v: _var(v, "kutle") * _var(v, "ivme") * _var(v, "yukseklik")},
    "E = m·g·h (g ≈ 9.8)"))

_kaydet(Teorem(
    "guc", ["power"],
    "guc = is / zaman", ("is", "zaman", "guc"),
    {"is": lambda v: _var(v, "guc") * _var(v, "zaman"),
     "zaman": lambda v: _var(v, "is") / _var(v, "guc"),
     "guc": lambda v: _var(v, "is") / _var(v, "zaman")}, "P = W/t"))

_kaydet(Teorem(
    "basinc", ["pressure"],
    "basinc = kuvvet / alan", ("kuvvet", "alan", "basinc"),
    {"kuvvet": lambda v: _var(v, "basinc") * _var(v, "alan"),
     "alan": lambda v: _var(v, "kuvvet") / _var(v, "basinc"),
     "basinc": lambda v: _var(v, "kuvvet") / _var(v, "alan")}, "P = F/A"))

_kaydet(Teorem(
    "yogunluk", ["density"],
    "yogunluk = kutle / hacim", ("kutle", "hacim", "yogunluk"),
    {"kutle": lambda v: _var(v, "yogunluk") * _var(v, "hacim"),
     "hacim": lambda v: _var(v, "kutle") / _var(v, "yogunluk"),
     "yogunluk": lambda v: _var(v, "kutle") / _var(v, "hacim")}, "ρ = m/V"))

_kaydet(Teorem(
    "ohm", ["ohmsLaw"],
    "voltaj = akim * direnc", ("akim", "direnc", "voltaj"),
    {"akim": lambda v: _var(v, "voltaj") / _var(v, "direnc"),
     "direnc": lambda v: _var(v, "voltaj") / _var(v, "akim"),
     "voltaj": lambda v: _var(v, "akim") * _var(v, "direnc")}, "V = I·R"))

_kaydet(Teorem(
    "elektrikGuc", ["electricPower"],
    "guc = voltaj * akim", ("voltaj", "akim", "guc"),
    {"voltaj": lambda v: _var(v, "guc") / _var(v, "akim"),
     "akim": lambda v: _var(v, "guc") / _var(v, "voltaj"),
     "guc": lambda v: _var(v, "voltaj") * _var(v, "akim")}, "P = V·I"))

_kaydet(Teorem(
    "sicaklik", ["temperature", "fahrenheit"],
    "F = C*9/5 + 32", ("celsius", "fahrenheit"),
    {"celsius": lambda v: (_var(v, "fahrenheit") - 32) * 5 / 9,
     "fahrenheit": lambda v: _var(v, "celsius") * 9 / 5 + 32}))

# ---------------------------------------------------------------------------
# Finans ve diğer
# ---------------------------------------------------------------------------

_kaydet(Teorem(
    "basitFaiz", ["simpleInterest"],
    "faiz = anapara * oran * zaman / 100", ("anapara", "oran", "zaman", "faiz"),
    {"anapara": lambda v: 100 * _var(v, "faiz") / (_var(v, "oran") * _var(v, "zaman")),
     "oran": lambda v: 100 * _var(v, "faiz") / (_var(v, "anapara") * _var(v, "zaman")),
     "zaman": lambda v: 100 * _var(v, "faiz") / (_var(v, "anapara") * _var(v, "oran")),
     "faiz": lambda v: _var(v, "anapara") * _var(v, "oran") * _var(v, "zaman") / 100}))

_kaydet(Teorem(
    "bilesikFaiz", ["compoundInterest"],
    "sonuc = anapara*(1 + oran/100)^zaman", ("anapara", "oran", "zaman", "sonuc"),
    {"anapara": lambda v: _var(v, "sonuc") / (1 + _var(v, "oran") / 100) ** _var(v, "zaman"),
     "oran": lambda v: 100 * ((_var(v, "sonuc") / _var(v, "anapara")) ** (1 / _var(v, "zaman")) - 1),
     "zaman": lambda v: _m.log(_var(v, "sonuc") / _var(v, "anapara")) / _m.log(1 + _var(v, "oran") / 100),
     "sonuc": lambda v: _var(v, "anapara") * (1 + _var(v, "oran") / 100) ** _var(v, "zaman")}))

_kaydet(Teorem(
    "vki", ["bmi"],
    "vki = kutle / boy^2", ("kutle", "boy", "vki"),
    {"kutle": lambda v: _var(v, "vki") * _var(v, "boy") ** 2,
     "boy": lambda v: _m.sqrt(_var(v, "kutle") / _var(v, "vki")),
     "vki": lambda v: _var(v, "kutle") / _var(v, "boy") ** 2},
    "Vücut kitle indeksi"))

_kaydet(Teorem(
    "yaricapCevre", ["radiusFromCircumference"],
    "r = cevre / (2*pi)", ("r", "cevre"),
    {"r": lambda v: _var(v, "cevre") / (2 * _m.pi),
     "cevre": lambda v: 2 * _m.pi * _var(v, "r")}, "çember yarıçapı"))

_kaydet(Teorem(
    "hipotenuse", ["hypotenuse"],
    "c = sqrt(a^2 + b^2)", ("a", "b", "c"),
    {"a": lambda v: _m.sqrt(_var(v, "c") ** 2 - _var(v, "b") ** 2),
     "b": lambda v: _m.sqrt(_var(v, "c") ** 2 - _var(v, "a") ** 2),
     "c": lambda v: _m.sqrt(_var(v, "a") ** 2 + _var(v, "b") ** 2)},
    "pisagor ile aynı"))


# ---------------------------------------------------------------------------
# Arayüz
# ---------------------------------------------------------------------------

def teorem_bul(ad):
    """Ad/alias ile teorem ara; bulamazsa dostça hata."""
    if not isinstance(ad, str):
        raise TeoremHatasi("teorem adı metin olmalı: teorem(\"pisagor\", ...)")
    t = _KAYIT.get(ad)
    if t is None:
        # yumuşak arama: büyük/küçük harf duyarsız
        for anahtar, deger in _KAYIT.items():
            if anahtar.lower() == ad.lower():
                return deger
        benzer = sorted({t_.ad for t_ in _KAYIT.values()})
        raise TeoremHatasi(
            f"'{ad}' teoremi bulunamadı — mevcut teoremler için "
            f"teoremListesi() çağırın")
    return t


def teorem_coz(ad, verilen):
    """Bilinenleri ver, bilinmeyeni çöz → CozumListesi."""
    t = teorem_bul(ad)
    verilen = dict(verilen)
    # dostça değişken takma adları (ör. "kilo" → "kutle")
    for _k in list(verilen):
        if _k in _VAR_TAKMA:
            verilen.setdefault(_VAR_TAKMA[_k], verilen[_k])
    eksik = [d for d in t.degiskenler if d not in verilen]
    if len(eksik) == 0:
        raise TeoremHatasi(
            f"'{t.ad}' formülünde bilinmeyen kalmadı — bir değişkeni boş bırakın")
    if len(eksik) > 1:
        raise TeoremHatasi(
            f"'{t.ad}' için tek bilinmeyen bırakılmalı; eksikler: "
            + ", ".join(eksik))
    hedef = eksik[0]
    try:
        deger = t.cozuculer[hedef](verilen)
    except ZeroDivisionError:
        raise TeoremHatasi(f"'{t.ad}': sıfıra bölme — değerleri kontrol edin")
    except ValueError as e:
        raise TeoremHatasi(f"'{t.ad}' çözülemedi: {e}")
    return CozumListesi(hedef, [deger])


def teorem_bilgi(ad):
    """Teoremin formülünü ve değişkenlerini yazdırır."""
    t = teorem_bul(ad)
    satirlar = [f"{t.ad}:  {t.formul}"]
    satirlar.append("değişkenler: " + ", ".join(t.degiskenler))
    if t.bilgi:
        satirlar.append(t.bilgi)
    satirlar.append(f'kullanım: teorem("{t.ad}", "değişken", değer, ...)')
    return "\n".join(satirlar)


def teorem_listesi():
    """Bütün teoremler: ad + formül."""
    gorulen = set()
    satirlar = []
    for t in _KAYIT.values():
        if t.ad in gorulen:
            continue
        gorulen.add(t.ad)
        satirlar.append(f"{t.ad}:  {t.formul}")
    return "\n".join(satirlar)
