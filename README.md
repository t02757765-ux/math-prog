# math-prog

<p align="center">
  <img src="assets/logo.png" alt="MathProg logosu" width="180">
</p>

**MathProg** — Python ile yazılmış, matematik odaklı, Türkçe **ve** İngilizce
anahtar kelimeli küçük bir programlama dili.

*A small, math-focused programming language with Turkish & English keywords,
written in pure Python — lexer → parser → interpreter pipeline, no dependencies.*

```mathprog
# fibonacci.mp
fonk fib(n)
    eger n <= 1
        dondur n
    son
    dondur fib(n - 1) + fib(n - 2)
son

i = 0
dongu i < 10
    yaz fib(i)       # 0 1 1 2 3 5 8 13 21 34
    i = i + 1
son
```

## Sembolik matematik + `acikla` (v0.2)

```mathprog
f = turev(x^3 - 2x)            # sembolik türev: 3*x^2 - 2
yaz f(2)                       # 10  (sonuç çağrılabilir)
yaz coz(2x + 3 = 7)            # x = 2
yaz kesir(1,3) + kesir(1,6)    # 1/2  (kesin sonuç)

acikla 2x + 3 = 7
# 1) Denklem x'e göre düzenlendi: 2*x - 4 = 0
# 2) Her iki taraftan 3 çıkarıldı: 2*x = 4
# 3) Her iki taraf 2 sayısına bölündü: x = 2
# Sonuç: x = 2
```

## Matrisler + çizim (v0.3)

```mathprog
A = matris(1, 2; 3, 4)          # MATLAB tadı: ';' satır ayırır
yaz det(A)                       # -2
yaz A(2, 1)                      # 3  (1 tabanlı indeks)
yaz ters(matris(2, 1; 1, 3))     # kesin kesir: [3/5  -1/5]
yaz sistemCoz(matris(2, 1; 1, 3), matris(5; 10))   # Ax = b → [1] [3]

ciz(x^2, -3, 3, "y = x^2")       # ekrana çizgi grafiği (Unicode)
cizNokta(matris(1, 2, 3), matris(1, 4, 9))          # serpme
cizKaydet(sin(x), -3, 3, "g.svg")                   # savefig → SVG
```

## MATLAB + Wolfram ileri matematik (v0.4)

```mathprog
yaz 1:2:9                        # MATLAB kolonu: [1  3  5  7  9]
yaz matris(1, 2; 3, 4) .^ 2      # eleman bazlı: her elemanın karesi
yaz toplam(i^2, i, 1, 10)        # Wolfram Sum: 385
yaz kokBul(cos(x) - x, 1)        # FindRoot: 0.73908513...
yaz sayisalIntegral(x^2, 0, 3)   # NIntegrate: 9
yaz dcoz(turev(y) = x^2, y)      # DSolve: y = x^3/3 + C
yaz kismiTurev(x^2 * y, x)       # D[f, x]: 2*x*y
yaz asalCarpanlar(360)           # FactorInteger: 360 = 2^3 * 3^2 * 5
```

## Birim cebri, teoremler, 3B (v0.5)

```mathprog
yaz 120 km / 1.5 sa              # 80 km/sa — birim cebri!
yaz teorem("pisagor", "a", 3, "b", 4)     # c = 5 (hazır teorem kütüphanesi)
yaz limit(karekok(x^2)/x, x, 0, "sol")    # -1 (tek taraflı limit)
yaz taylor(sin(x), x, 0, 5)               # x^5/120 - x^3/6 + x
yaz laplace(exp(2*t), t, s)               # 1/(s - 2)
yaz coz(x^3 - 6*x^2 + 11*x - 6 = 0)       # x = 1, 2, 3 (Cardano)
yaz dcoz(turev(turev(y)) + y = 0, y)      # C1*cos(x) + C2*sin(x)
yaz yuzeyKaydet(x^2 + y^2, -2, 2, -2, 2, "y.svg")   # 3B yüzey SVG
```

## Özellikler

- **Klasik dil hattı**: el yazımı **lexer** → özyinelemeli iniş **parser** →
  AST → ağaç yürüyen **interpreter** + bağımsız **sembolik motor** (mini CAS)
- **Sembolik matematik**: `turev`, `integral`, `coz`, `sadelestir`, `genislet`,
  `carpanla`, `limit`, `seri`, `yerineKoy`, `sayisal`, `latex`, `guzel`
- **`acikla`** — işini anlatan dil: her matematik işlemin **adım adım Türkçe
  çözümünü** gösterir (diğer hiçbir dilde yok!)
