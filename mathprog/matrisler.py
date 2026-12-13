"""
Matrisler (v0.3) — SymPy Matrix ve MATLAB esintili doğrusal cebir.

Özellikler:
    * 1 tabanlı indeksleme (matematiğe alışkanlık: A(1,1) ilk eleman)
    * Kesin aritmetik: girdiler tamsayı/kesir ise determinant ve ters
      DA kesir kalır (Fraction) — 1/3 + 1/6 = 1/2 gibi
    * Temel işlemler: + - * / ^, transpoze, determinant, ters, iz,
      mertebe, Ax = b sistemi çözümü (Gauss eleme)

Tüm hatalar MatrisHatasi ile Türkçedir; yorumlayıcı bunları satır
numarasıyla birlikte kullanıcıya gösterir.
"""

from fractions import Fraction


class MatrisHatasi(Exception):
    """Matris işlemleri için açıklayıcı Türkçe hata."""


def _sayi_mi(v):
    """int / float / Fraction — ama bool DEĞİL."""
    return isinstance(v, (int, float, Fraction)) and not isinstance(v, bool)


def _tam_mi(v):
    """Kesin (tam sayı ya da kesir) mi?"""
    return isinstance(v, (int, Fraction)) and not isinstance(v, bool)


def sayi_metni(v):
    """Bir sayıyı matris gösteriminde kullanılacak metne çevirir."""
    if isinstance(v, Fraction):
        return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    if isinstance(v, float):
        return f"{v:.10g}"
    return str(v)


