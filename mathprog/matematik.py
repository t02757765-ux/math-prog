"""
Özel matematik fonksiyonları (v0.5) — gamma, beta, Lambert W, sayı kuramı.

Araştırma notları (uygulanan algoritmalar):
- Γ(x): Lanczos yaklaşımı (g=7, 9 katsayı) — CPython `math.gamma` ile aynı
  aile; Re(z) <= 1/2 için yansıma formülü Γ(z)Γ(1-z) = π/sin(πz) kullanılır.
  Kaynak: en.wikipedia.org/wiki/Lanczos_approximation
- W(x): Halley iterasyonu — w_{n+1} = w - f/(e^w(w+1) - (w+2)f/(2w+2)),
  f = w·e^w - x. Başlangıç: W₀ için w=1 (x≥-1/e), W₋₁ için w=-2.
  Kaynak: blogs.mathworks.com/cleve/2013/09/02/the-lambert-w-function
"""

import math
from fractions import Fraction


class MatematikHatasi(ValueError):
    """Özel fonksiyon alan/argüman hataları (dostça mesajlarla)."""
    pass

# ---------------------------------------------------------------------------
# Gamma ve beta
# ---------------------------------------------------------------------------

# Lanczos katsayıları (g = 7, Boost/CPython ile aynı sabitler)
_LANCZOS = (
    0.99999999999980993, 676.5203681218851, -1259.1392167224028,
    771.32342877765313, -176.61502916214059, 12.507343278686905,
    -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7,
)


def gamma(x):
    """Γ(x) — tam sayılarda tam (int), diğer yerlerde float.

    Γ(1) = 1, Γ(5) = 24 (= 4!), Γ(0.5) = √π.
    """
    if isinstance(x, bool):
        raise MatematikHatasi("gamma için sayı gerekli")
    if isinstance(x, (int, Fraction)) and int(x) == x:
        n = int(x)
        if n <= 0:
            raise MatematikHatasi("gamma: tam sayılarda Γ(n) yalnızca n > 0 için tanımlı")
        sonuc = 1
        for k in range(2, n):
            sonuc *= k
        return sonuc          # Γ(n) = (n-1)!
    xf = float(x)
    if xf <= 0 and xf == int(xf):
        raise MatematikHatasi("gamma: kutup noktası (negatif tam sayı)")
    if xf < 0.5:
        # Yansıma formülü: Γ(z) = π / (sin(πz) · Γ(1-z))
        return math.pi / (math.sin(math.pi * xf) * gamma(1 - xf))
    z = xf - 1.0
    t = _LANCZOS[0]
    for i in range(1, 9):
        t += _LANCZOS[i] / (z + i)
    u = z + 7.5          # z + g + 0.5, g = 7
    return math.sqrt(2 * math.pi) * (u ** (z + 0.5)) * math.exp(-u) * t


def beta(a, b):
    """B(a, b) = Γ(a)·Γ(b) / Γ(a+b) — beta fonksiyonu."""
    return gamma(a) * gamma(b) / gamma(a + b)


# ---------------------------------------------------------------------------
# Lambert W
# ---------------------------------------------------------------------------

def lambert_w(x, dal=0):
    """W(x): w·e^w = x denkleminin çözümü (Halley iterasyonu).

    dal = 0  → W₀ (ana dal), x >= -1/e
    dal = -1 → W₋₁ (alt dal), -1/e <= x < 0
    """
    xf = float(x)
    if dal not in (0, -1):
        raise MatematikHatasi("lambertW dalı yalnızca 0 (W0) veya -1 (W-1) olabilir")
    if xf < -1 / math.e - 1e-12:
        raise MatematikHatasi("lambertW: tanımlı bölge x >= -1/e")
    if dal == -1:
        if xf >= 0:
            raise MatematikHatasi("lambertW(-1, x) yalnızca -1/e <= x < 0 için tanımlı")
        w = -2.0                       # alt dal için güvenilir başlangıç
    else:
        if xf < 0:
            w = -1.0                   # -1/e noktasında W = -1
        elif xf == 0:
            return 0.0
        else:
            w = math.log1p(xf) if xf > 1e-6 else xf  # W₀ ≈ x/(x+1) de iyi
            if w <= 0:
                w = xf / (xf + 1.0)
    for _ in range(100):
        e = math.exp(w)
        f = w * e - xf
        pay = e * (w + 1.0) - (w + 2.0) * f / (2.0 * w + 2.0)
        if pay == 0:
            break
        yeni = w - f / pay
        if abs(yeni - w) <= 1e-15 * (1.0 + abs(w)):
            return yeni
        w = yeni
    return w


# ---------------------------------------------------------------------------
# Sayı kuramı yardımcıları (SageMath/Maxima sevilenleri)
# ---------------------------------------------------------------------------

def fibonacci(n):
    """F(n) — 0 tabanlı: F(0)=0, F(1)=1, F(10)=55."""
    if isinstance(n, bool) or not isinstance(n, (int, float, Fraction)) \
            or int(n) != n or n < 0:
        raise MatematikHatasi("fib için negatif olmayan tam sayı gerekli")
    a, b = 0, 1
    for _ in range(int(n)):
        a, b = b, a + b
    return a


def asallar(n):
    """n'e kadar (dahil) asallar — Elek yöntemi (sieve)."""
    if isinstance(n, bool) or not isinstance(n, (int, float, Fraction)) \
            or int(n) != n or n < 2:
        raise MatematikHatasi("asallar için 2 veya daha büyük tam sayı gerekli")
    n = int(n)
    if n > 1_000_000:
        raise MatematikHatasi("asallar: sınır 1.000.000")
    eleme = [True] * (n + 1)
    eleme[0] = eleme[1] = False
    k = 2
    while k * k <= n:
        if eleme[k]:
            for i in range(k * k, n + 1, k):
                eleme[i] = False
        k += 1
    return [i for i, v in enumerate(eleme) if v]


def carpanlar(n):
    """n'in pozitif bölenleri (artan sırada)."""
    if isinstance(n, bool) or not isinstance(n, (int, float, Fraction)) \
            or int(n) != n or int(n) < 1:
        raise MatematikHatasi("carpanlar için pozitif tam sayı gerekli")
    n = int(n)
    sonuc = []
    k = 1
    while k * k <= n:
        if n % k == 0:
            sonuc.append(k)
            if k != n // k:
                sonuc.append(n // k)
        k += 1
    return sorted(sonuc)


def us_mod(a, b, m):
    """a^b mod m — hızlı üslü mod (kareye ayırma)."""
    if any(isinstance(v, bool) or not isinstance(v, (int, float, Fraction))
           or int(v) != v for v in (a, b, m)) or m == 0:
        raise MatematikHatasi("usMod üç tam sayı ister (mod > 0)")
    a, b, m = int(a), int(b), int(m)
    if b < 0:
        raise MatematikHatasi("usMod: üs negatif olamaz")
    return pow(a, b, m)