- **Kesin sonuçlar**: `kesir(1,3) + kesir(1,6)` = `1/2`, `√8` = `2√2`
- **Çarpmasız yazım**: `2x + 3`, `(x+1)(x-1)` — matematiği yazdığınız gibi
- **Çift dilli anahtar kelimeler**: `yaz`/`print`, `eger`/`if`,
  `dongu`/`while`, `fonk`/`fn`, `dondur`/`return`, `acikla`/`explain` ...
- **Matematik kütüphanesi**: `karekok`, `sin`, `cos`, `ln`, `log`, `yuvarla`,
  `min`, `max`, `pi`, `e`, `tau` ...
- Değişkenler, özyinelemeli fonksiyonlar, `eger/degilse/son` koşulları,
  `dongu`/`tekrar` döngüleri, `cik`/`devam` kontrolü
- **Matrisler (v0.3)**: `matris(1, 2; 3, 4)`, 1 tabanlı `A(i, j)` indeksleme,
  `det`, `ters`, `transpoze`, `mertebe`, `iz`, `sistemCoz` (Ax = b) —
  SymPy Matrix gibi **kesin** sonuçlar
- **Çizim (v0.3)**: `ciz` (ekrana Unicode grafik), `cizNokta` (scatter),
  `cubuk` (bar), `cizKaydet` (savefig → SVG)
- **MATLAB (v0.4)**: kolon `1:2:9`, eleman bazlı `.* ./ .^`,
  `toplam`/`ortalama`/`ortanca`/`sirala`, `icCarpim`/`disCarpim`, `norm`
- **Wolfram (v0.4)**: `kismiTurev` (D[f,x]), `turev(f, x, n)` (n. türev),
  `gradyan`, `kokBul` (FindRoot), `sayisalIntegral` (NIntegrate),
  `toplam(f, i, a, b)` (Sum), `carpim` (Product), `dcoz` (DSolve),
  `ebob`/`ekok`/`asalMi`/`asalCarpanlar`/`binom`, `ozdeger` (eig)
- **Birim cebri (v0.5)**: `120 km / 1.5 sa` → `80 km/sa`, `donustur`,
  boyut duyarlı kıyaslama ve toplama
- **Teoremler (v0.5)**: `teorem("pisagor", "a", 3, "b", 4)` → `c = 5` —
  30+ hazır formül (geometri, fizik, finans)
- **Analiz (v0.5)**: `limit`/`sinir` (tek taraflı + sonsuz), `taylor`/`seri`,
  `laplace`, `coz` 3. derece (Cardano + açıklama), `dcoz` 2. mertebe,
  `gamma`, `lambertW`, `fib`, `asallar`, `carpanlar`
- **3B + istatistik (v0.5)**: `histogram`, `yuzeyKaydet` (3B tel kafes SVG),
  `nokta3dKaydet` (3B serpme), `enKucukKareler`, `korelasyon`,
  `interpolasyon`, `ozdeger` 3×3
- **REPL** (etkileşimli kabuk) — bloklar çok satırlı, sembolik sonuçlar 2D
- **MathProg Studio** — logolu, tarayıcı tabanlı kendi IDE'miz
  (`python -m mathprog --studio`)
- **VS Code eklentisi** — `vscode-mathprog/`: sözdizimi renklendirme, `#`
  yorumları ve `.mp` dosyaları için logo simgesi
- **Sıfır bağımlılık**: yalnızca Python standart kütüphanesi (3.8+)
- **341 birim testi** ve çalışır örnek programlar

## Hızlı başlangıç

```bash
# Gereken tek şey: Python 3.8+

python -m mathprog examples/merhaba.mp     # bir dosya çalıştır
python -m mathprog -c "yaz 2 ^ 10"         # doğrudan kod çalıştır  -> 1024
python -m mathprog                         # etkileşimli kabuk (REPL)
python -m mathprog --studio                # tarayıcı IDE (http://localhost:8787)
./bin/mp examples/fibonacci.mp             # başlatıcı betikle
```

REPL'de deneyin:

```
>>> x = 5
>>> fonk kare(v) = v ^ 2
>>> yaz kare(x)
25
>>> liste
  x = 5
  kare = ...
>>> cikis
```

## Dil tadımlık

```mathprog
# Değişkenler ve aritmetik
toplam = 0
i = 1
dongu i <= 100
    toplam = toplam + i
    i = i + 1
son
yaz "1..100 toplamı =", toplam     # 5050

# Fonksiyonlar (tek satır veya blok)
fonk kare(x) = x ^ 2
fonk faktoriyel(n)
    eger n <= 1
        dondur 1
    son
    dondur n * faktoriyel(n - 1)
son

# Koşullar, mantık, metinler
x = 12
eger (0 < x) ve (x < 20)
    yaz yazi(x) + " aralıkta; karesi " + yazi(kare(x))
son
```

## Komutlar (anahtar kelimeler)

