# MathProg Dil Rehberi

MathProg, matematik hesabı için tasarlanmış küçük bir programlama dilidir.
Anahtar kelimeleri hem Türkçe hem İngilizcedir; `yaz 2+2` ile `print 2+2` aynıdır.

Bu belge dilin tam sözdizimini ve çalışma kurallarını anlatır.

---

## 1. Hızlı hatırlatma

```
# Yorum satırları # ile başlar
x = 5                    # değişken atama
yaz x ^ 2 + 1            # ekrana yaz: 26
```

Program çalıştırmak:

```bash
python -m mathprog dosya.mp          # dosya çalıştır
python -m mathprog -c "yaz 2+2"      # doğrudan kod
python -m mathprog                   # etkileşimli kabuk (REPL)
./bin/mp dosya.mp                    # başlatıcı betikle
```

---

## 2. Değerler ve değişkenler

| Tür | Örnek | Açıklama |
|-----|-------|----------|
| Sayı | `42`, `3.14` | Tam sayılar tam kalır; ondalıklar float'tır |
| Metin | `"merhaba"` | Çift tırnak içinde; `\n`, `\t`, `\"`, `\\` kaçışları destekli |
| Bool | `dogru` / `yanlis` (`true` / `false`) | Mantık değerleri |
| bos | bir fonksiyon `dondur` etmezse | `bos` olarak yazdırılır |

Değişken adları harf veya `_` ile başlar; harf, rakam ve `_` içerebilir
(Türkçe harfler de olabilir: `öğrenci_sayısı`).

```
ad = "Ali"
not = 85            # dikkat: 'not'/'degil' anahtar kelime olduğundan kullanılamaz
puan = not          # HATA!  ->  puan_not = 85 gibi bir ad seçin
```

Atama bir ifade **değildir**: `x = y = 3` yazılamaz.

---

## 3. Operatörler ve öncelik

Yüksekten düşüğe:

| Öncelik | Operatör | Açıklama |
|---------|----------|----------|
| 1 | `( ... )` | parantez |
| 2 | `^` | üs (sağa bağlı: `2^3^2` = `2^(3^2)` = 512) |
| 3 | `-x`, `+x` (tekli) | işaret (dikkat: `-2^2` = `-(2^2)` = -4) |
| 4 | `*`, `/`, `%` | çarpma, bölme, mod |
| 5 | `+`, `-` | toplama, çıkarma |
| 6 | `==`, `!=`, `<`, `<=`, `>`, `>=` | karşılaştırma (zincirlenemez!) |
| 7 | `degil` / `not` | mantık değil |
| 8 | `ve` / `and` | mantık ve (kısa devre) |
| 9 | `veya` / `or` | mantık veya (kısa devre) |

Kurallar:

- `+` sayı+sayı veya metin+metin olur: `"a" + "b"` → `ab`.
- `*` metni çoğaltır: `"ha" * 3` → `hahaha`.
- `/` her zaman ondalıklı sonuç verir: `10 / 4` → `2.5`.
- `%` kalanı verir: `17 % 5` → `2`.
- Karşılaştırmalar **zincirlenmez**: `0 < x < 20` hata verir;
  `(0 < x) ve (x < 20)` yazın.
- `dogru == 1` → `yanlış`: bool ile sayı eşit değildir.

---

## 4. Durumlar (statements)

Her durum tek satırda başlar; bloklar `son` ile kapatılır.

### 4.1 Ekrana yazma

```
yaz "merhaba"            # merhaba
yaz "x =", x             # öğeler boşlukla birleşir: x = 5
yaz                      # boş satır
```

### 4.2 Girdi alma

```
oku sayi                       # sayıysa sayı olarak saklanır
oku "Adınız? ", isim           # soru metniyle birlikte
```

### 4.3 Koşul

```
eger x > 0
    yaz "pozitif"
degilse eger x == 0
    yaz "sıfır"
degilse
    yaz "negatif"
son
```

### 4.4 Döngüler

```
# koşullu döngü
dongu i < 10
    i = i + 1
son

# N kez tekrar
tekrar 5
    yaz "tekrar!"
son

# döngüden çıkış / adım atlama
dongu dogru
    ...
    eger bitti
        cik          # döngüyü kır (break)
    son
    eger atlama
        devam        # sonraki adıma geç (continue)
    son
son
```

### 4.5 Fonksiyonlar

