# MathProg Sembolik Matematik (v0.2)

MathProg yalnızca sayı hesaplamaz — **ifadeleri sembolik olarak saklar**:
`x^2 + 2*x` ifadesi, `x`'in değeri bilinmeden işlenir; türevi alınır,
integrali hesaplanır, denklemi çözülür. Üstelik sonuçlar tam (kesin) çıkar:
`kesir(1,3) + kesir(1,6)` → `1/2`, `√8` → `2√2`.

Bu belge v0.2'nin sembolik dilini ve `acikla` özelliğini anlatır.

---

## 1. Sembolik formlar

Bu fonksiyonlar argümanlarını **değerlendirmez**; ham ifadeyi yakalayıp
sembolik motorla işler. Bu sayede tanımsız `x` ile yazabilirsiniz:

```
yaz turev(x^3 - 2x)        # 3*x^2 - 2
yaz integral(x^2)          # x^3/3
yaz coz(2x + 3 = 7)        # x = 2
yaz sadelestir((x^2 - 1)/(x - 1))   # x + 1
yaz genislet((x + 1)^2)    # x^2 + 2*x + 1
yaz carpanla(x^2 - 1)      # (x + 1)*(x - 1)
yaz limit(sin(x)/x, x, 0)  # 1
yaz seri(exp(x), x, 0, 3)  # x^3/6 + x^2/2 + x + 1
yaz yerineKoy(x^2 + 1, x, 3)       # 10
yaz sayisal(karekok(2))    # 1.4142135623730951
yaz latex(turev(x^2))      # 2 x  (yayına hazır LaTeX)
guzel((x^2 + 1)/(x - 1))   # 2D güzel gösterim (kesirler dikey)
```

| Form | Anlamı |
|------|--------|
| `turev(f)` / `turev(f, x)` | türev (değişken belirtilmezse tek aday seçilir) |
| `integral(f)` / `integral(f, x)` | belirsiz integral (+ C'yi siz eklersiniz) |
| `coz(denklem)` / `coz(denklem, x)` | denklem çözümü (1. ve 2. derece) |
| `sadelestir(f)` | genişlet + benzer terimleri topla + kesir sadeleştir |
| `genislet(f)` | çarpımları dağıt, (a+b)^n'i aç |
| `carpanla(f)` | ortak çarpan çıkar, a²-b² kalıbını tanı |
| `limit(f, x, a)` | limit; `a` için `sonsuz` yazılabilir; 0/0'da L'Hôpital |
| `seri(f, x, a, n)` | x = a çevresinde n. dereceye kadar Taylor serisi |
| `yerineKoy(f, x, deger)` | sembole değer koy |
| `sayisal(f)` | sayısal (ondalık) değer |
| `latex(f)` | LaTeX metni |
| `guzel(f)` | 2D unicode gösterim (eşittir işaretiyle basar) |

## 2. Fonksiyonlarla çalışma

`fonk` ile tanımladığınız fonksiyonlar da sembolik olarak işlenebilir:

```
fonk kare(x) = x^2 + 3x
yaz turev(kare)            # 2*x + 3
yaz turev(kare)(5)         # 13  (sonuç çağrılabilir!)
```

Sembolik ifadeler **değer taşır** ve çağrılabilir:

```
f = turev(x^3 - 2x)
yaz f(2)                   # 10
yaz f                      # 3*x^2 - 2
```

## 3. Çarpmasız yazım ve denklemler

Matematiği yazdığınız gibi yazın; `*` koymak gerekmez:

```
yaz coz(2x + 3 = 7)        # 2x → 2*x
yaz genislet((x+1)(x-1))   # x^2 - 1
```

İfadelerdeki `=` bir **eşitliktir**; yalnızca `coz()` ve `acikla`
içinde kullanılabilir (`yaz x = 5` hata verir — atama için `x = 5` yazın).

## 4. `acikla` — işini anlatan dil

MathProg'e özgü özellik: her matematik işlemi **adım adım Türkçe anlatır**.

```
acikla 2 + 3 * 4
# 1) 3 * 4 = 12
# 2) 2 + 12 = 14
# Sonuç: 14

acikla 2x + 3 = 7
# 1) Denklem x'e göre düzenlendi: 2*x - 4 = 0
# 2) Her iki taraftan 3 çıkarıldı: 2*x = 4
# 3) Her iki taraf 2 sayısına bölündü: x = 2
# Sonuç: x = 2

acikla turev(x^3 - 2x)
# 1) toplam kuralı: terim terim türev alınır
# 2) kuvvet kuralı: (x)^3 -> 3*x^2
# 3) çarpım kuralı: (uv)' = u'v + uv' = -2
# Sonuç: 3*x^2 - 2

acikla (x^2 - 9)/(x - 3)
# 1) (x^2 - 9) / (x - 3) pay-payda sadeleşti
# 2) sadeleştirilmiş sonuç: x + 3
# Sonuç: x + 3
```

Kullanım alanları: ödev çözümü, sınav hazırlık, öğretmen anlatımı.
`acikla` bir *durumdur* (statement) — sonucu değiştirmez, yolculuğu gösterir.

## 5. Kesinlik: kesirler ve kökler

```
yaz 10 / 4                 # 2.5   (sayısal bölüm, eskisi gibi)
yaz kesir(1,3) + kesir(1,6)   # 1/2  (KESİN sonuç)
yaz sayisal(kesir(1,3))    # 0.3333333333333333
```

Sembolik motor tam rasyonel aritmetik kullanır; `√8` → `2*2^(1/2)` gibi
kök sadeleştirmeleri otomatiktir.

## 6. Sınırlar (şimdilik)

- `coz` yalnızca 1. ve 2. derece polinom denklemleri çözer
- `integral` temel kuvvet/trigonometri/exp/ln kalıplarını bilir
  (değişken dönüşümü, parçalı integral henüz yok)
- Karmaşık sayılar yoktur (D < 0'da "gerçek çözüm yok" denir)
- `turev` için iç içe zincir kuralı temel düzeydedir

Bunlar yol haritasındadır; bkz. README.

## 7. Motor mimarisi (kısaca)

`mathprog/sembolik.py` bağımsız bir mini CAS'tir:

- **Ifade ağacı**: `Sabit`, `Sembol`, `Toplam`, `Carpim`, `Us`, `Fonk`, `Denklem`
- **Akıllı kurucular** (`topla`, `carp`, `us_al`, `bolme`): her birleşimde
  otomatik sadeleştirme (x - x = 0, x·x = x², 2x + 3x = 5x ...)
- Her işlem `iz` (adım listesi) alabilir → `acikla` böyle çalışır
- Bölme, negatif kuvvettir: a/b = a·b⁻¹
- Dil tarafı (`interpreter.py`) ham AST'yi `cevir_ast` ile bu motora çevirir;
  `turev(x^2)` gibi formlarda değişken, ortamda tanımlı olsa bile **zorunlu
  sembol** kalır (x = 5 iken bile `turev(x^2)` → `2*x`).
