# Birim Cebri, Teoremler ve İleri Analiz (v0.5)

v0.5; MATLAB, Wolfram Alpha, Maxima, SageMath, GeoGebra ve Desmos'un en
sevilen özelliklerini (araştırılıp) MathProg'e taşır. Bütün adlar Türkçe
**ve** İngilizcedir.

## 1. Birim cebri — `120 km / 1.5 sa`

Birimler yerleşik sabittir; `120 km` = 120 × km (örtük çarpım) olur ve
boyut analizi otomatik yürür:

```mathprog
yaz 120 km / 1.5 sa          # 80 km/sa
yaz 5 kg + 500 gram          # 5.5 kg   (uyumlu birimler toplanır)
yaz 2 metre * 3 metre        # 6 metre^2
yaz 100 km / 2 sa < 60 km/sa # doğru  (kıyas da boyut duyarlı)
yaz donustur(120 km / 1.5 sa, "m/s")   # 22.2222222222 m/s
yaz birimListesi()           # bütün birimler
```

- Uyumsuz toplam (`5 km + 3 kg`) açıklayıcı hata verir.
- `donustur` birim dizgileri anlar: `"m/s"`, `"km^2"`, `"kg*m/s^2"`.
- Yerleşik adlarla çakışan kısa adlar (`m`, `s`, `g`, `min`) sabit
  olarak kayıtlı DEĞİLDİR — `metre`, `saniye`, `gram`, `dakika` kullanın.
  (`donustur("m/s")` dizgileri her zaman çalışır.)

Boyutlar: uzunluk (m), zaman (s), kütle (kg), alan (m²), hacim (m³)
tabanlarına bağlıdır; `km/sa` gibi bileşikler otomatik birleşir.

## 2. Teorem kütüphanesi — `teorem(...)`

Bilinenleri verin, bilinmeyeni çözsün:

```mathprog
yaz teorem("pisagor", "a", 3, "b", 4)        # c = 5
yaz teorem("hiz", "mesafe", 120 km, "zaman", 1.5 sa)   # hiz = 80 km/sa
yaz teorem("ohm", "voltaj", 12, "akim", 2)   # direnc = 6
yaz teorem("cemberAlan", "r", 2)             # alan = 12.5663706144
yaz teorem("pisagor")                        # formülü göster
yaz teoremListesi()                          # bütün formüller
```

Kural: `teorem("ad", "değişken", değer, ...)` — her değişken için bir
değer verilir; **tek bilinmeyen** bırakılırsa o çözülür. Birimli değerler
geçerli (sonuç da birimli gelir).

Kütüphanede 30+ formül var: `pisagor`, `ucgenAlan`, `dikdortgenAlan`,
`kareAlan`, `cemberAlan`, `cemberCevre`, `kureHacim`, `kureYuzey`,
`silindirHacim`, `koniHacim`, `kutuHacim`, `mesafe2d`, `egim`, `hiz`,
`ivme`, `kuvvet`, `is`, `kinetikEnerji`, `potansiyelEnerji`, `guc`,
`basinc`, `yogunluk`, `ohm`, `elektrikGuc`, `sicaklik`, `basitFaiz`,
`bilesikFaiz`, `vki` ... (İngilizce adlar da geçerli: `pythagoras`,
`circleArea`, `speed`, `ohmsLaw`.)

## 3. Limit ve Taylor (Maxima geleneği)

```mathprog
yaz limit(sin(x)/x, x, 0)              # 1     (L'Hôpital)
yaz limit(karekok(x^2)/x, x, 0, "sag") # 1     (tek taraflı!)
yaz limit(karekok(x^2)/x, x, 0, "sol") # -1
yaz limit(1/x, x, 0, "sag")            # sonsuz
yaz limit((2*x^2+1)/(x^2-1), x, sonsuz)  # 2   (lider katsayı)
yaz taylor(sin(x), x, 0, 5)            # x^5/120 - x^3/6 + x
yaz taylor(cos(x), x, 0, 4)            # x^4/24 - x^2/2 + 1
```

`sinir` = `limit`, `seri` = `taylor` (Türkçe takma adlar).
Çift taraflı limit yoksa ("taraflar farklı") açıklayıcı hata verilir.

Sembolik motor, `k·π` (k rasyonel) argümanlarında trigonometrik fonksiyonları
**tam değere** indirger — `cos(pi/2)` = 0, `sin(pi)` = 0, `cos(pi)` = -1,
`tan(pi/4)` = 1, `sin(pi/6)` = 1/2. Böylece π civarındaki limitler de
doğru çalışır:

```mathprog
yaz limit(x/cos(x), x, pi/2, "sag")    # -sonsuz  (kutup!)
yaz limit(x/cos(x), x, pi/2, "sol")    # sonsuz
yaz limit((x - pi/2)/cos(x), x, pi/2)  # -1       (0/0, L'Hôpital)
yaz limit(sin(x)/(x - pi), x, pi)      # -1
yaz sadelestir(sin(pi/3))              # 3^(1/2)/2  (tam değer)
```

