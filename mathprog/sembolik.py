"""
MathProg sembolik hesap motoru (mini CAS).

Bu modül, ifadeleri *sayısal olarak değil* sembolik olarak saklar:
x^2 + 2*x gibi ifadeler x'in değerini bilmeden işlenir; türev, integral,
denklem çözümü, genişletme, çarpanlara ayırma gibi işlemler yapılır.

Temel tasarım:
  - Ifade ağacı: Sabit, Sembol, Toplam, Carpim, Us, Fonk, Denklem
  - "Akıllı kurucular" (topla, carp, us_al, bolme): her birleşimde
    otomatik sadeleştirme yapar (x - x = 0, x*x = x^2, 2x + 3x = 5x ...)
  - Her işlem `iz` (adım listesi) alabilir; adım adım Türkçe açıklama
    üretilir — MathProg'e özgü 'acikla' özelliğinin temelidir.
  - Bölme, negatif kuvvetle temsil edilir: a/b = a * b^(-1).

Kesinlik: sayılar int ve fractions.Fraction ile tutulur;
1/3 + 1/6 tam olarak 1/2 olur.
"""

from fractions import Fraction
import math


# =========================================================================
# İfade ağacı düğümleri
# =========================================================================

class Ifade:
    """Tüm sembolik ifadelerin atası. Operatör aşırı yüklemeleri testler
    ve kolay kullanım içindir."""

    def __add__(self, d):
        return topla(self, cevir(d))

    def __radd__(self, d):
        return topla(cevir(d), self)

    def __sub__(self, d):
        return topla(self, neg(cevir(d)))

    def __rsub__(self, d):
        return topla(cevir(d), neg(self))

    def __mul__(self, d):
        return carp(self, cevir(d))

    def __rmul__(self, d):
        return carp(cevir(d), self)

    def __truediv__(self, d):
        return bolme(self, cevir(d))

    def __rtruediv__(self, d):
        return bolme(cevir(d), self)

    def __pow__(self, d):
        return us_al(self, cevir(d))

    def __neg__(self):
        return neg(self)

    def __eq__(self, d):
        # Yapısal eşitlik (matematiksel eşitlik sadelestir ile denenir)
        return isinstance(d, Ifade) and metin(self) == metin(d)

    def __hash__(self):
        return hash(metin(self))


class Sabit(Ifade):
    """Sayı: int, float veya Fraction."""

    def __init__(self, deger):
        self.deger = deger


class Sembol(Ifade):
    """Değişken adı: x, y, pi ..."""

    def __init__(self, ad):
        self.ad = ad


class Toplam(Ifade):
    """Toplam (n-ary): uyeler[0] + uyeler[1] + ..."""

    def __init__(self, uyeler):
        self.uyeler = list(uyeler)


class Carpim(Ifade):
    """Çarpım (n-ary): uyeler[0] * uyeler[1] * ..."""

    def __init__(self, uyeler):
        self.uyeler = list(uyeler)


class Us(Ifade):
    """Üs: taban ^ kuvvet. (Bölme de negatif kuvvettir: a/b = a*b^-1)"""

    def __init__(self, taban, kuvvet):
        self.taban = taban
        self.kuvvet = kuvvet


class Fonk(Ifade):
    """Fonksiyon: sin(x), ln(x), sqrt(x) ..."""

    def __init__(self, ad, argumanlar):
        self.ad = ad
        self.argumanlar = list(argumanlar)


class Denklem(Ifade):
    """Eşitlik: sol = sag (yalnızca coz/acikla içinde anlam taşır)."""

    def __init__(self, sol, sag):
        self.sol = sol
        self.sag = sag


class CozumListesi:
    """coz() sonucu: değişken adı ve bulunan değerler."""

    def __init__(self, degisken, degerler, notlar=None):
        self.degisken = degisken
        self.degerler = list(degerler)
        self.notlar = notlar or []


# =========================================================================
# Yardımcılar
# =========================================================================

def sayi_mi(x):
    return isinstance(x, (int, float, Fraction)) and not isinstance(x, bool)


def tam_mi(x):
    return isinstance(x, int) or (isinstance(x, Fraction) and x.denominator == 1)


def cevir(d):
    """Python değerini Ifade'ye çevirir."""
    if isinstance(d, Ifade):
        return d
    if isinstance(d, bool):
        raise ValueError("bool sembolik ifadeye çevrilemez")
    if isinstance(d, (int, float, Fraction)):
        return Sabit(d)
    raise ValueError(f"sembolik ifadeye çevrilemez: {d!r}")


def adim(iz, metin):
    """Açıklama adımını kaydeder (iz=None ise sessiz çalışır)."""
    if iz is not None:
        iz.append(metin)


def _sayi_birlestir(a, b, op):
    """İki sayıyı kesin sonuçla birleştirir; kesin değilse None döndürür."""
    if op == "+" and isinstance(a, float) or isinstance(b, float):
        return a + b
    if op == "*":
        return a * b
    return None


def _esit(a, b):
    """İki ifadenin yapısal (ve sayısal katılamada) eşitliği."""
    if a is None or b is None:
        return a is b
    if sayi_mi(a) and sayi_mi(b):
        return Fraction(a) == Fraction(b) if _rasyonel(a) and _rasyonel(b) else a == b
    return metin(a) == metin(b)


def _rasyonel(x):
    return isinstance(x, (int, Fraction))


def _ad(x):
    """Değişken adını normalize eder: Sembol("x") -> "x"."""
    return x.ad if isinstance(x, Sembol) else str(x)


def serbest_simgeler(f):
    """İfadedeki serbest değişken adları kümesi (pi, e dahil)."""
    sonuc = set()
    _topla_simgeler(f, sonuc)
    return sonuc


def _topla_simgeler(f, hedef):
    if isinstance(f, Sembol):
        hedef.add(f.ad)
    elif isinstance(f, Toplam) or isinstance(f, Carpim):
        for u in f.uyeler:
            _topla_simgeler(u, hedef)
    elif isinstance(f, Us):
        _topla_simgeler(f.taban, hedef)
        _topla_simgeler(f.kuvvet, hedef)
    elif isinstance(f, Fonk):
        for a in f.argumanlar:
            _topla_simgeler(a, hedef)
    elif isinstance(f, Denklem):
        _topla_simgeler(f.sol, hedef)
        _topla_simgeler(f.sag, hedef)


# =========================================================================
# Akıllı kurucular — her birleşimde otomatik sadeleştirme
# =========================================================================

def topla(a, b, iz=None):
    """a + b (benzer terimleri birleştirir, sıfırları atar)."""
    return _toplam_kur([a, b], iz)


def _toplam_kur(uyeler, iz=None):
    parcalar = []
    for u in uyeler:
        u = cevir(u)
        if isinstance(u, Toplam):
            parcalar.extend(u.uyeler)
        else:
            parcalar.append(u)

    # Terimleri benzerliğe göre grupla: benzer gövdelerin katsayıları toplanır
    gruplar = {}   # anahtar -> (katsayı: sayı, gövde: Ifade)
    sabitler = 0
    for t in parcalar:
        k, govde = _terim_parcala(t)
        if govde is None:   # saf sayı
            sabitler = _sayi_topla(sabitler, k)
            continue
        anahtar = metin(govde)
        if anahtar in gruplar:
            eski_k, eski_g = gruplar[anahtar]
            gruplar[anahtar] = (_sayi_topla(eski_k, k), eski_g)
        else:
            gruplar[anahtar] = (k, govde)

    terimler = []
    # Terimler derecesine göre büyükten küçüğe; sabit en sonda
    for anahtar in sorted(gruplar.keys(), key=lambda a: (-_terim_derece(gruplar[a][1]), a)):
        k, govde = gruplar[anahtar]
        if _sifir_mi(k):
            adim(iz, f"'{metin(govde)}' terimleri birbirini götürdü")
            continue
        terimler.append(_tek_carpan_mi(k, govde))

    if not _sifir_mi(sabitler):
        terimler.append(Sabit(sabitler))

    if not terimler:
        return Sabit(0)
    if len(terimler) == 1:
        return terimler[0]
    return Toplam(terimler)