class Matris:
    """Sayılardan oluşan 2B matris. Değerler satırlar listesiyle saklanır."""

    def __init__(self, satirlar):
        if not satirlar or not isinstance(satirlar, (list, tuple)):
            raise MatrisHatasi("matris için en az bir satır gerekli")
        genislik = None
        temiz = []
        for satir in satirlar:
            if not isinstance(satir, (list, tuple)) or len(satir) == 0:
                raise MatrisHatasi("her satır en az bir eleman almalı")
            if genislik is None:
                genislik = len(satir)
            elif len(satir) != genislik:
                raise MatrisHatasi("matris dikdörtgen olmalı — bütün satırlar eşit uzunlukta")
            for v in satir:
                if not _sayi_mi(v):
                    raise MatrisHatasi("matris elemanları sayı olmalı")
            temiz.append(list(satir))
        self._s = temiz
        self.satir = len(temiz)
        self.sutun = genislik

    # ---- temel erişim (1 tabanlı!) -----------------------------------

    def al(self, i, j):
        """A(i, j) — 1 tabanlı eleman okuma."""
        self._indeks_kontrol(i, j)
        return self._s[i - 1][j - 1]

    def koy(self, i, j, v):
        """A(i, j) = v — 1 tabanlı eleman yazma."""
        self._indeks_kontrol(i, j)
        if not _sayi_mi(v):
            raise MatrisHatasi("matris elemanı sayı olmalı")
        self._s[i - 1][j - 1] = v

    def tek_al(self, k):
        """A(k) — tek indeks: satır veya sütun vektörlerinde gezinme."""
        if self.satir == 1:
            return self.al(1, k)
        if self.sutun == 1:
            return self.al(k, 1)
        raise MatrisHatasi("tek indeks yalnızca satır/sütun vektörlerinde kullanılır")

    def tek_koy(self, k, v):
        if self.satir == 1:
            self.koy(1, k, v)
        elif self.sutun == 1:
            self.koy(k, 1, v)
        else:
            raise MatrisHatasi("tek indeks yalnızca satır/sütun vektörlerinde kullanılır")

    def _indeks_kontrol(self, i, j):
        for ad, v in (("satır", i), ("sütun", j)):
            if isinstance(v, bool) or not isinstance(v, (int, float, Fraction)):
                raise MatrisHatasi(f"{ad} indeksi tam sayı olmalı")
            if isinstance(v, float) and not v.is_integer():
                raise MatrisHatasi(f"{ad} indeksi tam sayı olmalı")
            if int(v) < 1:
                raise MatrisHatasi("indeksler 1'den başlar (matematiğe alışkanlık)")
        if int(i) > self.satir:
            raise MatrisHatasi(f"satır indeksi sınır dışında (1..{self.satir})")
        if int(j) > self.sutun:
            raise MatrisHatasi(f"sütun indeksi sınır dışında (1..{self.sutun})")

    def veriler(self):
        """Satır/sütun vektörünü düz liste yapar (grafikler için)."""
        if self.satir == 1:
            return list(self._s[0])
        if self.sutun == 1:
            return [satir[0] for satir in self._s]
        raise MatrisHatasi("grafik için satır veya sütun vektörü gerekli")

    def kopya(self):
        return Matris([list(s) for s in self._s])

    # ---- aritmetik ----------------------------------------------------

    def __add__(self, other):
        if not isinstance(other, Matris):
            raise MatrisHatasi("matrise yalnızca matris eklenebilir")
        if (self.satir, self.sutun) != (other.satir, other.sutun):
            raise MatrisHatasi("toplama için matrisler aynı boyutta olmalı")
        return Matris([[a + b for a, b in zip(s1, s2)]
                       for s1, s2 in zip(self._s, other._s)])

    def __sub__(self, other):
        if not isinstance(other, Matris):
            raise MatrisHatasi("matristen yalnızca matris çıkarılabilir")
        if (self.satir, self.sutun) != (other.satir, other.sutun):
            raise MatrisHatasi("çıkarma için matrisler aynı boyutta olmalı")
        return Matris([[a - b for a, b in zip(s1, s2)]
                       for s1, s2 in zip(self._s, other._s)])

    def __neg__(self):
        return Matris([[-v for v in satir] for satir in self._s])

    def __mul__(self, other):
        if isinstance(other, Matris):
            # Matris çarpımı: (m×n)·(n×p)
            if self.sutun != other.satir:
                raise MatrisHatasi(
                    f"çarpım için sol matrisin sütunu ({self.sutun}) "
                    f"sağ matrisin satırına ({other.satir}) eşit olmalı")
            sonuc = []
            for i in range(self.satir):
                satir = []
                for j in range(other.sutun):
                    satir.append(sum(self._s[i][k] * other._s[k][j]
                                     for k in range(self.sutun)))
                sonuc.append(satir)
            return Matris(sonuc)
        if _sayi_mi(other):
            return Matris([[v * other for v in satir] for satir in self._s])
        raise MatrisHatasi("matris yalnızca matrisle veya sayıyla çarpılabilir")

    def __rmul__(self, other):
        return self.__mul__(other)

    def __truediv__(self, other):
        if not _sayi_mi(other):
            raise MatrisHatasi("matris yalnızca bir sayıya bölünebilir")
        if other == 0:
            raise MatrisHatasi("sıfıra bölme!")
        return Matris([[v / other for v in satir] for satir in self._s])

    def kuvvet(self, n):
        """A ^ n — kare matris, tam sayı üs. A^0 birim matristir."""
        if self.satir != self.sutun:
            raise MatrisHatasi("üs için matris kare olmalı")
        if isinstance(n, bool) or not isinstance(n, (int, float, Fraction)):
            raise MatrisHatasi("üs tam sayı olmalı")
        if isinstance(n, float) and not n.is_integer():
            raise MatrisHatasi("üs tam sayı olmalı")
        n = int(n)
        if n < 0:
            return self.ters().kuvvet(-n)
        sonuc = Matris.birim(self.satir)
        taban = self.kopya()
        while n:
            if n % 2:
                sonuc = sonuc * taban
            taban = taban * taban
            n //= 2
        return sonuc

    def __xor__(self, other):
        """A ^ n — dildeki ^ operatörü kuvvettir (A ^ 3 = A³)."""
        return self.kuvvet(other)

    def eleman_islem(self, isaret, other, ters=False):
        """Eleman bazlı işlem (MATLAB .operatör ailesi): A .* B, A .^ 2.

        Skaler other ise her elemanla; matris ise boyutlar eşleşerek işlenir.
        ters=True: other isaret self (ör. 2 ./ A = 2 bölü her eleman).
        """
        if _sayi_mi(other):
            diger = [[other] * self.sutun for _ in range(self.satir)]
        elif isinstance(other, Matris):
            if (self.satir, self.sutun) != (other.satir, other.sutun):
                raise MatrisHatasi("eleman bazlı işlem için matrisler "
                                   "aynı boyutta olmalı")
            diger = other._s
        else:
            raise MatrisHatasi("eleman bazlı işlem sayı veya matris ister")
        sonuc = []
        for i in range(self.satir):
            satir = []
            for j in range(self.sutun):
                a, b = self._s[i][j], diger[i][j]
                if ters:
                    a, b = b, a
                if isaret == "*":
                    satir.append(a * b)
                elif isaret == "/":
                    if b == 0:
                        raise MatrisHatasi("eleman bazlı bölmede sıfıra bölme!")
                    satir.append(a / b)
                else:   # ^
                    satir.append(a ** b)
            sonuc.append(satir)
        return Matris(sonuc)

    @classmethod
    def kolon(cls, bas, adim=None, bit=None):
        """MATLAB kolonu: kolon(1, 5) = 1:5, kolon(1, 2, 9) = 1:2:9."""
        if bit is None:
            bas, adim, bit = bas, 1, adim
        for ad, v in (("başlangıç", bas), ("artış", adim), ("bitiş", bit)):
            if not _sayi_mi(v):
                raise MatrisHatasi(f"kolon {ad} değeri sayı olmalı")
        if adim == 0:
            raise MatrisHatasi("kolon artışı sıfır olamaz")
        if (adim > 0 and bas > bit) or (adim < 0 and bas < bit):
            raise MatrisHatasi("kolon boş aralık üretiyor — "
                               "başlangıç/bitış yönü artımla çelişiyor")
        n = int((bit - bas) / adim) + 1
        if n > 10000:
            raise MatrisHatasi(f"kolon {n} eleman üretiyor; sınır 10000")
        degerler = [bas + i * adim for i in range(n)]
        return cls([degerler])

    def __eq__(self, other):
        return isinstance(other, Matris) and self._s == other._s

    # ---- doğrusal cebir -----------------------------------------------

    def transpoze(self):
        return Matris([[self._s[i][j] for i in range(self.satir)]
                       for j in range(self.sutun)])

    def _esit_mod(self):
        """Tüm elemanlar kesin ise Fraction, değilse float çalışma kopyası."""
        kesin = all(_tam_mi(v) for satir in self._s for v in satir)
        if kesin:
            return [[Fraction(v) for v in satir] for satir in self._s], True
        return [[float(v) for v in satir] for satir in self._s], False

    @staticmethod
    def _son(v, kesin):
        """Çalışma kopyasından son değeri temsil biçimine döndürür."""
        if kesin:
            return int(v) if v.denominator == 1 else v
        return v

    def _ust_ucgen(self):
        """Gauss eleme: üst üçgen + dönüşüm sayısı + mertebe (yerinde)."""
        M, kesin = self._esit_mod()
        n, m = self.satir, self.sutun
        degistirme = 0
        satir = 0
        for sutun in range(m):
            if satir >= n:
                break
            # Kısmi pivotlama: sütundaki en büyük mutlak değeri seç
            en_i = max(range(satir, n), key=lambda i: abs(M[i][sutun]))
            if M[en_i][sutun] == 0:
                continue
            if en_i != satir:
                M[satir], M[en_i] = M[en_i], M[satir]
                degistirme += 1
            for i in range(satir + 1, n):
                oran = M[i][sutun] / M[satir][sutun]
                for j in range(sutun, m):
                    M[i][j] -= oran * M[satir][j]
                M[i][sutun] = 0 if kesin else 0.0
            satir += 1
        return M, degistirme, satir, kesin

    def det(self):
        """Determinant — kare matris; kesin girdide kesin sonuç."""
        if self.satir != self.sutun:
            raise MatrisHatasi("determinant için matris kare olmalı")
        M, degistirme, mertebe, kesin = self._ust_ucgen()
        if mertebe < self.satir:
            return 0
        sonuc = Fraction(1) if kesin else 1.0
        for i in range(self.satir):
            sonuc *= M[i][i]
        if degistirme % 2:
            sonuc = -sonuc
        return self._son(sonuc, kesin)

    def ters(self):
        """Ters matris (Gauss-Jordan) — kesin girdide kesin sonuç."""
        if self.satir != self.sutun:
            raise MatrisHatasi("ters için matris kare olmalı")
        n = self.satir
        M, kesin = self._esit_mod()
        birim = [[Fraction(1) if (kesin and i == j) else (1.0 if (not kesin and i == j) else (Fraction(0) if kesin else 0.0))
                  for j in range(n)] for i in range(n)]
        for sutun in range(n):
            en_i = max(range(sutun, n), key=lambda i: abs(M[i][sutun]))
            if M[en_i][sutun] == 0:
                raise MatrisHatasi("matrisin tersi yok (determinant sıfır)")
            if en_i != sutun:
                M[sutun], M[en_i] = M[en_i], M[sutun]
                birim[sutun], birim[en_i] = birim[en_i], birim[sutun]
            pivot = M[sutun][sutun]
            for j in range(n):
                M[sutun][j] /= pivot
                birim[sutun][j] /= pivot
            for i in range(n):
                if i == sutun:
                    continue
                oran = M[i][sutun]
                if oran == 0:
                    continue
                for j in range(n):
                    M[i][j] -= oran * M[sutun][j]
                    birim[i][j] -= oran * birim[sutun][j]
        return Matris([[self._son(birim[i][j], kesin) for j in range(n)]
                       for i in range(n)])

    def mertebe(self):
        """Satır mertebesi (rank) — Gauss eleme ile."""
        _, _, mertebe, _ = self._ust_ucgen()
        return mertebe

    def iz(self):
        """Köşegen toplamı (trace) — kare matris."""
        if self.satir != self.sutun:
            raise MatrisHatasi("iz için matris kare olmalı")
        return sum(self._s[i][i] for i in range(self.satir))

    def sistemCoz(self, b):
        """A·x = b sistemini çözer (Gauss-Jordan); x sütun matrisi döner."""
        if not isinstance(b, Matris):
            raise MatrisHatasi("sistemCoz ikinci argümanı matris olmalı: sistemCoz(A, b)")
        if self.satir != self.sutun:
            raise MatrisHatasi("sistemCoz için A kare olmalı")
        n = self.satir
        if b.satir == 1 and b.sutun == n:
            bs = [[b._s[0][j]] for j in range(n)]          # satır vektörü kabul
        elif b.sutun == 1 and b.satir == n:
            bs = [[v] for v in [satir[0] for satir in b._s]]
        else:
            raise MatrisHatasi(f"b, {n} elemanlı bir vektör olmalı")
        M, kesin = self._esit_mod()
        aug = [M[i] + bs[i] for i in range(n)]
        for sutun in range(n):
            en_i = max(range(sutun, n), key=lambda i: abs(aug[i][sutun]))
            if aug[en_i][sutun] == 0:
                raise MatrisHatasi("sistemin tek çözümü yok (determinant sıfır)")
            if en_i != sutun:
                aug[sutun], aug[en_i] = aug[en_i], aug[sutun]
            pivot = aug[sutun][sutun]
            for j in range(sutun, n + 1):
                aug[sutun][j] /= pivot
            for i in range(n):
                if i == sutun:
                    continue
                oran = aug[i][sutun]
                if oran == 0:
                    continue
                for j in range(sutun, n + 1):
                    aug[i][j] -= oran * aug[sutun][j]
        return Matris([[self._son(aug[i][n], kesin)] for i in range(n)])

    # ---- üreticiler ---------------------------------------------------

    @classmethod
    def bos(cls, m, n=None):
        """Sıfır matris: sifirMatris(m, n) veya sifirMatris(n) → n×n."""
        n = m if n is None else n
        return cls([[0] * n for _ in range(m)])

    @classmethod
    def dolu(cls, m, n=None):
        """Birler matrisi: birlerMatris(m, n) veya birlerMatris(n)."""
        n = m if n is None else n
        return cls([[1] * n for _ in range(m)])

    @classmethod
    def birim(cls, n):
        """Birim matris: I — köşegende 1, diğer yerlerde 0."""
        return cls([[1 if i == j else 0 for j in range(n)] for i in range(n)])

    @classmethod
    def aralik(cls, bas, bit, n):
        """aralik(bas, bit, n) — [bas, bit] aralığında n noktalık satır vektörü."""
        if isinstance(n, bool) or not isinstance(n, (int, float)) or int(n) != n:
            raise MatrisHatasi("aralik için nokta sayısı tam sayı olmalı")
        n = int(n)
        if n < 2:
            raise MatrisHatasi("aralik için en az 2 nokta gerekli")
        adim = (bit - bas) / (n - 1)
        return cls([[bas + i * adim for i in range(n)]])

    def __str__(self):
        return matris_metni(self)

    def __repr__(self):
        return f"Matris({self.satir}×{self.sutun})"


def matris_metni(m):
    """Matrisi hizalanmış 2B metne çevirir (yaz için)."""
    hucreler = [[sayi_metni(v) for v in satir] for satir in m._s]
    genislik = max(len(c) for satir in hucreler for c in satir)
    satirlar = ["[" + "  ".join(c.rjust(genislik) for c in satir) + "]"
                for satir in hucreler]
    return "\n".join(satirlar)
