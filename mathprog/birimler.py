"""
Birim cebri (v0.5) — boyut analizi ve birim dönüşümü.

Kullanım (dil düzeyinde, MATLAB/Wolfram tarzı bitişik yazım):

    yol = 120 km
    zaman = 1.5 sa
    yaz yol / zaman            # 80 km/sa
    yaz donustur(yol / zaman, "m/s")     # 22.2222222222
    yaz 5 kg + 500 g           # 5.5 kg

Tasarım: birimler yerleşik sabittir (`km`, `sa`, `kg` ...). Dolayısıyla
`120 km` ifadesi, mevcut örtük çarpım kuralıyla 120 × km olur ve Miktar
üretilir. Aritmetik `Miktar` sınıfında tanımlıdır; uyumsuz boyutlar
(toplam: km + kg) açıklayıcı hata verir.

Boyut sistemi SI taban birimlerine çarpanlarla bağlıdır:
    uzunluk → m, zaman → s, kütle → kg, alan → m^2, hacim → m^3
Bileşik birimler (km/sa, kg*m/s^2) birim üs sözlükleriyle temsil edilir.
"""

from fractions import Fraction


class BirimHatasi(ValueError):
    """Birim/boyut hataları (dostça mesajlarla)."""
    pass


class Birim:
    """Tek bir birim: ad, boyut, taban birime çarpan.

    Örnek: Birim("km", "uzunluk", 1000)  →  1 km = 1000 m
    """

    __slots__ = ("ad", "boyut", "katsayi")

    def __init__(self, ad, boyut, katsayi):
        self.ad = ad
        self.boyut = boyut
        self.katsayi = katsayi

    def __repr__(self):
        return f"Birim({self.ad!r})"

    def __str__(self):
        return self.ad

    # `120 km` → parser bunu 120 * km olarak kurar; sağdan çarpmayı karşıla
    def __mul__(self, other):
        if isinstance(other, (int, float, Fraction)):
            return Miktar(other, ((self, 1),))
        if isinstance(other, Miktar):
            return other.__rmul__(self)
        if isinstance(other, Birim):
            return Miktar(1, ((self, 1), (other, 1)))
        return NotImplemented

    def __rmul__(self, other):
        if isinstance(other, (int, float, Fraction)):
            return Miktar(other, ((self, 1),))
        return NotImplemented

    def __truediv__(self, other):
        if isinstance(other, (int, float, Fraction)):
            return Miktar(Fraction(1, 1) / other, ((self, 1),))
        if isinstance(other, Birim):
            return Miktar(1, ((self, 1), (other, -1)))
        return NotImplemented

    def __pow__(self, n):
        if isinstance(n, (int, float, Fraction)) and int(n) == n:
            return Miktar(1, ((self, int(n)),))
        return NotImplemented