def _terim_derece(govde):
    """Toplam teriminin kabaca derecesi (sıralama için)."""
    if isinstance(govde, Sabit):
        return 0
    if isinstance(govde, Sembol):
        return 1
    if isinstance(govde, Us):
        if isinstance(govde.kuvvet, Sabit) and _rasyonel(govde.kuvvet.deger):
            if isinstance(govde.taban, Sembol):
                return govde.kuvvet.deger
            return _terim_derece(govde.taban) * govde.kuvvet.deger
        return 2
    if isinstance(govde, Carpim):
        return sum(_terim_derece(u) for u in govde.uyeler)
    if isinstance(govde, Toplam):
        return max(_terim_derece(u) for u in govde.uyeler)
    return 3   # Fonk vb.


def _sayi_topla(a, b):
    if isinstance(a, float) or isinstance(b, float):
        return a + b
    return _norm(Fraction(a) + Fraction(b))


def _sayi_carp(a, b):
    if isinstance(a, float) or isinstance(b, float):
        return a * b
    return _norm(Fraction(a) * Fraction(b))


def _norm(x):
    """Fraction(5,1) gibi değerleri int'e indirger."""
    if isinstance(x, Fraction) and x.denominator == 1:
        return int(x)
    return x


def _sifir_mi(x):
    return sayi_mi(x) and x == 0


def _bir_mi(x):
    return sayi_mi(x) and x == 1


def _tek_carpan_mi(k, govde):
    """k * govde ifadesini kurar (1 * x -> x gibi). k ham sayıdır."""
    if govde is None:
        return Sabit(k)
    if _bir_mi(k):
        return govde
    return carp(Sabit(k), govde)


def _terim_parcala(t):
    """Bir toplam terimini (katsayı, gövde) olarak ayırır.
    Katsayı ham sayıdır; saf sayıda gövde None'dır.
    Örn: -6*x^2 -> (-6, x^2)"""
    t = cevir(t)
    if isinstance(t, Sabit):
        return t.deger, None
    if isinstance(t, Carpim):
        k = 1
        govde_carpanlar = []
        for u in t.uyeler:
            if isinstance(u, Sabit):
                k = _sayi_carp(k, u.deger)
            else:
                govde_carpanlar.append(u)
        if not govde_carpanlar:
            return k, None
        govde = _carp_kur(govde_carpanlar, iz=None)
        return k, govde
    return 1, t


def carp(a, b, iz=None):
    """a * b (aynı tabanları birleştirir: x*x -> x^2, sabitleri çarpar)."""
    return _carp_kur([a, b], iz)


def _carp_kur(uyeler, iz=None):
    parcalar = []
    for u in uyeler:
        u = cevir(u)
        if isinstance(u, Carpim):
            parcalar.extend(u.uyeler)
        else:
            parcalar.append(u)

    katsayi = 1
    tabanlar = {}   # metin(taban) -> [taban, toplam kuvvet]

    for p in parcalar:
        if isinstance(p, Sabit):
            katsayi = _sayi_carp(katsayi, p.deger)
            continue
        if isinstance(p, Us):
            taban, kuvvet = p.taban, p.kuvvet
        else:
            taban, kuvvet = p, Sabit(1)
        anahtar = metin(taban)
        if anahtar in tabanlar:
            eski_taban, eski_kuvvet = tabanlar[anahtar]
            tabanlar[anahtar] = (eski_taban, topla(eski_kuvvet, kuvvet))
        else:
            tabanlar[anahtar] = (taban, kuvvet)

    if _sifir_mi(katsayi):
        return Sabit(0)

    carpanlar = []
    for anahtar in sorted(tabanlar.keys()):
        taban, kuvvet = tabanlar[anahtar]
        if _sifir_mi(kuvvet):
            continue
        if _bir_mi(kuvvet):
            carpanlar.append(taban)
        else:
            carpanlar.append(us_al(taban, kuvvet))

    if not carpanlar:
        return Sabit(katsayi)
    if _bir_mi(katsayi) and len(carpanlar) == 1:
        return carpanlar[0]
    govde = carpanlar[0] if len(carpanlar) == 1 else Carpim(carpanlar)
    if _bir_mi(katsayi):
        return govde
    return Carpim([Sabit(katsayi)] + carpanlar) if len(carpanlar) >= 1 else Sabit(katsayi)


def _sabit_deger(p):
    return p.deger if isinstance(p, Sabit) else None


def neg(a):
    """-a"""
    return carp(Sabit(-1), cevir(a))


def bolme(a, b, iz=None):
    """a / b  ==  a * b^(-1)"""
    b = cevir(b)
    if _sifir_mi(_sabit_deger(b) if isinstance(b, Sabit) else None) or (
            isinstance(b, Sabit) and b.deger == 0):
        raise ValueError("sembolik sıfıra bölme")
    return carp(cevir(a), us_al(b, Sabit(-1)), iz)


def us_al(taban, kuvvet, iz=None):
    """taban ^ kuvvet — kural tabanlı sadeleştirme."""
    taban = cevir(taban)
    kuvvet = cevir(kuvvet)

    # 1) Sayısal üs sadeleştirmeleri
    if isinstance(kuvvet, Sabit):
        kv = kuvvet.deger
        if kv == 0:
            return Sabit(1)
        if kv == 1:
            return taban
        if isinstance(taban, Sabit):
            tv = taban.deger
            if isinstance(tv, float) or isinstance(kv, float):
                return Sabit(tv ** kv)
            if _rasyonel(tv) and tam_mi(kv):
                try:
                    sonuc = Fraction(tv) ** int(kv)
                except ZeroDivisionError:
                    # 0^-1 gibi tanımsız durumlar sembolik kalsın
                    return Us(taban, kuvvet)
                return Sabit(int(sonuc) if sonuc.denominator == 1 else sonuc)
            if kv == 0.5 and _rasyonel(tv) and tv >= 0:
                return _kok_basitlestir(tv, iz)

    # 2) (x^a)^b -> x^(a*b) (sayısal kuvvetlerde)
    if isinstance(taban, Us) and isinstance(kuvvet, Sabit) and isinstance(taban.kuvvet, Sabit):
        return us_al(taban.taban, _sayi_carp(taban.kuvvet.deger, kuvvet.deger), iz)

    # 3) (a*b)^n -> a^n * b^n (tam sayı kuvvetlerde)
    if isinstance(taban, Carpim) and isinstance(kuvvet, Sabit) and tam_mi(kuvvet.deger):
        return _carp_kur([us_al(u, kuvvet) for u in taban.uyeler], iz)

    # 4) (a^m)^n tabanı kuvvetin kendisi çarpım/zincir değilse korunur
    return Us(taban, kuvvet)


def _kok_basitlestir(n, iz=None):
    """√n sadeleştirmesi: √8 -> 2*√2, √9 -> 3."""
    fr = Fraction(n)
    if fr < 0:
        return Us(Sabit(fr), Sabit(Fraction(1, 2)))
    pay, payda = fr.numerator, fr.denominator
    if pay == 0:
        return Sabit(0)
    # Tam kare mi?
    k = math.isqrt(pay)
    if k * k == pay:
        d = math.isqrt(payda)
        if d * d == payda:
            return Sabit(Fraction(k, d))
    # En büyük tam kare böleni çıkar: √8 = 2√2
    bolen, kalan = 1, pay
    for i in range(math.isqrt(pay), 1, -1):
        if pay % (i * i) == 0:
            bolen, kalan = i, pay // (i * i)
            break
    sonuc_kok = Us(Sabit(kalan), Sabit(Fraction(1, 2)))
    katsayi = _norm(Fraction(bolen, payda))
    # DİKKAT: burada carp() KULLANILMAZ — us_al yeniden tetiklenip
    # sonsuz döngüye girebilir; ham düğüm kurulur.
    sonuc = sonuc_kok if _bir_mi(katsayi) else Carpim([Sabit(katsayi), sonuc_kok])
    adim(iz, f"√{fr} = {metin(sonuc)} (tam kare bölen çıkarıldı)")
    return sonuc


# =========================================================================
# Fonksiyon sadeleştirmeleri ve sayısal değerlendirme
# =========================================================================

_BILINEN = {
    # (fonk, argüman metni) -> sonuç
    ("sin", "0"): Sabit(0),
    ("cos", "0"): Sabit(1),
    ("tan", "0"): Sabit(0),
    ("exp", "0"): Sabit(1),
    ("ln", "1"): Sabit(0),
    ("sqrt", "0"): Sabit(0),
    ("sqrt", "1"): Sabit(1),
    ("asin", "0"): Sabit(0),
    ("atan", "0"): Sabit(0),
}


