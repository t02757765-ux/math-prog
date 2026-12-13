# math-prog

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

## Özellikler

- **Klasik dil hattı**: el yazımı **lexer** → özyinelemeli iniş **parser** →
  AST → ağaç yürüyen **interpreter**
- **Çift dilli anahtar kelimeler**: `yaz`/`print`, `eger`/`if`,
  `dongu`/`while`, `fonk`/`fn`, `dondur`/`return` ...
- **Matematik kütüphanesi**: `karekok`, `sin`, `cos`, `ln`, `log`, `yuvarla`,
  `min`, `max`, `pi`, `e`, `tau` ...
- Değişkenler, özyinelemeli fonksiyonlar, `eger/degilse/son` koşulları,
  `dongu`/`tekrar` döngüleri, `cik`/`devam` kontrolü
- **REPL** (etkileşimli kabuk) — bloklar çok satırlı yazılabilir
- **Sıfır bağımlılık**: yalnızca Python standart kütüphanesi (3.8+)
- **64 birim testi** ve çalışır örnek programlar

## Hızlı başlangıç

```bash
# Gereken tek şey: Python 3.8+

python -m mathprog examples/merhaba.mp     # bir dosya çalıştır
python -m mathprog -c "yaz 2 ^ 10"         # doğrudan kod çalıştır  -> 1024
python -m mathprog                         # etkileşimli kabuk (REPL)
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

## Repo yapısı

```
math-prog/
├── mathprog/            # dil uygulaması
│   ├── lexer.py         #   tokenleştirici
│   ├── tokens.py        #   token türleri + anahtar kelime tablosu
│   ├── parser.py        #   özyinelemeli iniş çözümleyici
│   ├── ast_nodes.py     #   sözdizimi ağacı düğümleri
│   ├── interpreter.py   #   ağaç yürüyen yorumlayıcı + matematik kütüphanesi
│   ├── errors.py        #   hata türleri
│   └── cli.py           #   komut satırı + REPL
├── examples/            # çalışır örnek programlar (.mp)
├── tests/               # unittest tabanlı 64 test
├── docs/
│   ├── dil-rehberi.md   # dilin tam sözdizimi ve kuralları
│   └── mimari.md        # lexer→parser→interpreter mimarisi
└── bin/mp               # çalıştırılabilir başlatıcı
```

## Testler

```bash
python -m unittest discover -s tests -v
```

Örnek dosyalar da test edilir; hepsi uçtan uca doğrulanır.

## Yol haritası

- [x] Lexer, parser, yorumlayıcı, REPL
- [x] Fonksiyonlar, özyineleme, döngüler, koşullar
- [x] Matematik kütüphanesi ve sabitler
- [ ] Dizi/liste türü (`[1, 2, 3]`) ve dilimleme
- [ ] `tekrar i, 1, 10` biçiminde değişkenli sayaç
- [ ] Dosya giriş/çıkış komutları
- [ ] Modül sistemi (`kullan matematik`)
- [ ] Bytecode derleyici ve sanal makine

## English summary

**MathProg** is a tiny math-oriented programming language implemented in pure
Python (no dependencies) as a classic language pipeline: hand-written **lexer**
→ recursive-descent **parser** → AST → tree-walking **interpreter**, plus a
REPL and file runner. Keywords are bilingual (Turkish/English):
`yaz`/`print`, `eger`/`if`, `dongu`/`while`, `fonk`/`fn`, `dondur`/`return`.
It supports variables, recursive functions, conditionals, loops,
break/continue, string operations and a math library (`sqrt`, `sin`, `log`,
`pi`, ...). Run `python -m mathprog` for a REPL or
`python -m mathprog file.mp` to execute a program. See
[docs/dil-rehberi.md](docs/dil-rehberi.md) (language guide, Turkish) and
[docs/mimari.md](docs/mimari.md) (architecture, Turkish) for details.