class Miktar:
    """Sayı + birim bileşeni: 80 km/sa, 5.5 kg, 2 m^2 ...

    `bilesen`: ((Birim, üs), ...) — üsler tam sayı; birim adları tektir.
    """

    __slots__ = ("deger", "bilesen")

    def __init__(self, deger, bilesen=()):
        self.deger = deger
        birlesik = {}
        for birim, us in bilesen:
            if us == 0:
                continue
            birlesik[birim] = birlesik.get(birim, 0) + us
        self.bilesen = tuple(sorted(((b, u) for b, u in birlesik.items() if u),
                                    key=lambda t: t[0].ad))

    # ---- yardımcılar -------------------------------------------------

    def _boyut_imzasi(self):
        """Boyut → toplam üs eşlemesi (uyum denetimi için)."""
        imza = {}
        for b, u in self.bilesen:
            imza[b.boyut] = imza.get(b.boyut, 0) + u
        return {k: v for k, v in imza.items() if v}

    def _boyutlu_mu(self):
        return bool(self.bilesen)

    def _cevir_carpan(self, hedef):
        """Bu miktarı hedef bileşene çevirmek için gereken çarpan."""
        if self._boyut_imzasi() != hedef._boyut_imzasi():
            raise BirimHatasi(
                f"'{self.metin()}' ile '{hedef.metin()}' farklı boyutlarda; "
                f"dönüştürülemez")
        kaynak = 1.0
        for b, u in self.bilesen:
            kaynak *= b.katsayi ** u
        hedef_k = 1.0
        for b, u in hedef.bilesen:
            hedef_k *= b.katsayi ** u
        return kaynak / hedef_k

    def _hazirla(self, other):
        """İki miktarı ortak (soldaki) birimlerde toplam için hazırlar."""
        if isinstance(other, (int, float, Fraction)):
            if self._boyutlu_mu():
                raise BirimHatasi(
                    f"'{self.metin()}' ile sayı toplanamaz — boyutlar uyuşmuyor")
            return other
        if not isinstance(other, Miktar):
            return None
        if self._boyut_imzasi() != other._boyut_imzasi():
            raise BirimHatasi(
                f"'{self.metin()}' ile '{other.metin()}' toplanamaz — "
                f"boyutlar farklı")
        if self.bilesen == other.bilesen:
            return other.deger
        carpan = other._cevir_carpan(self)
        return other.deger * carpan

    def metin(self):
        """İnsan dostu gösterim: '80 km/sa', '5.5 kg', '2 m^2'."""
        ust, alt = [], []
        for b, u in self.bilesen:
            ad = b.ad if abs(u) == 1 else f"{b.ad}^{abs(u)}"
            (ust if u > 0 else alt).append(ad)
        s = "*".join(ust) if ust else "1"
        if alt:
            s += "/" + "*".join(alt)
        return f"{_sayi_yaz(self.deger)} {s}"

    def __str__(self):
        return self.metin()

    def __repr__(self):
        return f"Miktar({self.metin()!r})"

    # ---- aritmetik ---------------------------------------------------

    def __add__(self, other):
        v = self._hazirla(other)
        if v is None:
            return NotImplemented
        return Miktar(self.deger + v, self.bilesen)

    __radd__ = __add__

    def __sub__(self, other):
        v = self._hazirla(other)
        if v is None:
            return NotImplemented
        return Miktar(self.deger - v, self.bilesen)

    def __rsub__(self, other):
        v = self._hazirla(other)
        if v is None:
            return NotImplemented
        return Miktar(v - self.deger, self.bilesen)

    def __mul__(self, other):
        if isinstance(other, (int, float, Fraction)):
            return Miktar(self.deger * other, self.bilesen)
        if isinstance(other, Birim):
            return Miktar(self.deger, self.bilesen + ((other, 1),))
        if isinstance(other, Miktar):
            return Miktar(self.deger * other.deger,
                          self.bilesen + other.bilesen)
        return NotImplemented

    def __rmul__(self, other):
        if isinstance(other, (int, float, Fraction)):
            return Miktar(other * self.deger, self.bilesen)
        if isinstance(other, Birim):
            return Miktar(self.deger, self.bilesen + ((other, 1),))
        return NotImplemented

    def __truediv__(self, other):
        if isinstance(other, (int, float, Fraction)):
            return Miktar(self.deger / other, self.bilesen)
        if isinstance(other, Birim):
            return Miktar(self.deger, self.bilesen + ((other, -1),))
        if isinstance(other, Miktar):
            birlesik = self.bilesen + tuple((b, -u) for b, u in other.bilesen)
            sonuc = Miktar(self.deger / other.deger, birlesik)
            if not sonuc.bilesen:
                return sonuc.deger      # boyutsuz sonuç: düz sayı
            return sonuc
        return NotImplemented

    def __rtruediv__(self, other):
        if isinstance(other, (int, float, Fraction)):
            birlesik = tuple((b, -u) for b, u in self.bilesen)
            sonuc = Miktar(other / self.deger, birlesik)
            return sonuc.deger if not sonuc.bilesen else sonuc
        return NotImplemented

    def __pow__(self, n):
        if isinstance(n, (int, float, Fraction)) and int(n) == n:
            n = int(n)
            return Miktar(self.deger ** n, tuple((b, u * n) for b, u in self.bilesen))
        raise BirimHatasi("birimli sayının üssü tam sayı olmalı")

    def __neg__(self):
        return Miktar(-self.deger, self.bilesen)

    def __abs__(self):
        return Miktar(abs(self.deger), self.bilesen)

    # ---- karşılaştırmalar -------------------------------------------

    def _karsilastir(self, other):
        v = self._hazirla(other)
        if v is None:
            return NotImplemented
        return (self.deger > v) - (self.deger < v)

    def __eq__(self, other):
        s = self._karsilastir(other)
        return s == 0 if s is not NotImplemented else NotImplemented

    def __lt__(self, other):
        s = self._karsilastir(other)
        return s < 0 if s is not NotImplemented else NotImplemented

    def __le__(self, other):
        s = self._karsilastir(other)
        return s <= 0 if s is not NotImplemented else NotImplemented

    def __gt__(self, other):
        s = self._karsilastir(other)
        return s > 0 if s is not NotImplemented else NotImplemented

    def __ge__(self, other):
        s = self._karsilastir(other)
        return s >= 0 if s is not NotImplemented else NotImplemented

    def __hash__(self):
        return hash((self.deger, self.bilesen))


def _sayi_yaz(v):
    """Miktar gösterimi için sayı yazımı (kesir → ondalık kısa)."""
    if isinstance(v, Fraction):
        if v.denominator == 1:
            return str(v.numerator)
        return str(round(float(v), 10)).rstrip("0").rstrip(".") \
            if v.denominator != 0 else str(v)
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