```
# tek satırık gövde
fonk kare(x) = x ^ 2

# blok gövde (dondur ile çıkış)
fonk faktoriyel(n)
    eger n <= 1
        dondur 1
    son
    dondur n * faktoriyel(n - 1)
son

yaz kare(5)        # 25
yaz faktoriyel(5)  # 120
```

Kurallar:

- Fonksiyonlar özyinelemelidir (kendilerini çağırabilir).
- `dondur` yoksa fonksiyon `bos` döner.
- Fonksiyonda **var olan** bir değişkene atama dışarıyı etkiler;
  **yeni** değişken fonksiyona özgü kalır (lexical scope).
- Parametre sayısı uyuşmazsa hata verilir.

---

## 5. Yerleşik fonksiyonlar ve sabitler

### Matematik

| Türkçe | İngilizce | Örnek | Sonuç |
|--------|-----------|-------|-------|
| `karekok(x)` | `sqrt(x)` | `karekok(9)` | `3` |
| `mutlak(x)` | `abs(x)` | `mutlak(-4)` | `4` |
| `us(x, y)` | `pow(x, y)` | `us(2, 10)` | `1024` |
| `yuvarla(x)` | `round(x)` | `yuvarla(3.14159, 2)` | `3.14` |
| `taban(x)` | `floor(x)` | `taban(2.7)` | `2` |
| `tavan(x)` | `ceil(x)` | `tavan(2.1)` | `3` |
| `tamsayi(x)` | `int(x)` | `tamsayi(2.9)` | `2` |
| `min(a, b, ...)` | | `min(3, 1, 2)` | `1` |
| `max(a, b, ...)` | | `max(3, 1, 2)` | `3` |
| `rastgele(n)` | | `rastgele(6)` | 0..5 arası rastgele |

### Logaritma ve trigonometri

| İşlev | Açıklama |
|-------|----------|
| `ln(x)` | doğal logaritma |
| `log(x)` | 10 tabanında logaritma |
| `log(x, t)` | t tabanında logaritma |
| `sin(x)`, `cos(x)`, `tan(x)` | trigonometrik (radyan cinsinden) |
| `asin(x)`, `acos(x)`, `atan(x)` | ters trigonometrik |
| `derece(x)` | radyan → derece |
| `radyan(x)` | derece → radyan |

### Metin ve dönüşüm

| İşlev | Açıklama |
|-------|----------|
| `uzunluk(s)` / `len(s)` | metnin uzunluğu |
| `yazi(x)` / `str(x)` | değeri metne çevirir |

### Sabitler

| Ad | Değer |
|----|-------|
| `pi` | 3.141592653589793 |
| `e` | 2.718281828459045 |
| `tau` | 6.283185307179586 |

---

## 6. REPL (etkileşimli kabuk) komutları

| Komut | Açıklama |
|-------|----------|
| `yardim` | yardımı gösterir |
| `liste` | tanımlı değişkenleri listeler |
| `temizle` | bütün değişkenleri siler |
| `cikis` | kabuktan çıkar (Ctrl+D da olur) |

REPL'de bloklar birden çok satıra yazılabilir; kabuk `son` gelene kadar
`...` ile devamını bekler. Değişkenler ve fonksiyonlar oturum boyunca kalıcıdır.

---

## 7. Hatalar

MathProg üç aşamalı hata verir ve hepsinde satır numarasını gösterir:

```
Kaynak Kod Hatası (satır 3): geçersiz karakter '@'
Çözümleme Hatası (satır 5): eger bloğu 'son' ile kapatılmalı
Çalışma Zamanı Hatası (satır 2): tanımsız değişken: 'xyz'
```

- **Kaynak Kod Hatası**: lexer karakterleri okuyamadı.
- **Çözümleme Hatası**: sözdizimi kuralı bozuk.
- **Çalışma Zamanı Hatası**: kod çalıştı ama geçersiz işlem yapıldı
  (sıfıra bölme, tanımsız değişken, tip uyuşmazlığı ...).

Hata programı durdurur; REPL'de ortam bozulmadan devam edilir.

---

## 8. Sembolik matematik (v0.2)

MathProg ifadeleri sembolik olarak da işleyebilir. Ayrıntılı rehber:
[sembolik.md](sembolik.md). Özet:

```
f = turev(x^3 - 2x)          # 3*x^2 - 2  (x tanımsız olabilir!)
yaz f(2)                     # 10
yaz integral(x^2)            # x^3/3
yaz coz(2x + 3 = 7)          # x = 2
yaz sadelestir((x^2-1)/(x-1))# x + 1
yaz kesir(1,3) + kesir(1,6)  # 1/2  (kesin sonuç)
yaz latex(turev(x^2))        # 2 x  (LaTeX)
acikla 2x + 3 = 7            # adım adım Türkçe çözüm!
```