def fonk_kur(ad, argumanlar, iz=None):
    """Fonk düğümü kurar; bilinen ve kök sadeleştirmelerini yapar."""
    argumanlar = [cevir(a) for a in argumanlar]
    anahtar = (ad, metin(argumanlar[0])) if len(argumanlar) == 1 else None
    if anahtar in _BILINEN:
        return _BILINEN[anahtar]
    if ad == "sqrt" and len(argumanlar) == 1:
        a = argumanlar[0]
        if isinstance(a, Sabit) and _rasyonel(a.deger) and a.deger >= 0:
            return _kok_basitlestir(a.deger, iz)
        if isinstance(a, Us) and isinstance(a.kuvvet, Sabit) and tam_mi(a.kuvvet.deger):
            kv = a.kuvvet.deger
            if kv % 2 == 0:
                return us_al(a.taban, Sabit(kv // 2))
    if ad == "exp" and len(argumanlar) == 1 and isinstance(argumanlar[0], Sabit):
        pass
    return Fonk(ad, argumanlar)


def degerlendir(f, atamalar=None):
    """İfadedeki sembollere değer koyup sayısal sonuç üretir."""
    atamalar = atamalar or {}
    return _degerlendir(cevir(f), atamalar)


def _degerlendir(f, atamalar):
    if isinstance(f, Sabit):
        return f.deger
    if isinstance(f, Sembol):
        if f.ad in atamalar:
            return atamalar[f.ad]
        if f.ad == "pi":
            return math.pi
        if f.ad == "e":
            return math.e
        if f.ad == "tau":
            return math.tau
        raise ValueError(f"'{f.ad}' için değer verilmedi")
    if isinstance(f, Toplam):
        return sum(_degerlendir(u, atamalar) for u in f.uyeler)
    if isinstance(f, Carpim):
        sonuc = 1
        for u in f.uyeler:
            sonuc *= _degerlendir(u, atamalar)
        return sonuc
    if isinstance(f, Us):
        return _degerlendir(f.taban, atamalar) ** _degerlendir(f.kuvvet, atamalar)
    if isinstance(f, Fonk):
        a = [_degerlendir(x, atamalar) for x in f.argumanlar]
        return _MAT_FONK[f.ad](*a)
    raise ValueError("bu ifade sayısal değerlendirilemez")


_MAT_FONK = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "exp": math.exp, "ln": math.log, "sqrt": math.sqrt,
    "log": (lambda x, t=10: math.log10(x) if t == 10 else math.log(x, t)),
    "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
}


def yerine_koy(f, ad, deger, iz=None):
    """f ifadesindeki 'ad' sembolünü 'deger' ile değiştirir."""
    f = cevir(f)
    ad = _ad(ad)
    deger = cevir(deger)
    sonuc = _yerine(f, ad, deger)
    adim(iz, f"'{ad}' yerine {metin(deger)} kondu")
    return sadelestir(sonuc, iz)


def _yerine(f, ad, deger):
    if isinstance(f, Sembol):
        return deger if f.ad == ad else f
    if isinstance(f, Sabit):
        return f
    if isinstance(f, Toplam):
        return _toplam_kur([_yerine(u, ad, deger) for u in f.uyeler])
    if isinstance(f, Carpim):
        return _carp_kur([_yerine(u, ad, deger) for u in f.uyeler])
    if isinstance(f, Us):
        return us_al(_yerine(f.taban, ad, deger), _yerine(f.kuvvet, ad, deger))
    if isinstance(f, Fonk):
        return fonk_kur(f.ad, [_yerine(a, ad, deger) for a in f.argumanlar])
    if isinstance(f, Denklem):
        return Denklem(_yerine(f.sol, ad, deger), _yerine(f.sag, ad, deger))
    return f


# =========================================================================
# Genişletme (expand) ve çarpanlara ayırma (factor)
# =========================================================================

def genislet(f, iz=None):
    """Çarpımları toplamlara dağıtır, (a+b)^n'i açar."""
    f = cevir(f)
    return _genislet(f, iz)


def _genislet(f, iz):
    if isinstance(f, Carpim):
        sonuc = Sabit(1)
        for u in f.uyeler:
            u = _genislet(u, iz)
            sonuc = _dagit(sonuc, u, iz)
        return sonuc
    if isinstance(f, Us):
        taban = _genislet(f.taban, iz)
        if isinstance(f.kuvvet, Sabit) and tam_mi(f.kuvvet.deger) and \
                f.kuvvet.deger >= 2 and isinstance(taban, Toplam):
            n = int(f.kuvvet.deger)
            adim(iz, f"({metin(taban)})^{n} açıldı")
            sonuc = taban
            for _ in range(n - 1):
                sonuc = _dagit(sonuc, taban, None)
            return _genislet(sonuc, None)
        return us_al(taban, _genislet(f.kuvvet, iz))
    if isinstance(f, Toplam):
        return _toplam_kur([_genislet(u, iz) for u in f.uyeler])
    return f


def _dagit(a, b, iz):
    """a * b çarpımını toplamlara dağıtır."""
    if isinstance(a, Toplam) or isinstance(b, Toplam):
        adim(iz, "çarpım toplama dağıtıldı")
        terimler = []
        a_uyeler = a.uyeler if isinstance(a, Toplam) else [a]
        b_uyeler = b.uyeler if isinstance(b, Toplam) else [b]
        for x in a_uyeler:
            for y in b_uyeler:
                terimler.append(carp(x, y))
        return _toplam_kur(terimler)
    return carp(a, b)


def carpanla(f, iz=None):
    """Ortak çarpan çıkarır ve basit kalıpları tanır (a²-b², tam kare)."""
    f = _genislet(cevir(f), None)
    if not isinstance(f, Toplam):
        return f

    # 1) Terimlerin ortak çarpanını bul ve dışarı çıkar
    ortak = _ortak_carpan(f.uyeler)
    if ortak is not None and not _bir_mi(_sabit_deger(ortak) if isinstance(ortak, Sabit) else 1):
        ic = _toplam_kur([bolme(u, ortak) for u in f.uyeler])
        adim(iz, f"ortak çarpan dışarı çıkarıldı: {metin(ortak)}")
        return carp(ortak, _carpanla_ic(ic, iz))
    return _carpanla_ic(f, iz)


def _carpanla_ic(f, iz):
    """a²-b² kalıbını dener."""
    if not isinstance(f, Toplam) or len(f.uyeler) != 2:
        return f
    artılar, eksiler = [], []
    for u in f.uyeler:
        k, g = _terim_parcala(u)
        if _rasyonel(k) and k < 0:
            eksiler.append(_tek_carpan_mi(_norm(-Fraction(k)), g))
        else:
            artılar.append(_tek_carpan_mi(k, g))
    if len(artılar) == 1 and len(eksiler) == 1:
        a = _tam_kare_mi(artılar[0])
        b = _tam_kare_mi(eksiler[0])
        if a is not None and b is not None:
            adim(iz, "a² - b² = (a - b)(a + b) kalıbı uygulandı")
            return carp(topla(a, neg(b)), topla(a, b))
    return f


def _tam_kare_mi(u):
    """u ifadesi bir ifadenin karesi ise o ifadeyi döndürür."""
    if isinstance(u, Us) and isinstance(u.kuvvet, Sabit) and u.kuvvet.deger == 2:
        return u.taban
    if sayi_mi(_sabit_deger(u) if isinstance(u, Sabit) else None) or isinstance(u, Sabit):
        v = u.deger
        if _rasyonel(v) and v >= 0:
            k = math.isqrt(Fraction(v).numerator)
            d = math.isqrt(Fraction(v).denominator)
            if k * k == Fraction(v).numerator and d * d == Fraction(v).denominator:
                return Sabit(Fraction(k, d))
    return None


def _ortak_carpan(uyeler):
    """Terimlerin ortak çarpanını bulur (sayısal EBOB + ortak sembolik çarpanlar)."""
    carpanlar = []
    for u in uyeler:
        k, g = _terim_parcala(u)
        carpanlar.append((k, g))
    # Sayısal kısım: EBOB
    try:
        sayisal = 0
        for k, g in carpanlar:
            if not _rasyonel(k):
                return None
            fr = Fraction(k)
            sayisal = math.gcd(sayisal, abs(fr.numerator)) if sayisal else abs(fr.numerator)
            payda_lcm = 1
        # paydaların EKOK'u ile payları topla
        payda = 1
        for k, g in carpanlar:
            payda = payda * Fraction(k).denominator // math.gcd(payda, Fraction(k).denominator)
        sayisal = Fraction(sayisal, payda)
    except (ValueError, TypeError, ZeroDivisionError):
        return None
    if sayisal == 0:
        return None
    # Sembolik ortak çarpanlar: ilk terimin çarpanları, diğerlerinde tam kuvvetiyle var mı?
    _, ilk_g = carpanlar[0]
    if ilk_g is None:
        return Sabit(sayisal) if sayisal != 1 else None
    adaylar = _duz_carpanlar(ilk_g)
    ortak_son = []
    for taban, kuvvet in adaylar:
        en_az = kuvvet
        for _, g in carpanlar[1:]:
            d = _bul_carpan(g, taban)
            if d is None:
                en_az = None
                break
            en_az = min(en_az, d) if isinstance(en_az, (int, float, Fraction)) and isinstance(d, (int, float, Fraction)) else None
        if en_az is not None and en_az > 0:
            ortak_son.append((taban, en_az))
    parcalar = [Sabit(sayisal)] if sayisal != 1 else []
    for taban, kuvvet in ortak_son:
        parcalar.append(us_al(taban, Sabit(kuvvet)))
    if not parcalar:
        return None
    return _carp_kur(parcalar)


def _duz_carpanlar(g):
    """Carpim/Us ağacını (taban, kuvvet) listesine düzleştirir."""
    if isinstance(g, Carpim):
        sonuc = []
        for u in g.uyeler:
            sonuc.extend(_duz_carpanlar(u))
        return sonuc
    if isinstance(g, Us):
        if isinstance(g.kuvvet, Sabit):
            return [(g.taban, g.kuvvet.deger)]
        return [(g, 1)]
    return [(g, 1)]


def _bul_carpan(g, taban):
    """g içindeki 'taban' kuvvetini döndürür (yoksa None)."""
    if g is None:
        return None
    for t, k in _duz_carpanlar(g):
        if _esit(t, taban):
            return k
    return None


# =========================================================================
# Sadeleştirme
# =========================================================================

def sadelestir(f, iz=None):
    """Önce kesir sadeleştirme (pay/payda görünürken), sonra genislet +
    benzer terimleri topla + kök sadeleştir."""
    f = cevir(f)
    # 1) Kesir sadeleştirme — genişletmeden ÖNCE denenmeli ki pay/payda
    #    yapısı kaybolmasın: (x^2-1)/(x-1) -> x+1
    sonuc = _kesir_sadelestir(f, iz)
    if metin(sonuc) != metin(f):
        adim(iz, f"sadeleştirilmiş sonuç: {metin(sonuc)}")
        return sonuc
    # 2) Genişlet ve benzer terimleri topla
    genis = _genislet(f, iz)
    sonuc = _toplam_yeniden_kur(genis, iz)
    if metin(sonuc) != metin(f):
        adim(iz, f"sadeleştirilmiş sonuç: {metin(sonuc)}")
    return sonuc


def _toplam_yeniden_kur(f, iz):
    if isinstance(f, Toplam):
        return _toplam_kur([_toplam_yeniden_kur(u, iz) for u in f.uyeler], iz)
    if isinstance(f, Carpim):
        return _carp_kur([_toplam_yeniden_kur(u, iz) for u in f.uyeler], iz)
    if isinstance(f, Us):
        return us_al(_toplam_yeniden_kur(f.taban, iz), _toplam_yeniden_kur(f.kuvvet, iz))
    return f


def _kesir_sadelestir(f, iz):
    """pay/payda biçimindeki ifadelerde polinom bölmeyi dener."""
    if isinstance(f, Toplam):
        return _toplam_kur([_kesir_sadelestir(u, iz) for u in f.uyeler])
    pay, payda = _pay_payda_ayir(f)
    if payda is None:
        return f
    for v in serbest_simgeler(pay):
        a = polinom_katsayilari(pay, v)
        b = polinom_katsayilari(payda, v)
        if a is None or b is None:
            continue
        bolum, kalan = _polinom_bol(a, b, v)
        if not kalan:
            adim(iz, f"({metin(pay)}) / ({metin(payda)}) pay-payda sadeleşti")
            return _poly_ifade(bolum, v)
    return f


def _pay_payda_ayir(f):
    """İfadeyi pay ve payda olarak ayırır (negatif kuvvetten dolayı)."""
    parcalar = f.uyeler if isinstance(f, Carpim) else [f]
    pay = []
    payda = []
    for p in parcalar:
        if isinstance(p, Us) and isinstance(p.kuvvet, Sabit):
            kv = p.kuvvet.deger
            if _rasyonel(kv) and kv < 0:
                payda.append(us_al(p.taban, Sabit(-kv)))
                continue
        if isinstance(p, Sabit) and _rasyonel(p.deger) and Fraction(p.deger).denominator != 1:
            fr = Fraction(p.deger)
            pay.append(Sabit(fr.numerator))
            payda.append(Sabit(fr.denominator))
            continue
        pay.append(p)
    if not payda:
        return f, None
    return _carp_kur(pay) if pay else Sabit(1), _carp_kur(payda)


# =========================================================================
# Polinom araçları
# =========================================================================

def polinom_katsayilari(f, v):
    """f ifadesini v değişkenine göre polinom olarak okur.
    Sonuç: {derece: katsayı Ifade}; polinom değilse None."""
    f = cevir(f)
    sonuc = {}
    if _ekle_poly(sonuc, f, v) is None:
        return None
    return sonuc


def _ekle_poly(hedef, f, v):
    """hedef sözlüğüne f'nin polinom terimlerini ekler (başarısızsa None)."""
    if isinstance(f, Sabit):
        hedef[0] = topla(hedef.get(0, Sabit(0)), f)
        return hedef
    if isinstance(f, Sembol):
        if f.ad == v:
            hedef[1] = topla(hedef.get(1, Sabit(0)), Sabit(1))
            return hedef
        hedef[0] = topla(hedef.get(0, Sabit(0)), f)
        return hedef
    if isinstance(f, Toplam):
        for u in f.uyeler:
            if _ekle_poly(hedef, u, v) is None:
                return None
        return hedef
    if isinstance(f, Carpim):
        sonuc = {0: Sabit(1)}
        for u in f.uyeler:
            alt = {}
            if _ekle_poly(alt, u, v) is None:
                return None
            sonuc = _poly_carp(sonuc, alt)
        for d, k in sonuc.items():
            hedef[d] = topla(hedef.get(d, Sabit(0)), k)
        return hedef
    if isinstance(f, Us):
        if not (isinstance(f.kuvvet, Sabit) and tam_mi(f.kuvvet.deger) and f.kuvvet.deger >= 0):
            return None
        alt = {}
        if _ekle_poly(alt, f.taban, v) is None:
            return None
        n = int(f.kuvvet.deger)
        sonuc = {0: Sabit(1)}
        for _ in range(n):
            sonuc = _poly_carp(sonuc, alt)
        for d, k in sonuc.items():
            hedef[d] = topla(hedef.get(d, Sabit(0)), k)
        return hedef
    return None   # Fonk vb. polinom değil


def _poly_ifade(p, x):
    """Polinom sözlüğünü {derece: katsayı} -> ifade'ye çevirir."""
    if not p:
        return Sabit(0)
    terimler = []
    for d, k in p.items():
        if d == 0:
            terimler.append(k)
        elif d == 1:
            terimler.append(carp(k, Sembol(x)))
        else:
            terimler.append(carp(k, us_al(Sembol(x), Sabit(d))))
    return _toplam_kur(terimler)


def _poly_carp(a, b):
    sonuc = {}
    for da, ka in a.items():
        for db, kb in b.items():
            sonuc[da + db] = topla(sonuc.get(da + db, Sabit(0)), carp(ka, kb))
    return sonuc


def _poly_topla(a, b):
    sonuc = dict(a)
    for d, k in b.items():
        sonuc[d] = topla(sonuc.get(d, Sabit(0)), k)
    return {d: k for d, k in sonuc.items()
            if not (isinstance(k, Sabit) and k.deger == 0)}


def _poly_cikar(a, b):
    return _poly_topla(a, {d: neg(k) for d, k in b.items()})


def _polinom_bol(a, b, v):
    """Polinom bölmeyi yapar; (bölüm, kalan) döndürür — ikisi de dict."""
    if not b:
        raise ValueError("sıfır polinomla bölme")
    b_derece = max(b)
    b_bas = b[b_derece]
    kalan = dict(a)
    bolum = {}
    adim_sayisi = 0
    while kalan:
        adim_sayisi += 1
        if adim_sayisi > 100:
            raise ValueError("polinom bölmesi yakınsamadı")
        d = max(kalan)
        if d < b_derece:
            break
        k = bolme(kalan[d], b_bas)
        bolum[d - b_derece] = topla(bolum.get(d - b_derece, Sabit(0)), k)
        ekle = {d - b_derece + dd: carp(k, bk) for dd, bk in b.items()}
        kalan = _poly_cikar(kalan, ekle)
        kalan = {d: x for d, x in kalan.items()
                 if not (isinstance(x, Sabit) and x.deger == 0)}
    return bolum, kalan


# =========================================================================
# Türev
# =========================================================================

def turev(f, x, iz=None):
    """f'nin x'e göre türevi. Adım adım kural isimleriyle açıklanır."""
    f = cevir(f)
    return _turev(f, _ad(x), iz)


def _turev(f, x, iz):
    if isinstance(f, Sabit):
        adim(iz, f"'{metin(f)}' sabittir, türevi 0'dır")
        return Sabit(0)
    if isinstance(f, Sembol):
        if f.ad == x:
            return Sabit(1)
        adim(iz, f"'{metin(f)}' sabit kabul edilir, türevi 0'dır")
        return Sabit(0)
    if isinstance(f, Toplam):
        adim(iz, "toplam kuralı: terim terim türev alınır")
        return _toplam_kur([_turev(u, x, iz) for u in f.uyeler])
    if isinstance(f, Carpim):
        if len(f.uyeler) == 2:
            u, v = f.uyeler
            du, dv = _turev(u, x, None), _turev(v, x, None)
            adim(iz, f"çarpım kuralı: (uv)' = u'v + uv' = {metin(topla(carp(du, v), carp(u, dv)))}")
            return topla(carp(du, v), carp(u, dv))
        adim(iz, "çarpım kuralı (çoklu): her terim sırayla türevlenir")
        terimler = []
        for i, u in enumerate(f.uyeler):
            d = _turev(u, x, None)
            digerleri = [v for j, v in enumerate(f.uyeler) if j != i]
            terimler.append(_carp_kur([d] + digerleri))
        return _toplam_kur(terimler)
    if isinstance(f, Us):
        return _turev_us(f, x, iz)
    if isinstance(f, Fonk):
        return _turev_fonk(f, x, iz)
    raise ValueError(f"'{metin(f)}' türevlenemedi")


def _turev_us(f, x, iz):
    if isinstance(f.kuvvet, Sabit) and not _var_mi(f.kuvvet, x):
        n = f.kuvvet.deger
        ic = _turev(f.taban, x, iz)
        # DİKKAT: carp iki çarpan alır; zincir kuralı iç türevle
        # ÇARPILARAK birleştirilmeli (üçüncü argüman 'iz' izleyicisidir!)
        sonuc = carp(carp(Sabit(n), us_al(f.taban, Sabit(n - 1))), ic)
        adim(iz, f"kuvvet kuralı: ({metin(f.taban)})^{metin(f.kuvvet)} -> {metin(sonuc)}")
        return sonuc
    if not _var_mi(f.taban, x):
        raise ValueError("kuvvet fonksiyonunun türevi desteklenmiyor (faz 3)")
    raise ValueError("bu üs biçiminin türevi desteklenmiyor")


def _turev_fonk(f, x, iz):
    if len(f.argumanlar) != 1:
        raise ValueError("şu an yalnızca tek değişkenli fonksiyonlar türevlenebilir")
    u = f.argumanlar[0]
    du = _turev(u, x, None)
    ad = f.ad
    ic = None
    if ad == "sin":
        ic = fonk_kur("cos", [u])
        kural = "sin(u)' = cos(u)"
    elif ad == "cos":
        ic = neg(fonk_kur("sin", [u]))
        kural = "cos(u)' = -sin(u)"
    elif ad == "tan":
        ic = bolme(1, us_al(fonk_kur("cos", [u]), Sabit(2)))
        kural = "tan(u)' = 1/cos²(u)"
    elif ad == "exp":
        ic = fonk_kur("exp", [u])
        kural = "exp(u)' = exp(u)"
    elif ad == "ln":
        ic = bolme(1, u)
        kural = "ln(u)' = 1/u"
    elif ad == "sqrt":
        ic = bolme(1, carp(Sabit(2), fonk_kur("sqrt", [u])))
        kural = "√u)' = 1/(2√u)"
    elif ad == "asin":
        ic = bolme(1, fonk_kur("sqrt", [topla(Sabit(1), neg(us_al(u, Sabit(2))))]))
        kural = "asin(u)' = 1/√(1-u²)"
    elif ad == "acos":
        ic = neg(bolme(1, fonk_kur("sqrt", [topla(Sabit(1), neg(us_al(u, Sabit(2))))])))
        kural = "acos(u)' = -1/√(1-u²)"
    elif ad == "atan":
        ic = bolme(1, topla(Sabit(1), us_al(u, Sabit(2))))
        kural = "atan(u)' = 1/(1+u²)"
    else:
        raise ValueError(f"'{ad}' türevlenemiyor")

    if _bir_mi(_sabit_deger(du) if isinstance(du, Sabit) else None) or (isinstance(du, Sabit) and du.deger == 1):
        adim(iz, f"{kural}")
        return ic
    adim(iz, f"{kural} + zincir kuralı (u' = {metin(du)})")
    return carp(ic, du)


def _var_mi(f, x):
    return x in serbest_simgeler(f)


# =========================================================================
# İntegral (belirsiz)
# =========================================================================

def integral(f, x, iz=None):
    """f'nin x'e göre belirsiz integrali (sabit terim eklenmez; + C adım olarak not edilir)."""
    f = cevir(f)
    x = _ad(x)
    sonuc = _integral(f, x, iz)
    adim(iz, "Belirsiz integral: sonuca + C eklenir")
    return sadelestir(sonuc, None)


def _integral(f, x, iz):
    if isinstance(f, Sabit):
        adim(iz, f"sabit kuralı: ∫{metin(f)} dx = {metin(f)}*x")
        return carp(f, Sembol(x))
    if isinstance(f, Sembol):
        if f.ad == x:
            adim(iz, "kuvvet kuralı: ∫x dx = x²/2")
            return bolme(us_al(Sembol(x), Sabit(2)), Sabit(2))
        return carp(f, Sembol(x))
    if isinstance(f, Toplam):
        adim(iz, "toplam kuralı: terim terim integral alınır")
        return _toplam_kur([_integral(u, x, iz) for u in f.uyeler])
    if isinstance(f, Us):
        return _integral_us(f, x, iz)
    if isinstance(f, Carpim):
        return _integral_carpim(f, x, iz)
    if isinstance(f, Fonk):
        return _integral_fonk(f, x, iz)
    raise ValueError(f"'{metin(f)}' integrali desteklenmiyor")


def _integral_us(f, x, iz):
    if not _var_mi(f.taban, x) and not _var_mi(f.kuvvet, x):
        return carp(f, Sembol(x))
    if isinstance(f.taban, Sembol) and f.taban.ad == x and isinstance(f.kuvvet, Sabit):
        n = f.kuvvet.deger
        if n == -1:
            adim(iz, "∫1/x dx = ln|x| kuralı")
            return fonk_kur("ln", [Sembol(x)])
        adim(iz, f"kuvvet kuralı: ∫x^{metin(f.kuvvet)} dx = x^({metin(f.kuvvet)}+1)/({metin(f.kuvvet)}+1)")
        return bolme(us_al(Sembol(x), Sabit(n + 1)), Sabit(n + 1))
    if isinstance(f.kuvvet, Sabit) and f.kuvvet.deger == -1:
        # 1/(ax+b) -> (1/a) ln(a*x+b)
        lin = _dogrusal_mi(f.taban, x)
        if lin is not None:
            a, b = lin
            adim(iz, f"∫1/({metin(f.taban)}) dx = (1/{a})*ln({metin(f.taban)})")
            return bolme(fonk_kur("ln", [f.taban]), Sabit(a))
    raise ValueError("bu üs biçiminin integrali desteklenmiyor")


def _integral_carpim(f, x, iz):
    sabitler = []
    kalan = []
    for u in f.uyeler:
        if not _var_mi(u, x):
            sabitler.append(u)
        else:
            kalan.append(u)
    if sabitler:
        adim(iz, f"sabit çarpanlar dışarı çıkarıldı: {metin(_carp_kur(sabitler))}")
    if not kalan:
        return _carp_kur(sabitler + [Sembol(x)])
    if len(kalan) == 1:
        return _carp_kur(sabitler + [_integral(kalan[0], x, iz)])
    raise ValueError("çarpım integrali desteklenmiyor (faz 3'te genişleyecek)")


def _integral_fonk(f, x, iz):
    if len(f.argumanlar) != 1:
        raise ValueError("şu an yalnızca tek değişkenli fonksiyonların integrali alınabilir")
    u = f.argumanlar[0]
    lin = _dogrusal_mi(u, x)
    if lin is None:
        if _var_mi(u, x):
            raise ValueError("iç fonksiyonu lineer olmayan integral desteklenmiyor")
        return carp(f, Sembol(x))
    a, b = lin
    ad = f.ad
    if ad == "sin":
        ic = neg(fonk_kur("cos", [u]))
    elif ad == "cos":
        ic = fonk_kur("sin", [u])
    elif ad == "exp":
        ic = fonk_kur("exp", [u])
    else:
        raise ValueError(f"'{ad}' integrali desteklenmiyor")
    adim(iz, f"∫{ad}({metin(u)}) dx = {metin(ic)} (iç fonksiyon türevi {a}'ya bölünür)")
    return bolme(ic, Sabit(a))


def _dogrusal_mi(u, x):
    """u = a*x + b ise (a, b) döndürür; değilse None."""
    p = polinom_katsayilari(u, x)
    if p is None:
        return None
    if max(p) > 1:
        return None
    a = p.get(1, Sabit(0))
    b = p.get(0, Sabit(0))
    if not isinstance(a, Sabit) or not isinstance(b, Sabit):
        return None
    return a.deger, b.deger


# =========================================================================
# Denklem çözme (coz)
# =========================================================================

def coz(denklem, x=None, iz=None):
    """Denklemi çözer. Lineer ve ikinci derece polinomlar desteklenir.
    Adımlar Türkçe olarak iz listesine yazılır."""
    if isinstance(denklem, Denklem):
        f = genislet(topla(denklem.sol, neg(denklem.sag)), None)
    else:
        f = genislet(cevir(denklem), None)

    simgeler = serbest_simgeler(f) - {"pi", "e", "tau", "C", "sonsuz"}
    if x is not None:
        x = _ad(x)
    if x is None:
        if len(simgeler) == 1:
            x = next(iter(simgeler))
        elif len(simgeler) == 0:
            if isinstance(f, Sabit) and f.deger == 0:
                adim(iz, "0 = 0 → her gerçek sayı bir çözümdür")
                return CozumListesi("?", [], ["her sayı çözümdür"])
            adim(iz, f"{metin(f)} = 0 → çelişki, çözüm yok")
            return CozumListesi("?", [], ["çözüm yok"])
        else:
            raise ValueError("birden çok değişken var: coz(denklem, x) ile değişkeni belirtin")

    katsayilar = polinom_katsayilari(f, x)
    if katsayilar is None:
        raise ValueError("şu an yalnızca polinom denklemler çözülebilir")
    katsayilar = {d: k for d, k in katsayilar.items()
                  if not (isinstance(k, Sabit) and k.deger == 0)}
    if not katsayilar:
        adim(iz, "0 = 0 → her gerçek sayı bir çözümdür")
        return CozumListesi(x, [], ["her sayı çözümdür"])

    derece = max(katsayilar)
    adim(iz, f"Denklem {x}'e göre düzenlendi: {_poly_yaz(katsayilar, x)} = 0")

    if derece == 1:
        orijinal = denklem if isinstance(denklem, Denklem) else None
        return _coz_lineer(katsayilar, x, iz, orijinal)
    if derece == 2:
        return _coz_ikinci(katsayilar, x, iz)
    raise ValueError(f"{derece}. derece denklemler henüz desteklenmiyor")


def _poly_yaz(p, x):
    terimler = []
    for d in sorted(p.keys(), reverse=True):
        k = p[d]
        if d == 0:
            terimler.append(metin(k))
        elif d == 1:
            terimler.append(f"{metin(k)}*{x}")
        else:
            terimler.append(f"{metin(k)}*{x}^{d}")
    metin_ = " + ".join(terimler)
    return metin_.replace("+ -", "- ")


def _coz_lineer(p, x, iz, denklem=None):
    a = p.get(1, Sabit(0))
    b = p.get(0, Sabit(0))
    sol_gorunum = x if (isinstance(a, Sabit) and a.deger == 1) else f"{metin(a)}*{x}"

    # Doğal anlatım: eşitliğin iki tarafı düzenliyse
    # (x-terimleri solda, sağda yalnız sabit) -> "her iki taraftan 3 çıkar"
    if isinstance(denklem, Denklem):
        sol_p = polinom_katsayilari(denklem.sol, x)
        sag_p = polinom_katsayilari(denklem.sag, x)
        if sol_p is not None and sag_p is not None and \
                max(sag_p.keys(), default=0) == 0 and max(sol_p.keys(), default=0) == 1:
            c1 = sol_p.get(0, Sabit(0))
            sag_sabit = sag_p.get(0, Sabit(0))
            if isinstance(c1, Sabit) and c1.deger != 0:
                yeni_sag = sadelestir(topla(sag_sabit, neg(c1)), None)
                if _rasyonel(c1.deger) and c1.deger < 0:
                    adim(iz, f"Her iki tarafa {metin(neg(c1))} eklendi: "
                             f"{sol_gorunum} = {metin(yeni_sag)}")
                else:
                    adim(iz, f"Her iki taraftan {metin(c1)} çıkarıldı: "
                             f"{sol_gorunum} = {metin(yeni_sag)}")
                if not (isinstance(a, Sabit) and a.deger == 1):
                    cozum = sadelestir(bolme(yeni_sag, a), None)
                    adim(iz, f"Her iki taraf {metin(a)} sayısına bölündü: {x} = {metin(cozum)}")
                else:
                    cozum = yeni_sag
                    adim(iz, f"Çözüm: {x} = {metin(cozum)}")
                return CozumListesi(x, [cozum])

    # Genel yol: a*x + b = 0 biçiminde adım adım izolasyon
    if not (isinstance(b, Sabit) and b.deger == 0):
        if isinstance(b, Sabit) and _rasyonel(b.deger) and b.deger < 0:
            adim(iz, f"Her iki tarafa {metin(neg(b))} eklendi: {sol_gorunum} = {metin(neg(b))}")
        else:
            adim(iz, f"Her iki taraftan {metin(b)} çıkarıldı: {sol_gorunum} = {metin(neg(b))}")
    if not (isinstance(a, Sabit) and a.deger == 1):
        cozum = sadelestir(bolme(neg(b), a), None)
        adim(iz, f"Her iki taraf {metin(a)} sayısına bölündü: {x} = {metin(cozum)}")
    else:
        cozum = sadelestir(neg(b), None)
        adim(iz, f"Çözüm: {x} = {metin(cozum)}")
    return CozumListesi(x, [cozum])


def _coz_ikinci(p, x, iz):
    a = p.get(2, Sabit(0))
    b = p.get(1, Sabit(0))
    c = p.get(0, Sabit(0))
    adim(iz, f"Katsayılar: a = {metin(a)}, b = {metin(b)}, c = {metin(c)}")
    d = sadelestir(topla(us_al(b, Sabit(2)), neg(carp(Sabit(4), carp(a, c)))), None)
    adim(iz, f"Diskriminant: D = b² - 4ac = {metin(d)}")
    if isinstance(d, Sabit) and _rasyonel(d.deger) and d.deger < 0:
        adim(iz, "D < 0 → gerçek sayılarda çözüm yok")
        return CozumListesi(x, [], ["gerçek çözüm yok"])
    kok_d = fonk_kur("sqrt", [d])
    if isinstance(d, Sabit) and d.deger == 0:
        adim(iz, "D = 0 → çakışık (çift) kök")
        cozum = sadelestir(bolme(neg(b), carp(Sabit(2), a)), None)
        adim(iz, f"Kök formülü: {x} = -b/(2a) = {metin(cozum)}")
        return CozumListesi(x, [cozum])
    adim(iz, "D > 0 → iki farklı gerçek kök")
    x1 = sadelestir(bolme(topla(neg(b), kok_d), carp(Sabit(2), a)), None)
    x2 = sadelestir(bolme(topla(neg(b), neg(kok_d)), carp(Sabit(2), a)), None)
    adim(iz, f"Kök formülü: {x} = (-b ± √D) / (2a)")
    adim(iz, f"Çözümler: {x} = {metin(x1)},  {x} = {metin(x2)}")
    return CozumListesi(x, [x1, x2])


# =========================================================================
# Limit ve seriler
# =========================================================================

def limit_al(f, x, a, iz=None):
    """x -> a için limit. Yerine koyma, 0/0'da L'Hôpital, sonsuzda lider katsayı."""
    f = cevir(f)
    x = _ad(x)
    a = cevir(a)
    if isinstance(a, Sembol) and a.ad == "sonsuz":
        return _limit_sonsuz(f, x, iz)

    pay, payda = _pay_payda_ayir(f)
    if payda is not None:
        try:
            p = yerine_koy(pay, x, a, None)
            q = yerine_koy(payda, x, a, None)
        except (ValueError, ZeroDivisionError):
            raise ValueError("bu limit biçimi desteklenmiyor")
        sifir_p = isinstance(p, Sabit) and p.deger == 0
        sifir_q = isinstance(q, Sabit) and q.deger == 0

        if sifir_p and sifir_q:
            adim(iz, "Belirsizlik: 0/0")
            for _ in range(3):
                pay = sadelestir(turev(pay, x, None), None)
                payda = sadelestir(turev(payda, x, None), None)
                adim(iz, "L'Hôpital kuralı: pay ve payda ayrı ayrı türevlendi")
                try:
                    p = yerine_koy(pay, x, a, None)
                    q = yerine_koy(payda, x, a, None)
                except (ValueError, ZeroDivisionError):
                    p, q = None, None
                if isinstance(q, Sabit) and q.deger != 0 and p is not None:
                    sonuc = sadelestir(bolme(p, q), None)
                    adim(iz, f"Sonuç: {metin(sonuc)}")
                    return sonuc
                if not (isinstance(p, Sabit) and p.deger == 0 and
                        isinstance(q, Sabit) and q.deger == 0):
                    break
            raise ValueError("bu limit biçimi desteklenmiyor")

        if sifir_q:
            raise ValueError("limit sonsuz (payda 0'a gidiyor)")
        sonuc = sadelestir(bolme(p, q), None)
        adim(iz, f"x = {metin(a)} için fonksiyon süreklidir; yerine koymak yeterli")
        return sonuc

    alt = yerine_koy(f, x, a, None)
    adim(iz, f"x = {metin(a)} için fonksiyon süreklidir; yerine koymak yeterli")
    return alt


def _belirsiz_mi(v):
    if isinstance(v, Fonk) and v.ad in ("sqrt", "ln") and len(v.argumanlar) == 1:
        return True
    return False


def _limit_sonsuz(f, x, iz):
    pay, payda = _pay_payda_ayir(f)
    if payda is None:
        p = polinom_katsayilari(f, x)
        if p is None:
            raise ValueError("bu sonsuz limiti desteklenmiyor")
        if max(p) == 0:
            adim(iz, "x → ∞: sabit ifade, limit kendisidir")
            return p.get(0, Sabit(0))
        raise ValueError("x → ∞'da limit sonsuz (yakınsamıyor)")
    a = polinom_katsayilari(pay, x)
    b = polinom_katsayilari(payda, x)
    if a is None or b is None:
        raise ValueError("bu sonsuz limiti desteklenmiyor")
    da, db = max(a), max(b)
    if da < db:
        adim(iz, f"derece(pay) = {da} < derece(payda) = {db} → limit 0'dır")
        return Sabit(0)
    if da == db:
        adim(iz, f"dereceler eşit → limit, lider katsayıların oranıdır")
        return sadelestir(bolme(a[da], b[db]), None)
    adim(iz, "derefce(pay) > derece(payda) → limit sonsuz")
    raise ValueError("limit sonsuz")


def seri_ac(f, x, a, n, iz=None):
    """f'nin x = a çevresindeki n. dereceye kadar Taylor açılımı."""
    f = cevir(f)
    x = _ad(x)
    a = cevir(a)
    if not isinstance(n, Sabit) or not tam_mi(n.deger) or n.deger < 0:
        raise ValueError("seri derecesi negatif olmayan tam sayı olmalı")
    n = int(n.deger)
    terimler = []
    carpan = Sabit(1)
    t = f
    for k in range(n + 1):
        if k > 0:
            t = sadelestir(turev(t, x, None), None)
            carpan = carp(carpan, Sabit(k))
        deger = yerine_koy(t, x, a, None)
        if not _sifir_mi(_sabit_deger(deger) if isinstance(deger, Sabit) else 1) or not (isinstance(deger, Sabit) and deger.deger == 0):
            if isinstance(deger, Sabit) and deger.deger == 0:
                continue
            terim = bolme(carp(deger, us_al(topla(Sembol(x), neg(a)), Sabit(k))), carpan)
            terimler.append(sadelestir(terim, None))
            adim(iz, f"{k}. terim: f^{(k)}({metin(a)}) = {metin(deger)} → {metin(terimler[-1])}")
    if not terimler:
        return Sabit(0)
    return sadelestir(_toplam_kur(terimler), None)


# =========================================================================
# Metin biçimleri: düz metin, LaTeX, 2D güzel çıktı
# =========================================================================

def metin(f):
    """Tek satır düz metin gösterimi: 3*x^2 - 2*x + 1"""
    return _metin(cevir(f), False)


def _metin(f, parantezli):
    if isinstance(f, Sabit):
        v = f.deger
        if isinstance(v, Fraction):
            s = f"{v.numerator}/{v.denominator}" if v.denominator != 1 else str(v.numerator)
        else:
            s = str(v)
        return f"({s})" if parantezli and "/" in s else s
    if isinstance(f, Sembol):
        return f.ad
    if isinstance(f, Denklem):
        return f"{_metin(f.sol, False)} = {_metin(f.sag, False)}"
    if isinstance(f, Toplam):
        parcalar = []
        for i, u in enumerate(f.uyeler):
            isaret, govde = _isaret_govde(u)
            if i == 0:
                parcalar.append(("" if isaret > 0 else "-") + _metin(govde, False))
            else:
                parcalar.append((" + " if isaret > 0 else " - ") + _metin(govde, False))
        s = "".join(parcalar)
        return f"({s})" if parantezli else s
    if isinstance(f, Carpim) or (isinstance(f, Us) and isinstance(f.kuvvet, Sabit)
                                 and _rasyonel(f.kuvvet.deger) and f.kuvvet.deger < 0):
        pay, payda = _pay_payda_ayir(f)
        if payda is not None:
            ps = _metin(pay, _parantez_mi(pay))
            pds = _metin(payda, _parantez_mi(payda) or isinstance(payda, Carpim))
            return f"({ps}/{pds})" if parantezli else f"{ps}/{pds}"
        uyeler = f.uyeler
        on_ek = ""
        if len(uyeler) > 1 and isinstance(uyeler[0], Sabit) and uyeler[0].deger == -1:
            on_ek = "-"
            uyeler = uyeler[1:]
        parcalar = []
        for u in uyeler:
            parcalar.append(_metin(u, _parantez_mi(u)))
        s = on_ek + "*".join(parcalar)
        return f"({s})" if parantezli else s
    if isinstance(f, Us):
        atom_taban = (isinstance(f.taban, Sembol) or isinstance(f.taban, Fonk) or
                      (isinstance(f.taban, Sabit) and _rasyonel(f.taban.deger)
                       and Fraction(f.taban.deger).denominator == 1))
        taban = _metin(f.taban, not atom_taban)
        katom = (isinstance(f.kuvvet, Sembol) or
                 (isinstance(f.kuvvet, Sabit) and _rasyonel(f.kuvvet.deger)
                  and Fraction(f.kuvvet.deger).denominator == 1
                  and f.kuvvet.deger >= 0))
        kuvvet = _metin(f.kuvvet, not katom)
        return f"{taban}^{kuvvet}"
    if isinstance(f, Fonk):
        args = ", ".join(_metin(a, False) for a in f.argumanlar)
        return f"{f.ad}({args})"
    return str(f)


def _isaret_govde(u):
    """Terimin işaretini ve gövdesini ayırır: -2*x -> (-1, 2*x)."""
    if isinstance(u, Carpim) and u.uyeler and isinstance(u.uyeler[0], Sabit):
        v = u.uyeler[0].deger
        if _rasyonel(v) and v < 0:
            govde_carpanlar = [Sabit(-v)] + u.uyeler[1:]
            return -1, _carp_kur(govde_carpanlar) if len(govde_carpanlar) > 1 else govde_carpanlar[0]
    if isinstance(u, Sabit) and _rasyonel(u.deger) and u.deger < 0:
        return -1, Sabit(-u.deger)
    return 1, u


def _parantez_mi(u):
    return isinstance(u, Toplam)


def latex_metni(f):
    """LaTeX gösterimi — ödev/rapora yapıştırılabilir."""
    f = cevir(f)
    return _latex(f)


def _latex(f):
    if isinstance(f, Sabit):
        v = f.deger
        if isinstance(v, Fraction):
            if v.denominator == 1:
                return str(v.numerator)
            return rf"\frac{{{v.numerator}}}{{{v.denominator}}}"
        return str(v)
    if isinstance(f, Sembol):
        return _LATEX_AD.get(f.ad, f.ad)
    if isinstance(f, Denklem):
        return f"{_latex(f.sol)} = {_latex(f.sag)}"
    if isinstance(f, Toplam):
        parcalar = []
        for i, u in enumerate(f.uyeler):
            isaret, govde = _isaret_govde(u)
            if i == 0:
                parcalar.append(("" if isaret > 0 else "-") + _latex(govde))
            else:
                parcalar.append((" + " if isaret > 0 else " - ") + _latex(govde))
        return "".join(parcalar)
    if isinstance(f, Carpim):
        pay, payda = _pay_payda_ayir(f)
        if payda is not None:
            return rf"\frac{{{_latex(pay)}}}{{{_latex(payda)}}}"
        return " ".join(_latex(u) for u in f.uyeler)
    if isinstance(f, Us):
        taban = _latex(f.taban)
        if not isinstance(f.taban, (Sabit, Sembol)):
            taban = rf"\left({taban}\right)"
        return f"{taban}^{{{_latex(f.kuvvet)}}}"
    if isinstance(f, Fonk):
        args = ", ".join(_latex(a) for a in f.argumanlar)
        ad = _LATEX_FONK.get(f.ad, rf"\operatorname{{{f.ad}}}")
        return rf"{ad}{{\left({args}\right)}}"
    return str(f)


_LATEX_AD = {"pi": r"\pi", "e": "e", "tau": r"\tau", "sonsuz": r"\infty"}
_LATEX_FONK = {
    "sin": r"\sin", "cos": r"\cos", "tan": r"\tan",
    "asin": r"\arcsin", "acos": r"\arccos", "atan": r"\arctan",
    "exp": r"\exp", "ln": r"\ln", "sqrt": r"\sqrt",
}


def guzel_metin(f):
    """2D unicode gösterim — kesirler dikey, üsler yukarıda."""
    f = cevir(f)
    satirlar = _kutu(f)
    return "\n".join(satirlar)


def _kutu(f):
    """İfadeyi 2D kutu satırlarına çevirir (basit tepegöz çizim)."""
    if isinstance(f, Sabit):
        v = f.deger
        if isinstance(v, Fraction):
            return _kesir_kutu([str(v.numerator)], [str(v.denominator)]) if v.denominator != 1 \
                else [str(v.numerator)]
        return [str(v)]
    if isinstance(f, Sembol):
        return [f.ad]
    if isinstance(f, Denklem):
        sol = _kutu(f.sol)
        sag = _kutu(f.sag)
        return _yatay_birlestir([sol, [" = "], sag])
    if isinstance(f, Fonk):
        if f.ad == "sqrt" and len(f.argumanlar) == 1:
            ic = _kutu(f.argumanlar[0])
            yukseklik = len(ic)
            satirlar = []
            for i, s in enumerate(ic):
                on = " " if i < yukseklik - 1 else "√"
                satirlar.append(on + s)
            # sol tarafta üst köşeler
            sonuc = [" " + s for s in satirlar]
            sonuc[0] = " " + sonuc[0][1:]
            return sonuc
        args = _kutu(f.argumanlar[0]) if len(f.argumanlar) == 1 else \
            _yatay_birlestir([_kutu(a) for a in f.argumanlar], ", ")
        return _yatay_birlestir([[f.ad + "("], args, [")"]])
    if isinstance(f, Toplam):
        parcalar = []
        for i, u in enumerate(f.uyeler):
            isaret, govde = _isaret_govde(u)
            on = "" if i == 0 else (" + " if isaret > 0 else " - ")
            if isaret < 0 and i == 0:
                on = "-"
            parcalar.append([on] if on else [])
            parcalar.append(_kutu(govde))
        return _yatay_birlestir(parcalar)
    if isinstance(f, Carpim) or (isinstance(f, Us) and isinstance(f.kuvvet, Sabit)
                                 and _rasyonel(f.kuvvet.deger) and f.kuvvet.deger < 0):
        pay, payda = _pay_payda_ayir(f)
        if payda is not None:
            return _kesir_kutu(_kutu(pay), _kutu(payda))
        uyeler = f.uyeler
        on_ek = []
        if len(uyeler) > 1 and isinstance(uyeler[0], Sabit) and uyeler[0].deger == -1:
            on_ek = [["-"]]
            uyeler = uyeler[1:]
        parcalar = list(on_ek)
        for i, u in enumerate(uyeler):
            k = _kutu(u)
            if isinstance(u, Toplam):
                k = _yatay_birlestir([["("], k, [")"]])
            parcalar.append(k)
            if i < len(uyeler) - 1:
                parcalar.append(["·"])
        return _yatay_birlestir(parcalar)
    if isinstance(f, Us):
        taban = _kutu(f.taban)
        if isinstance(f.taban, Toplam) or isinstance(f.taban, Carpim):
            taban = _yatay_birlestir([["("], taban, [")"]])
        kuvvet = _kutu(f.kuvvet)
        w_taban = max(len(s) for s in taban)
        ust = [" " * w_taban + s for s in kuvvet]
        return ust + taban
    return [metin(f)]


def _kesir_kutu(pay, payda):
    w = max(max(len(s) for s in pay), max(len(s) for s in payda), 3)
    ust = [s.center(w) for s in pay]
    bar = "─" * w
    alt = [s.center(w) for s in payda]
    return ust + [bar] + alt


def _yatay_birlestir(parcalar, ayir=""):
    """Kutu satırlarını taban çizgisinde hizalayarak yan yana birleştirir."""
    parcalar = [p for p in parcalar if p]
    if not parcalar:
        return [""]
    yukseklik = max(len(p) for p in parcalar)
    # Alt hizalama: her kutu, son satırı ortak tabana gelecek şekilde üstten boşluklanır
    satirlar = [""] * yukseklik
    for p in parcalar:
        bosluk = yukseklik - len(p)
        genislik = max(len(s) for s in p)
        for i in range(yukseklik):
            icerik = p[i - bosluk] if i >= bosluk else ""
            satirlar[i] += icerik.ljust(genislik)
        if ayir and p is not parcalar[-1]:
            for i in range(yukseklik):
                satirlar[i] += ayir
    return [s.rstrip() for s in satirlar]
