"""
MathProg komut satırı arayüzü.

Kullanım:
    python -m mathprog                  # etkileşimli kabuk (REPL)
    python -m mathprog dosya.mp         # dosyayı çalıştır
    python -m mathprog -c "yaz 2+2"     # doğrudan kod çalıştır

REPL komutları:
    yardim   : yardım  |  liste : değişkenler  |  temizle : değişkenleri sil
    cikis    : çık
"""

import argparse
import sys

from .errors import MathProgError
from .interpreter import Environment, Interpreter, format_value
from .lexer import Lexer
from .parser import Parser

YARDIM_METNI = """\
MathProg komutları
-----------------
  yardim    Bu yardımı gösterir
  liste     Tanımlı değişkenleri listeler
  temizle   Bütün değişkenleri siler
  cikis     Kabuktan çıkar (Ctrl+D de olur)

Dil anahtar kelimeleri (Türkçe / İngilizce)
------------------------------------------
  yaz / print          ekrana yaz        eger / if         koşul
  oku / input          girdi al          degilse / else    değilse
  fonk / fn            fonksiyon         dongu / while     koşullu döngü
  dondur / return      dön               tekrar / repeat   tekrarlı döngü
  cik / break          döngüyü kır       devam / continue  sonraki adım
  son / end            bloğu kapat       ve, veya, degil   mantık
  dogru / yanlis       boole değerler    acikla / explain  adım adım anlatım

Sembolik matematik (v0.2)
-------------------------
  turev(f)             türev             coz(denklem)      denklem çöz
  integral(f)          integral          sadelestir(f)     sadeleştir
  genislet(f)          genişlet          carpanla(f)       çarpanlara ayır
  limit(f, x, a)       limit             seri(f, x, a, n)  Taylor serisi
  yerineKoy(f, x, d)   değer koy         sayisal(f)        sayısal değer
  guzel(f)             2D gösterim       latex(f)          LaTeX çıktısı
  kesir(a, b)          kesin kesir       sembol(ad)        sembol oluştur

  Çarpmasız yazım: 2x + 3 = 7    İfade çağrısı: f = turev(x^2) sonra f(3)

Matrisler ve çizim (v0.3)
--------------------------
  matris(1, 2; 3, 4)   matris (; satır)  det/ters/transpoze  determinant, ters
  A(1, 2)              1 tabanlı indeks  mertebe/iz          mertebe, iz
  sistemCoz(A, b)      Ax = b çöz        aralik(a, b, n)     linspace
  birimMatris(n)       birim matris      sifir/birlerMatris  sıfır/birler
  ciz(f, bas, bit)     ekrana çizgi      cizNokta(X, Y)      serpme
  cubuk(d)             sütun grafiği     cizKaydet(...)      SVG kaydet

  İngilizce: matrix, eye, zeros, inv, linsolve, plot, scatter, bar, savefig

MATLAB + Wolfram (v0.4)
-----------------------
  1:5, 1:2:9           kolon operatörü     .* ./ .^   eleman bazlı
  toplam/ortalama      toplam, ortalama    sirala     artan sıralama
  icCarpim/disCarpim   iç/dış çarpım       norm       Öklid normu
  kismiTurev(f, x)     D[f, x]             turev(f, x, n)  n. türev
  gradyan(f)           gradyan             kokBul(f, x0)   sayısal kök
  sayisalIntegral(f,a,b) Simpson integral  toplam(f,i,a,b) seri toplamı
  dcoz(turev(y)=f, y)  diferansiyel denklem   carpim(f,i,a,b)  çarpım
  ebob/ekok/asalMi     sayı kuramı         asalCarpanlar    çarpanlara ayır
  binom/faktoriyel     kombinasyon         ozdeger    özdeğerler (3×3'e kadar)

Birim cebri, teoremler, analiz (v0.5)
------------------------------------
  120 km / 1.5 sa      -> 80 km/sa    donustur(d, "m/s")   birim dönüşümü
  teorem("pisagor", "a", 3, "b", 4)  -> c = 5   teoremListesi()   formüller
  limit(f, x, a, "sag")  tek taraflı  taylor(sin(x), x, 0, 5)  Taylor
  laplace(t^2, t, s)     Laplace      coz(x^3 + ...) = 0   3. derece (Cardano)
  dcoz(turev(turev(y)) + y = 0, y)   2. mertebe diferansiyel denklem
  gamma/lambertW/fib     özel fonksiyonlar   asallar/carpanlar/usMod
  histogram(v)           ekranda       yuzeyKaydet(f, ...)   3B yüzey SVG
  enKucukKareler/korelasyon/interpolasyon   regresyon + interpolasyon

Örnek:  acikla coz(2x + 3 = 7)   adım adım çözümü gösterir
"""


