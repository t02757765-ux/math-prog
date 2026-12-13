# Matrisler ve Çizim (v0.3)

MathProg v0.3, iki sevilen kütüphanenin en çok kullanılan özelliklerini dile
taşır: **SymPy Matrix** (kesin doğrusal cebir) ve **Matplotlib** (grafik).
Bütün anahtar kelimeler Türkçe **ve** İngilizcedir.

## 1. Matrisler

### Oluşturma — `matris` / `matrix`

`;` satırları ayırır, `,` elemanları (MATLAB tadı):

```mathprog
A = matris(1, 2; 3, 4)      # 2×2:  [1  2]
                             #       [3  4]
v = matris(1, 2, 3)         # 1×3 satır vektörü
s = matris(1; 2; 3)         # 3×1 sütun vektörü
M = matrix(1, 2; 3, 4)      # İngilizce ad da olur
```

Üreteçler:

| Türkçe | İngilizce | Anlamı |
|--------|-----------|--------|
| `birimMatris(n)` | `eye(n)` | n×n birim matris |
| `sifirMatris(m, n)` | `zeros(m, n)` | sıfır matris (`sifirMatris(n)` → n×n) |
| `birlerMatris(m, n)` | `ones(m, n)` | birler matrisi |
| `aralik(a, b, n)` | `linspace(a, b, n)` | [a, b] aralığında n nokta (1×n) |

### İndeksleme — 1 tabanlı

Matematiğe alışkanlık: ilk eleman `A(1, 1)`.

```mathprog
A = matris(10, 20; 30, 40)
yaz A(1, 2)         # 20
yaz A(2, 1)         # 30
A(1, 1) = 99        # eleman atama
yaz v(2)            # satır/sütun vektörlerinde tek indeks
```

### İşlemler

```mathprog
A + B,  A - B          # toplama / çıkarma (aynı boyut)
A * B                  # matris çarpımı
2 * A,  A * 2,  A / 2  # skaler işlem
A ^ 3                  # kare matris kuvveti (A^0 = birim)
```

### Doğrusal cebir

| Türkçe | İngilizce | Anlamı |
|--------|-----------|--------|
| `det(A)` | `det(A)` | determinant |
| `ters(A)` | `inv(A)` | ters matris |
| `transpoze(A)` | `transpose(A)` | transpoze |
| `mertebe(A)` | `rank(A)` | satır mertebesi |
| `iz(A)` | `trace(A)` | köşegen toplamı |
| `satirlar(A)` | `rows(A)` | satır sayısı |
| `sutunlar(A)` | `cols(A)` | sütun sayısı |
| `sistemCoz(A, b)` | `linsolve(A, b)` | Ax = b sistemini çözer |

**Kesin sonuçlar**: elemanlar tamsayı/kesir ise determinant ve ters de
kesir kalır — SymPy'deki gibi:

```mathprog
yaz ters(matris(2, 1; 1, 3))
# [ 3/5  -1/5]
# [-1/5   2/5]

x = sistemCoz(matris(2, 1; 1, 3), matris(5; 10))
yaz x        # [1]   [3]   — 2x+y=5, x+3y=10 çözüldü
```

## 2. Çizim — Matplotlib tadı

### `ciz` / `plot` — ekrana çizgi grafiği

İlk argüman **serbest**tir: doğrudan formül yazabilirsiniz (değişken `x`
olmak zorunda değil — `t` de olur):

```mathprog
ciz(x^2, -3, 3, "y = x^2")     # formül + başlık
ciz(sin(x)/x, -10, 10)         # kesintili eğri — program durmaz
fonk kare(x) = x ^ 2
ciz(kare, -2, 2)               # fonk ile tanımlı fonksiyon
f = turev(x^3)
ciz(f, -2, 2)                  # sembolik ifade bile çizilebilir
plot(x^2, -3, 3)               # İngilizce ad
```

Ekrana çizim **Unicode** karakterlerle yapılır; terminalde ve MathProg
Studio'da aynı anda çalışır.

### `cizNokta` / `scatter` — serpme grafiği

```mathprog
cizNokta(matris(1, 2, 3, 4), matris(1, 4, 9, 16), "serpme")
```

### `cubuk` / `bar` — sütun grafiği

```mathprog
cubuk(matris(3, 7, 5, 9), "notlar")
```

### `cizKaydet` / `savefig` — dosyaya kaydet

Matplotlib'deki `savefig` gibi, **SVG** vektör dosyası üretir:

```mathprog
yaz cizKaydet(x^2, -2, 2, "grafik.svg", "y = x^2")   # grafik.svg
savefig(sin(x), -3.14, 3.14, "sin.svg")               # İngilizce
```

## 3. Hata mesajları

Hatalar Türkçedir ve yol göstericidir:

```
matris(1, 2) * matris(1, 2)
-> Çarpım için sol matrisin sütunu (2) sağ matrisin satırına (1) eşit olmalı

matris(1, 2)(0, 1)
-> İndeksler 1'den başlar (matematiğe alışkanlık)

ters(matris(1, 2; 2, 4))
-> Matrisin tersi yok (determinant sıfır)
```

## 4. Sınır ve notlar

- Matris elemanları **sayı** olmalı (tamsayı, ondalık, `kesir`).
- `sistemCoz` kare A ister; tek çözüm yoksa hata verir.
- Grafik örnekleme 97 noktadır; tanımsız noktalar kesinti sayılır.
- `ciz` çıktıları terminal içindir; kalıcı görsel için `cizKaydet` kullanın.