- **Çarpmasız yazım**: `2x`, `(x+1)(x-1)` → `*` koymak gerekmez.
- **Sembolik formlar** (`turev`, `integral`, `coz`, `sadelestir`, `genislet`,
  `carpanla`, `limit`, `seri`, `yerineKoy`, `sayisal`, `guzel`, `latex`)
  argümanlarını değerlendirmez; ham ifadeyi yakalar.
- **`acikla`** her matematik işlemin adım adım Türkçe çözümünü gösterir.
- İfadelerdeki `=` eşitliktir; yalnızca `coz`/`acikla` içinde kullanılır.
- Sembolik sonuçlar çağrılabilir: `f = turev(x^2)` sonra `f(3)`.

---

## 9. Matrisler ve çizim (v0.3)

Kısa bakış — ayrıntılı rehber: [matris-ve-cizim.md](matris-ve-cizim.md).

```mathprog
A = matris(1, 2; 3, 4)         # ';' satır ayırır — MATLAB tadı
yaz A(2, 1)                    # 1 tabanlı indeks -> 3
yaz det(A), ters(A), transpoze(A), mertebe(A), iz(A)
yaz sistemCoz(matris(2, 1; 1, 3), matris(5; 10))   # Ax = b
yaz birimMatris(2), aralik(0, 1, 3)

ciz(x^2, -3, 3, "y = x^2")     # ekrana çizgi grafiği
cizNokta(matris(1, 2), matris(1, 4))               # serpme
cubuk(matris(3, 7, 5))                             # sütun
cizKaydet(x^2, -2, 2, "g.svg")                     # SVG kaydet
```

İngilizce eşanlamlılar: `matrix`, `eye`, `zeros`, `ones`, `linspace`,
`inv`, `transpose`, `rank`, `trace`, `rows`, `cols`, `linsolve`,
`plot`, `scatter`, `bar`, `savefig`.

## 10. İleri matematik (v0.4)

Kısa bakış — ayrıntılı rehber: [ileri-matematik.md](ileri-matematik.md).

```mathprog
yaz 1:2:9                       # MATLAB kolonu -> [1 3 5 7 9]
yaz matris(1, 2) .* matris(3, 4)   # eleman bazlı
yaz toplam(v), ortalama(v), sirala(v), norm(v)

yaz kismiTurev(x^2 * y, x)      # D[f, x]
yaz turev(x^5, x, 2)            # 2. türev
yaz gradyan(x^2 + 2*y)          # gradyan = 2*x, 2
yaz kokBul(cos(x) - x, 1)       # FindRoot
yaz sayisalIntegral(x^2, 0, 3)  # NIntegrate -> 9
yaz toplam(i^2, i, 1, 10)       # Sum -> 385
yaz dcoz(turev(y) = x^2, y)     # DSolve -> y = x^3/3 + C
yaz asalCarpanlar(360)          # FactorInteger
```

## 11. Birimler, teoremler, limit/taylor (v0.5)

Kısa bakış — ayrıntılı rehber: [birimler-ve-teoremler.md](birimler-ve-teoremler.md).

```mathprog
yaz 120 km / 1.5 sa                 # 80 km/sa  (birim cebri)
yaz donustur(120 km / 1.5 sa, "m/s")
yaz teorem("pisagor", "a", 3, "b", 4)     # c = 5
yaz limit(sin(x)/x, x, 0)                 # 1
yaz taylor(sin(x), x, 0, 5)               # x^5/120 - x^3/6 + x
yaz laplace(t^2, t, s)                    # 2/s^3
yaz coz(x^3 - 6*x^2 + 11*x - 6 = 0)       # x = 1, 2, 3
yaz dcoz(turev(turev(y)) + y = 0, y)      # C1*cos(x) + C2*sin(x)
yaz gamma(5), lambertW(1)
yaz yuzeyKaydet(x^2 + y^2, -2, 2, -2, 2, "y.svg")   # 3B SVG
```

## 12. Dilin sınırları (şimdilik)

- Dizi/liste türü yoktur (matrisler vektör yerine geçer).
- Dosya GİRİŞİ yoktur; yalnızca `cizKaydet`/`savefig` SVG yazar.
- Modül (kütüphane) sistemi yoktur.
- Metinler değişmezdir (yeniden birleştirmeyle çalışılır).

Bunlar yol haritasındadır; bkz. [mimari.md](mimari.md) ve README.