def execute(source, filename="<kod>", input_fn=None, output_fn=None):
    """Kaynak kodu derleyip çalıştırır; hata olursa MathProgError fırlatır.

    Testlerde ve REPL'de ortak kullanılan çekirdek işlevdir.
    """
    lexer = Lexer(source, filename)
    tokens = lexer.tokenize()
    program = Parser(tokens).parse()
    interp = Interpreter(input_fn=input_fn, output_fn=output_fn)
    interp.run(program)
    return interp


def run_source(source, filename="<kod>", input_fn=None, output_fn=None):
    """execute gibi, ama hataları yakalayıp çıkış kodu döndürür."""
    try:
        execute(source, filename, input_fn=input_fn, output_fn=output_fn)
        return 0
    except MathProgError as e:
        print(str(e), file=sys.stderr)
        return 1


def repl():
    """Etkileşimli kabuk: değişkenler kalıcıdır, bloklar çok satırlı yazılabilir."""
    print(f"MathProg {__import__('mathprog').__version__} — matematik programlama dili")
    print("Yardım için 'yardim', çıkmak için 'cikis' yazın.\n")

    interp = Interpreter(etkilesimli=True)
    buffer = []

    while True:
        try:
            satir = input("... " if buffer else ">>> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        # Tek satırlık kabuk komutları (yalnızca boş tampondayken)
        if not buffer:
            komut = satir.strip().lower()
            if komut in ("cikis", "quit", "exit"):
                break
            if komut in ("yardim", "help", "?"):
                print(YARDIM_METNI)
                continue
            if komut in ("liste", "vars"):
                if not interp.globals.vars:
                    print("(tanımlı değişken yok)")
                for ad, deger in interp.globals.vars.items():
                    print(f"  {ad} = {format_value(deger)}")
                continue
            if komut in ("temizle", "clear"):
                interp.globals = Environment()
                print("(değişkenler temizlendi)")
                continue
            if komut == "":
                continue

        buffer.append(satir)
        kaynak = "\n".join(buffer)

        # 1) Çözümleme aşaması — kod henüz tamamlanmamış olabilir (REPL)
        try:
            tokens = Lexer(kaynak).tokenize()
            program = Parser(tokens).parse()
        except MathProgError as e:
            if e.incomplete:
                continue          # kullanıcı yazmaya devam etsin
            print(str(e), file=sys.stderr)
            buffer = []
            continue

        # 2) Çalıştırma aşaması — hatalar kalıcı ortamı bozmaz
        try:
            interp.run(program)
        except MathProgError as e:
            print(str(e), file=sys.stderr)
        buffer = []


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="mathprog",
        description="MathProg — matematik programlama dili",
    )
    ap.add_argument("dosya", nargs="?", help="çalıştırılacak .mp dosyası")
    ap.add_argument("-c", "--kod", help="doğrudan çalıştırılacak MathProg kodu")
    ap.add_argument("--studio", nargs="?", const="8787", default=None, metavar="PORT",
                    help="MathProg Studio'yu başlat (varsayılan port: 8787)")
    ap.add_argument("--surum", action="store_true", help="sürümü yazdır")
    args = ap.parse_args(argv)

    if args.surum:
        import mathprog
        print(f"MathProg {mathprog.__version__}")
        return 0

    if args.studio is not None:
        from .studio import serve
        return serve(int(args.studio))

    if args.kod is not None and args.dosya:
        print("Hata: hem dosya hem -c verilemez", file=sys.stderr)
        return 2

    if args.kod is not None:
        return run_source(args.kod, filename="<-c>")

    if args.dosya:
        try:
            with open(args.dosya, encoding="utf-8") as f:
                kaynak = f.read()
        except OSError as e:
            print(f"Hata: dosya okunamadı: {e}", file=sys.stderr)
            return 2
        return run_source(kaynak, filename=args.dosya)

    repl()
    return 0


if __name__ == "__main__":
    sys.exit(main())