| Türkçe | İngilizce | Anlamı |
|--------|-----------|--------|
| `yaz` | `print` | ekrana yaz |
| `oku` | `input` | kullanıcıdan girdi al |
| `fonk` | `fn` | fonksiyon tanımla |
| `eger` / `degilse` | `if` / `else` | koşul |
| `dongu` | `while` | koşullu döngü |
| `tekrar` | `repeat` | N kez tekrarla |
| `dondur` | `return` | fonksiyondan dön |
| `cik` / `devam` | `break` / `continue` | döngü kontrolü |
| `son` | `end` | bloğu kapat |
| `ve`, `veya`, `degil` | `and`, `or`, `not` | mantık |
| `dogru` / `yanlis` | `true` / `false` | bool değerler |

Operatörler: `+ - * / % ^` · karşılaştırmalar `== != < <= > >=`
(üs `^` sağa bağlıdır: `2^3^2` = 512). Ayrıntılar için
[docs/dil-rehberi.md](docs/dil-rehberi.md).

## VS Code eklentisi

```powershell
# Windows (PowerShell) — DİKKAT: önce eklenti klasörüne girin!
cd vscode-mathprog
npm install -g @vscode/vsce      # bir kez
vsce package                     # mathprog-0.2.1.vsix üretir
code --install-extension .\mathprog-0.2.1.vsix
```

`vsce package` **depo kökünde** `ERROR Extension manifest not found` verir —
çalıştırmanız gereken klasör `vscode-mathprog/` (eklentinin `package.json`'ı
oradadır). Geliştirme modu için: VS Code'da `vscode-mathprog/` klasörünü açıp
`F5`'e basın. Ayrıntılar: [vscode-mathprog/README.md](vscode-mathprog/README.md).

## Repo yapısı

```
math-prog/
├── mathprog/            # dil uygulaması
│   ├── lexer.py         #   tokenleştirici
│   ├── tokens.py        #   token türleri + anahtar kelime tablosu
│   ├── parser.py        #   özyinelemeli iniş çözümleyici
│   ├── ast_nodes.py     #   sözdizimi ağacı düğümleri
│   ├── interpreter.py   #   ağaç yürüyen yorumlayıcı + matematik kütüphanesi
│   ├── sembolik.py      #   sembolik motor (mini CAS): türev, integral, coz ...
│   ├── matrisler.py     #   matrisler (det, ters, sistemCoz) — v0.3
│   ├── cizim.py         #   grafik: Unicode + SVG + 3B — v0.3/v0.5
│   ├── birimler.py      #   birim cebri (Miktar, boyut analizi) — v0.5
│   ├── teoremler.py     #   hazır teorem/formül kütüphanesi — v0.5
│   ├── matematik.py     #   gamma, Lambert W, sayı kuramı — v0.5
│   ├── studio.py        #   MathProg Studio — tarayıcı tabanlı IDE
│   ├── errors.py        #   hata türleri
│   └── cli.py           #   komut satırı + REPL + --studio
├── vscode-mathprog/     # VS Code eklentisi (sözdizimi + dosya simgesi teması)
├── assets/              # logo.png, logo.svg ve ikonlar
├── examples/            # çalışır örnek programlar (.mp)
├── tests/               # unittest tabanlı 341 test
├── docs/
│   ├── dil-rehberi.md   # dilin tam sözdizimi ve kuralları
│   ├── sembolik.md      # sembolik matematik + acikla rehberi
│   ├── matris-ve-cizim.md  # matrisler + grafik rehberi (v0.3)
│   ├── ileri-matematik.md  # MATLAB + Wolfram özellikleri (v0.4)
│   ├── birimler-ve-teoremler.md  # birimler, teoremler, analiz (v0.5)
│   └── mimari.md        # lexer→parser→interpreter mimarisi
└── bin/mp               # çalıştırılabilir başlatıcı
```

## Testler

```bash
python -m unittest discover -s tests -v
```

Örnek dosyalar da test edilir; hepsi uçtan uca doğrulanır.

## Yol haritası

- [x] Lexer, parser, yorumlayıcı, REPL (v0.1)
- [x] Fonksiyonlar, özyineleme, döngüler, koşullar (v0.1)
- [x] Matematik kütüphanesi ve sabitler (v0.1)
- [x] Sembolik motor: turev, integral, coz, sadelestir (v0.2)
- [x] `acikla` adım adım Türkçe anlatım (v0.2)
- [x] Kesin kesirler, latex, 2D güzel gösterim, çarpmasız yazım (v0.2)
- [x] Matrisler (det, ters, sistemCoz), aralik/linspace, 1 tabanlı indeks (v0.3)
- [x] `ciz`/`cizNokta`/`cubuk` ekrana grafik + `cizKaydet` SVG (v0.3)
- [x] `.*` eleman bazlı operatörler, `:` kolonu, MATLAB istatistik (v0.4)
- [x] Wolfram: kismiTurev, gradyan, kokBul, sayisalIntegral, dcoz, sayı kuramı (v0.4)
- [x] Birim cebri, teorem kütüphanesi, limit/taylor/laplace, 3. derece + 2. mertebe Dİ (v0.5)
- [x] 3B yüzey/serpme grafikleri, histogram, regresyon, gamma/Lambert W (v0.5)
- [ ] Birim cebri (`120 km / 1.5 sa`), diferansiyel denklem `dcoz` (v0.5)
- [ ] Dosya giriş/çıkış, modül sistemi