# ---------------------------------------------------------------------------
# Birim tablosu — (ad, boyut, tabana çarpan)
# ---------------------------------------------------------------------------

def _birim(ad, boyut, katsayi):
    return Birim(ad, boyut, katsayi)


_TABLO = [
    # uzunluk (m)
    ("mm", "uzunluk", 0.001), ("cm", "uzunluk", 0.01),
    ("m", "uzunluk", 1), ("metre", "uzunluk", 1),
    ("km", "uzunluk", 1000), ("kilometre", "uzunluk", 1000),
    ("inç", "uzunluk", 0.0254), ("inch", "uzunluk", 0.0254),
    ("fit", "uzunluk", 0.3048), ("ft", "uzunluk", 0.3048),
    ("mil", "uzunluk", 1609.344), ("mile", "uzunluk", 1609.344),
    ("denizMili", "uzunluk", 1852),
    # zaman (s)
    ("ms", "zaman", 0.001), ("saniye", "zaman", 1), ("sn", "zaman", 1),
    ("s", "zaman", 1),
    ("dakika", "zaman", 60), ("dk", "zaman", 60), ("min", "zaman", 60),
    ("saat", "zaman", 3600), ("sa", "zaman", 3600),
    ("gun", "zaman", 86400), ("gün", "zaman", 86400),
    ("hafta", "zaman", 604800),
    ("yil", "zaman", 31557600), ("yıl", "zaman", 31557600),
    # kütle (kg)
    ("mg", "kutle", 1e-6), ("g", "kutle", 0.001), ("gram", "kutle", 0.001),
    ("kg", "kutle", 1),
    ("ton", "kutle", 1000),
    ("ons", "kutle", 0.028349523125), ("libre", "kutle", 0.45359237),
    ("lb", "kutle", 0.45359237),
    # alan (m^2)
    ("are", "alan", 100), ("hektar", "alan", 10000),
    # hacim (m^3)
    ("mL", "hacim", 1e-6), ("litre", "hacim", 0.001), ("L", "hacim", 0.001),
    ("galon", "hacim", 0.003785411784),
]

BIRIMLER = {ad: _birim(ad, boyut, k) for ad, boyut, k in _TABLO}


# ---------------------------------------------------------------------------
# Birim dizgisi ayrıştırma: "m/s", "km^2", "kg*m/s^2"
# ---------------------------------------------------------------------------

def birim_ayir(dizi):
    """"kg*m/s^2" gibi birim dizgisini Miktar'ın bileşenine çevirir (değer 1)."""
    if not isinstance(dizi, str) or not dizi.strip():
        raise BirimHatasi("birim dizgisi boş olamaz")
    dizi = dizi.strip()
    bilesen = []
    # Soldan sağa tara: a/b*c = (a/b)*c (geleneksel okuma)
    bolgeler = []
    cur = ""
    isaret = 1
    for ch in dizi:
        if ch in "*/":
            if cur:
                bolgeler.append((cur, isaret))
                cur = ""
            isaret = 1 if ch == "*" else -1
        else:
            cur += ch
    if cur:
        bolgeler.append((cur, isaret))
    for parca, sgn in bolgeler:
        parca = parca.strip()
        if not parca:
            continue
        if "^" in parca:
            ad, us = parca.split("^", 1)
            try:
                us = int(us)
            except ValueError:
                raise BirimHatasi(f"'{parca}' içindeki üs tam sayı olmalı")
        else:
            ad, us = parca, 1
        ad = ad.strip()
        if ad not in BIRIMLER:
            raise BirimHatasi(f"bilinmeyen birim: '{ad}'  (bkz. birimListesi())")
        bilesen.append((BIRIMLER[ad], sgn * us))
    if not bilesen:
        raise BirimHatasi("birim dizgisinde birim yok")
    return tuple(bilesen)


def donustur(miktar, hedef_dizi):
    """Miktarı istenen birim dizgisine çevirir.

    donustur(80 km/sa, "m/s")  →  22.2222222222 m/s
    """
    if isinstance(miktar, Birim):
        miktar = Miktar(1, ((miktar, 1),))
    if not isinstance(miktar, Miktar):
        raise BirimHatasi("donustur birimli bir değer ister")
    hedef = Miktar(1, birim_ayir(hedef_dizi))
    carpan = miktar._cevir_carpan(hedef)
    return Miktar(miktar.deger * carpan, hedef.bilesen)


def birim_listesi():
    """Kullanılabilir birimlerin listesi (gruplu metin)."""
    gruplar = {}
    for ad, b in sorted(BIRIMLER.items()):
        gruplar.setdefault(b.boyut, []).append(ad)
    satirlar = []
    for boyut in sorted(gruplar):
        satirlar.append(f"{boyut}: " + ", ".join(gruplar[boyut]))
    return "\n".join(satirlar)