## 4. Laplace dönüşümü (Maxima/Sage `laplace`)

```mathprog
yaz laplace(1, t, s)          # 1/s
yaz laplace(t^2, t, s)        # 2/s^3
yaz laplace(sin(3*t), t, s)   # 3/(s^2 + 9)
yaz laplace(exp(2*t), t, s)   # 1/(s - 2)   (kaydırma kuralı)
```

Sabitler, t^n, e^(at+b), sin/cos/sinh/cosh(at+b), toplamlar, sabit
çarplar ve e^(at) ile çarpımlar desteklenir.

## 5. 3. derece denklemler — Cardano + açıklaması

```mathprog
yaz coz(x^3 - 6*x^2 + 11*x - 6 = 0)   # x = 1, 2, 3  (rasyonel kökler)
yaz coz(x^3 + x - 1 = 0)              # Cardano, tek gerçek kök
yaz coz(x^3 - 3*x + 1 = 0)            # üç gerçek kök (trigonometrik)
acikla coz(x^3 + x = 1)               # adım adım açıklama!
```

Yöntem sırası: rasyonel kökler teoremi → sentetik bölme → Cardano
(D > 0), çakışık kökler (D = 0), trigonometrik çözüm (D < 0).
`acikla` ile her adım Türkçe açıklanır.

## 6. 2. mertebe diferansiyel denklemler (`dcoz`)

```mathprog
yaz dcoz(turev(turev(y)) = 6*x, y)             # y = x^3 + C2*x + C1
yaz dcoz(turev(turev(y)) + y = 0, y)           # y = C1*cos(x) + C2*sin(x)
yaz dcoz(turev(turev(y)) - 3*turev(y) + 2*y = 0, y)   # C1*e^2x + C2*e^x
yaz dcoz(turev(turev(y)) + y = 2, y)           # + partiküler çözüm
yaz dcoz(turev(y) + y = 3, y)                  # 1. mertebe doğrusal
```

Sabit katsayılı doğrusal denklemler: karakteristik denklem (homojen) +
belirsiz katsayılar/varyasyon parametreleri (partiküler). Rezonans
durumları (sağ taraf homojen çözümün parçasıysa) dahil çalışır.

## 7. Özel fonksiyonlar ve sayı kuramı

| Türkçe | İngilizce | Anlamı |
|--------|-----------|--------|
| `gamma(x)` | `Gamma(x)` | Γ fonksiyonu (Lanczos) |
| `beta(a, b)` | `Beta(a, b)` | beta fonksiyonu |
| `lambertW(x)` | `LambertW(x)` | W·e^W = x çözümü (Halley) |
| `fib(n)` | `fibonacci(n)` | Fibonacci |
| `asallar(n)` | `primes(n)` | n'e kadar asallar |
| `carpanlar(n)` | `divisors(n)` | bölenler |
| `usMod(a, b, m)` | `powmod(a, b, m)` | a^b mod m |
| `bicim(x, n)` | `format(x, n)` | sayı biçimi ("3.14") |

```mathprog
yaz gamma(5)        # 24
yaz lambertW(1)     # 0.5671432904097838   (Omega sabiti)
yaz asallar(30)     # [2  3  5  7  11  13  17  19  23  29]
```

## 8. 3B grafik + histogram (Matplotlib eksikleri)

```mathprog
histogram(matris(1, 2, 2, 3, 3, 3), 3, "Veri")     # ekranda ASCII
yaz histogramKaydet(matris(1, 2, 3, 4), 4, "h.svg") # SVG
yaz yuzeyKaydet(x^2 + y^2, -2, 2, -2, 2, "y.svg", "Parabol")  # 3B tel kafes
yaz nokta3dKaydet(matris(1, 2, 3), matris(1, 2, 3), matris(1, 4, 9), "n.svg")
```

`yuzeyKaydet` izometrik projeksiyonlu SVG tel kafes yüzey üretir
(matplotlib `plot_surface` benzeri); `nokta3dKaydet` 3B serpme
(`scatter3D` benzeridir, derinlik sıralı).

## 9. Regresyon ve interpolasyon (GeoGebra/Desmos)

```mathprog
yaz korelasyon(matris(1, 2, 3), matris(2, 4, 6))     # 1  (PMCC)
yaz enKucukKareler(matris(1, 2, 3), matris(3, 5, 7)) # y = 2*x + 1 (+ r, r²)
yaz interpolasyon(matris(0, 1, 2), matris(1, 3, 7))  # x^2 + x + 1
```

- `korelasyon|corr` — Pearson r (GeoGebra PMCC)
- `enKucukKareler|fitline` — en küçük kareler doğrusu + r² (Desmos `~`)
- `interpolasyon|interpolate` — Lagrange polinomu (GeoGebra `Polynomial`)

## 10. Özdeğerler 3×3

```mathprog
yaz ozdeger(matris(2, 0, 0; 0, 3, 0; 0, 0, 1))   # [1  2  3]
```

Karakteristik polinom + Cardano ile 3×3 özdeğerler de bulunur
(karmaşık çıkarsa açıklayıcı hata).
