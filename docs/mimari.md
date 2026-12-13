# MathProg Mimari Notları

Bu belge, MathProg yorumlayıcısının iç yapısını ve bir kaynak kodun
tokenlere, oradan AST'ye, oradan sonuçlara dönüş yolunu anlatır.

## Hattın geneli (pipeline)

```
Kaynak kod (metin)
    │
    ▼  lexer.py        — her karakter taranır
Token listesi
    │
    ▼  parser.py       — özyinelemeli iniş (recursive descent)
AST (sözdizimi ağacı)
    │
    ▼  interpreter.py  — ağaç yürüme (tree walking)
Çıktı / yan etkiler
```

Her aşama bir sonrakinin girdisini üretir; aralarındaki tek ortak dil
`tokens.py` (token türleri) ve `ast_nodes.py` (AST düğümleri) modülleridir.
Bu ayrım sayesinde örneğin parser'ı değiştirirken lexer'a dokunmak gerekmez.

## 1. Aşama: Lexer (`lexer.py`)

Lexer (tokenleştirici), metni anlamlı parçalara böler. Regex kullanmaz;
imleçle (pos, line, col) tek tek karakter tarar. Böylece her hatada
tam satır/sütun bilgisi verilebilir.

Örnek — `yaz 2 + 3.5` taranınca:

| Token | Tür | Değer |
|-------|-----|-------|
| 1 | PRINT | `yaz` |
| 2 | NUMBER | `2` |
| 3 | PLUS | `+` |
| 4 | NUMBER | `3.5` |
| 5 | NEWLINE | |
| 6 | EOF | |

Dikkat çeken ayrıntılar:

- `42` tam sayı, `3.14` float olarak saklanır (büyük tam sayılar bozulmaz).
- `==` ile `=` iki farklı tokendir; `!=`, `<=`, `>=` çift karakterlidir.
- Anahtar kelimeler tam eşleşmedir: `yazdir` bir tanımlayıcıdır, `yaz` değil.
- Hem Türkçe hem İngilizce anahtar kelimeler `tokens.py` içindeki
  `KEYWORDS` tablosuyla aynı token türüne bağlanır.

## 2. Aşama: Parser (`parser.py`)

Parser, token listesini AST'ye dönüştürür. Yöntem: **özyinelemeli iniş** —
her sözdizimi kuralı bir yöntemdir (`parse_additive`, `parse_power` ...).
İfade kuralları bir "öncelik merdiveni" izler: alta inildikçe öncelik artar.

```
ifade        := mantik                (en düşük öncelik)
mantik       := karsilastirma (("ve"|"veya") karsilastirma)*
karsilastirma:= toplama (karşılaştırma_op toplama)?
toplama      := carpma (("+"|"-") carpma)*
carpma       := isaret (("*"|"/"|"%") isaret)*
isaret       := ("-"|"+") isaret | us
us           := birincil ("^" isaret)?   (sağa bağlı)
birincil     := sayı | metin | değişken | çağrı | ( ifade )   (en yüksek)
```

`yaz 2 + 3 * 4` için üretilen AST:

```
Print
└── Binary(+)
    ├── Number(2)
    └── Binary(*)
        ├── Number(3)
        └── Number(4)
```

Bloklar `son` tokeniyle kapatılır; `eger ... degilse ... son` zinciri
iç içe `If` düğümleri olarak saklanır. Karşılaştırmalar bilinçli olarak
zincirlenemez (`1 < 2 < 3` hata verir) — bu, klasik bir tuzak dilidir.

REPL için önemli ayrıntı: hatanın oluştuğu token EOF ise hata
`incomplete=True` ile işaretlenir; kabuk böylece "kullanıcı yazmayı
bitirmedi" der ve `...` ile devamını bekler.

## 3. Aşama: Interpreter (`interpreter.py`)

Yorumlayıcı AST'yi dolaşarak çalıştırır (derleyici/bytecode yok — ağaç
yürüme en anlaşılır yöntemdir).

- **Environment**: iç içe değişken tabloları. Fonksiyon çağrısı, tanım
  ortamının (closure) çocuğu yeni bir kapsam açar.
- **Kontrol akışı**: `cik`, `devam`, `dondur` özel istisnalarla
  (BreakSignal, ContinueSignal, ReturnSignal) uygulanır; döngüler ve
  fonksiyon çağrıları bunları yakalar. Üst düzeyde yakalanırlarsa
  anlaşılır bir hataya çevrilirler.
- **Builtin / Function**: yerleşik ve kullanıcı fonksiyonları aynı
  çağrı mekanizmasından geçer; argüman sayısı ve tipleri denetlenir.
- **Tip kuralları**: `+` sayı+sayı veya metin+metin; bool sayısal
  işlemlerde kullanılamaz; `==` bool ile sayıyı birbirine eşit saymaz.

`execute()` (cli.py) hattın tamamını çalıştırıp kalıcı bir `Interpreter`
nesnesi döndürür — REPL böylece aynı ortamda devam eder.

## 4. Katmanlar arası veri akışı özeti

```
mathprog/
├── errors.py       → LexError, ParseError, EvalError (hepsi MathProgError)
├── tokens.py       → TokenType, Token, KEYWORDS        (1. ve 2. aşama sözleşmesi)
├── lexer.py        → Lexer.tokenize()  → [Token]
├── ast_nodes.py    → Number, Binary, If, FuncDef ...   (2. ve 3. aşama sözleşmesi)
├── parser.py       → Parser.parse()    → Program
├── interpreter.py  → Interpreter.run() → çıktı / yan etki
└── cli.py          → execute(), run_source(), repl(), main()
```

## 5. Yeni özellik ekleme kılavuzu

Yeni bir operatör veya durum eklemek için tipik adımlar:

1. `tokens.py` → yeni TokenType (gerekirse `KEYWORDS` kaydı).
2. `lexer.py` → `_read_operator` veya `_read_identifier` güncellemesi.
3. `ast_nodes.py` → yeni düğüm veri sınıfı.
4. `parser.py` → kuralı üreten yöntem + öncelik merdivenine yerleştirme.
5. `interpreter.py` → `exec_stmt`/`eval_expr` dallarına yeni dal.
6. `tests/` → davranış testi + `docs/dil-rehberi.md` güncelleme.

Örnek uygulama: bir `dongu`-benzeri `dongu sonsuz` bloğu, ya da dizi
türü (token → AST → eval üçlüsü aynı kalıbı izler).

## 6. Test altyapısı

`tests/` klasörü standart kütüphanenin `unittest` modülünü kullanır
(harici bağımlılık yoktur):

```bash
python -m unittest discover -s tests -v
```

- `test_lexer.py` — tokenlaştırma ve lexer hataları
- `test_parser.py` — AST şekli, öncelik kuralları, sözdizimi hataları
- `test_interpreter.py` — çalışma zamanı davranışı, hata mesajları
- `test_examples.py` — örnek dosyaların uçtan uca çalışması + CLI

Testler `execute()` üzerinden sahte girdi/çıktı fonksiyonları kullanır;
gerçek terminal gerekmez.
