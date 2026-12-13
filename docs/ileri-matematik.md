# İleri Matematik (v0.4) — MATLAB & Wolfram esintili

MathProg v0.4, **MATLAB**'ın en sevilen sayısal özelliklerini ve **Wolfram
Alpha / Mathematica**'nın en sevilen sembolik özelliklerini dile taşır.
Bütün adlar Türkçe **ve** İngilizcedir.

## 1. MATLAB: kolon operatörü `:`

MATLAB'ın en sevilen operatörü — vektör üretmenin kısa yolu:

```mathprog
yaz 1:5            # [1  2  3  4  5]
yaz 1:2:9          # [1  3  5  7  9]   (baş:artış:bitiş)
yaz 5:-2:1         # [5  3  1]          (negatif artış)
yaz 0.5:2.5        # [0.5  1.5  2.5]

A = 1:10           # doğrudan değişkene atanabilir
yaz A(3)           # 3  (1 tabanlı indeks)
```

Not: boş aralık (`5:1`) hata verir; sınır 10000 elemandır.
İngilizce çağrı biçimi: `colon(1, 5)`.

## 2. MATLAB: eleman bazlı operatörlar `.*` `./` `.^`

Matrislerde **eleman eleman** işlem (skalerlerde normal işlem gibi):

```mathprog
A = matris(1, 2; 3, 4)
yaz A .* A         # [ 1   4]   eleman bazlı çarpım
                   # [ 9  16]
yaz A .^ 2         # [ 1   4]   her elemanın karesi
                   # [ 9  16]
yaz 2 ./ A         # her elemanı 2'ye bölünmüş (sıra önemli!)
```

## 3. MATLAB: istatistik ve vektör işlemleri

| Türkçe | İngilizce | Anlamı |
|--------|-----------|--------|
| `toplam(A)` | `sum(A)` | eleman toplamı |
| `ortalama(A)` | `mean(A)` | aritmetik ortalama |
| `ortanca(A)` | `median(A)` | ortanca (medyan) |
| `sirala(A)` | `sort(A)` | artan sırada satır vektörü |
| `min(A)` / `max(A)` | `min` / `max` | en küçük / en büyük eleman |
| `icCarpim(a, b)` | `dot(a, b)` | iç (nokta) çarpım |
| `disCarpim(a, b)` | `cross(a, b)` | dış (vektör) çarpım — 3B |
| `norm(v)` | `norm(v)` | Öklid normu |
| `diyagonal(A)` | `diag(A)` | köşegen çıkar / matris kur |

```mathprog
v = matris(3, 1, 4, 1, 5)
yaz toplam(v), ortalama(v), ortanca(v)     # 14  2.8  3
yaz norm(matris(3, 4))                     # 5
yaz diyagonal(matris(7, 8))                # [7  0]  [0  8]
```

## 4. Wolfram: kısmi türev ve gradyan

`D[f, x]` karşılığı — değişken **belirtilerek** türev, üstelik sıra ile:

```mathprog
yaz kismiTurev(x^2 * y, x)     # 2*x*y    (y sabit)
yaz partial(x^2 * y, y)        # x^2      (İngilizce)
yaz turev(x^5, x, 2)           # 20*x^3   (2. türev)
yaz gradyan(x^2 + 2*y)         # gradyan = 2*x, 2
```

## 5. Wolfram: `FindRoot` — sayısal kök

Newton-Raphson ile başlangıçtan yakınsayan kök:

```mathprog
yaz kokBul(cos(x) - x, 1)      # 0.7390851332151607  (Dottie sayısı)
yaz kokBul(x^2 - 2, 1)         # 1.41421356237...    (√2)
findroot(sin(x), 3)            # İngilizce
```

## 6. Wolfram: `NIntegrate` — sayısal integral

Simpson kuralı (200 aralık); kapalı biçimi olmayan fonksiyonlar için:

```mathprog
yaz sayisalIntegral(x^2, 0, 3)         # 9
yaz sayisalIntegral(sin(x), 0, pi)     # 2
nintegrate(exp(x), 0, 1)               # İngilizce
```

## 7. Wolfram: `Sum` / `Product` — seriler

```mathprog
yaz toplam(i^2, i, 1, 10)      # 385     (1²+2²+...+10²)
yaz toplam(i, i, 1, 100)       # 5050
yaz carpim(i, i, 1, 5)         # 120     (5!)
```

`toplam` ayrıca matris toplamı da yapar: `toplam(matris(1, 2, 3))` = 6.

## 8. Wolfram: `DSolve` — diferansiyel denklemler

`dcoz(turev(y) = f, y)` — birinci mertebeden, iki temel biçim:

```mathprog
yaz dcoz(turev(y) = x^2, y)      # y = x^3/3 + C      (y' = f(x))
yaz dcoz(turev(y) = 2*x*y, y)    # y = C*e^x^2        (y' = g(x)·y)
yaz dcoz(turev(y) = sin(x), y)   # y = -cos(x) + C
```

- `y' = f(x)` → doğrudan integral + C
- `y' = g(x)·y` (ayrışabilir) → `y = C·e^(∫g dx)`
- Diğer biçimler açıklayıcı hata verir

## 9. Wolfram: sayı kuramı

| Türkçe | İngilizce | Anlamı |
|--------|-----------|--------|
| `ebob(a, b)` | `gcd(a, b)` | en büyük ortak bölen |
| `ekok(a, b)` | `lcm(a, b)` | en küçük ortak kat |
| `asalMi(n)` | `primeq(n)` | asal mı? |
| `asalCarpanlar(n)` | `factorinteger(n)` | asal çarpanlara ayırma |
| `binom(n, k)` | `binomial(n, k)` | binom katsayısı |
| `faktoriyel(n)` | `factorial(n)` | faktöriyel |

```mathprog
yaz asalCarpanlar(360)     # 360 = 2^3 * 3^2 * 5
yaz binom(10, 3)           # 120
```

## 10. Özdeğerler — `ozdeger` / `eig`

```mathprog
yaz ozdeger(matris(3, 1; 1, 3))     # [4  2]
```

Şimdilik 1×1 ve 2×2 matrislerde çalışır (karakteristik denklem);
karmaşık özdeğerler için açıklayıcı hata verir.

## Notlar

- `kokBul` türevi sayısal (merkezî fark) hesaplar; dik noktada hata verir.
- `sayisalIntegral` tanımsız nokta içeren aralıkta açıklayıcı hata verir.
- Serilerde üst sınır 1.000.000 adımla sınırlıdır; boş seri: toplam = 0,
  çarpım = 1.
- Çıktı biçimleri deterministiktir; kesir girdiler çoğu yerde kesir kalır.