## English summary

**MathProg** is a tiny math-oriented programming language implemented in pure
Python (no dependencies) as a classic language pipeline: hand-written **lexer**
→ recursive-descent **parser** → AST → tree-walking **interpreter**, plus a
standalone **symbolic engine** (mini CAS). Keywords are bilingual
(Turkish/English): `yaz`/`print`, `eger`/`if`, `dongu`/`while`, `fonk`/`fn`.
v0.2 adds **symbolic math** — `turev` (derivative), `integral`, `coz` (equation
solver), `sadelestir`, `genislet`, `carpanla`, `limit`, `seri`, `latex` —
**exact fractions** (`kesir(1,3) + kesir(1,6)` = `1/2`), **implicit
multiplication** (`2x + 3`), and the unique **`acikla`** command that narrates
every math step in Turkish ("Her iki taraftan 3 çıkarıldı ..."). Run
`python -m mathprog` for a REPL (symbolic results render in 2D) or
`python -m mathprog file.mp` to execute a program. See
[docs/sembolik.md](docs/sembolik.md) for the symbolic math guide.
v0.3 adds **matrices** (SymPy-Matrix-like exact linear algebra:
`matris(1, 2; 3, 4)`, 1-based `A(i, j)`, `det`, `ters`/`inv`,
`sistemCoz`/`linsolve`) and **plotting** (Matplotlib-style: `ciz`/`plot`
draws Unicode charts on screen, `cizNokta`/`scatter`, `cubuk`/`bar`,
`cizKaydet`/`savefig` writes SVG). Guide:
[docs/matris-ve-cizim.md](docs/matris-ve-cizim.md).
v0.4 brings **MATLAB favorites** (the colon `1:2:9`, element-wise
`.* ./ .^`, `sum`/`mean`/`sort`/`dot`/`cross`) and **Wolfram favorites**
(`kismiTurev` = `D[f,x]`, nth derivative, `gradyan`, `kokBul`/`findroot`,
`sayisalIntegral`/`nintegrate`, `toplam(f,i,a,b)` = `Sum`, `dcoz`/`dsolve`
for first-order ODEs, `gcd`/`primeq`/`factorinteger`/`binomial`,
`ozdeger`/`eig`). Guide:
[docs/ileri-matematik.md](docs/ileri-matematik.md).
v0.5 adds **unit algebra** (`120 km / 1.5 sa` → `80 km/sa`, `donustur`),
a **theorem library** (`teorem("pisagor", "a", 3, "b", 4)` → `c = 5`, 30+
formulas), **limit/taylor/laplace** (Maxima-style, one-sided limits),
**cubic equations** (Cardano with step-by-step `acikla`), **2nd-order
ODEs** (`dcoz(turev(turev(y)) + y = 0, y)`), special functions
(`gamma`, `lambertW`), **3D plots** (`yuzeyKaydet`, `nokta3dKaydet`),
`histogram`, regression (`enKucukKareler`, `korelasyon`, `interpolasyon`).
Guide: [docs/birimler-ve-teoremler.md](docs/birimler-ve-teoremler.md).


## 👥 Çok Oyunculu

Oyunu arkadaşlarınla birlikte, aynı 3D okulda oynamak için:

```
node multiplayer-server.js
```

Sunucu oyunu ve canlı oyuncu/sohbet API'sini aynı adrese (varsayılan: http://localhost:8080) sunar.
Arkadaşların aynı linki açınca okulda birbirinizi görür, birlikte dolaşır ve oyun içi sohbetten yazışırsınız.
Sunucu çalışmıyorsa (ör. dosya doğrudan açılırsa) oyun tek oyunculu olarak aynen devam eder.
Oyunun başlangıç ekranındaki 👥 lobiden oda davet linki oluşturulabilir ve "🚀 HEP BİRLİKTE BAŞLA!" ile oyun herkes için aynı anda başlatılır (oda linki `?room=...` parametresiyle gelir).

Not: İnternetten oynamak için sunucuyu herkesten erişilebilir bir adrese (ör. Arena önizlemesi veya kendi barındırman) açman gerekir.
