"""Uçtan uca testler: örnek dosyalar ve CLI davranışı."""

import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout

from mathprog.cli import main, run_source

DEPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORNEKLER = os.path.join(DEPO, "examples")


def dosya_calistir(ad, girdiler=None):
    """Örnek dosyayı çalıştırır, (çıktı, çıkış kodu) döndürür."""
    with open(os.path.join(ORNEKLER, ad), encoding="utf-8") as f:
        kaynak = f.read()
    cikti = io.StringIO()
    girdiler = iter(girdiler or [])
    with redirect_stdout(cikti):
        kod = run_source(kaynak, filename=ad,
                         input_fn=lambda _p="": next(girdiler),
                         output_fn=lambda m, end="\n": print(m, end=end))
    return cikti.getvalue(), kod


class TestOrnekDosyalar(unittest.TestCase):
    def test_merhaba(self):
        cikti, kod = dosya_calistir("merhaba.mp")
        self.assertEqual(kod, 0)
        self.assertIn("Merhaba, Dünya!", cikti)
        self.assertIn("6 x 7 = 42", cikti)

    def test_fonksiyonlar(self):
        cikti, kod = dosya_calistir("fonksiyonlar.mp")
        self.assertEqual(kod, 0)
        self.assertIn("5! = 120", cikti)
        self.assertIn("10! = 3628800", cikti)

    def test_kosullar(self):
        cikti, kod = dosya_calistir("kosullar.mp")
        self.assertEqual(kod, 0)
        self.assertIn("-7 negatiftir", cikti)

    def test_donguler(self):
        cikti, kod = dosya_calistir("donguler.mp")
        self.assertEqual(kod, 0)
        self.assertIn("1..100 toplamı = 5050", cikti)
        self.assertIn("10 çift", cikti)

    def test_fibonacci(self):
        cikti, kod = dosya_calistir("fibonacci.mp")
        self.assertEqual(kod, 0)
        # İki yöntem de aynı seriyi üretmeli
        self.assertEqual(cikti.count("377"), 2)

    def test_etkilesimli(self):
        cikti, kod = dosya_calistir("etkilesimli.mp", girdiler=["Ali", "9"])
        self.assertEqual(kod, 0)
        self.assertIn("Merhaba, Ali!", cikti)
        self.assertIn("81", cikti)

    def test_sembolik(self):
        cikti, kod = dosya_calistir("sembolik.mp")
        self.assertEqual(kod, 0)
        self.assertIn("f'(x) = 3*x^2 - 2", cikti)
        self.assertIn("kare'(5) = 13", cikti)
        self.assertIn("kesir: 1/2", cikti)

    def test_coz(self):
        cikti, kod = dosya_calistir("coz.mp")
        self.assertEqual(kod, 0)
        self.assertIn("2x + 3 = 7  -> x = 2", cikti)
        self.assertIn("Her iki taraftan 3 çıkarıldı", cikti)

    def test_acikla(self):
        cikti, kod = dosya_calistir("acikla.mp")
        self.assertEqual(kod, 0)
        self.assertIn("3 * 4 = 12", cikti)
        self.assertIn("Sonuç: 14", cikti)
        self.assertIn("pay-payda sadeleşti", cikti)

    def test_matris(self):
        cikti, kod = dosya_calistir("matris.mp")
        self.assertEqual(kod, 0)
        self.assertIn("[1  2]", cikti)            # matris gösterimi
        self.assertIn("det(A) = -2", cikti)
        self.assertIn("A(2, 1) = 3", cikti)       # 1 tabanlı indeks
        self.assertIn("3/5", cikti)               # kesin kesirli ters
        self.assertIn("[1]", cikti)               # sistemCoz sonucu

    def test_cizim(self):
        cikti, kod = dosya_calistir("cizim.mp")
        self.assertEqual(kod, 0)
        self.assertIn("y = x^2", cikti)           # başlık
        self.assertIn("#", cikti)                 # eğri
        self.assertIn("*", cikti)                 # serpme
        self.assertIn("grafik.svg", cikti)        # savefig yolu

    def test_ileri(self):
        cikti, kod = dosya_calistir("ileri.mp")
        self.assertEqual(kod, 0)
        self.assertIn("[1  2  3  4  5]", cikti)   # kolon
        self.assertIn("[ 9  16]", cikti)          # eleman bazlı
        self.assertIn("360 = 2^3 * 3^2 * 5", cikti)
        self.assertIn("[4  2]", cikti)            # özdeğerler

    def test_dcoz(self):
        cikti, kod = dosya_calistir("dcoz.mp")
        self.assertEqual(kod, 0)
        self.assertIn("gradyan = 2*x, 2", cikti)
        self.assertIn("y = x^3/3 + C", cikti)     # DSolve
        self.assertIn("y = C*e^x^2", cikti)       # ayrışabilir Dİ
        self.assertIn("385", cikti)               # Sum

    def test_birimler(self):
        cikti, kod = dosya_calistir("birimler.mp")
        self.assertEqual(kod, 0)
        self.assertIn("80 km/sa", cikti)          # 120 km / 1.5 sa
        self.assertIn("5.5 kg", cikti)            # 5 kg + 500 gram

    def test_teoremler(self):
        cikti, kod = dosya_calistir("teoremler.mp")
        self.assertEqual(kod, 0)
        self.assertIn("c = 5", cikti)             # pisagor
        self.assertIn("direnc = 6", cikti)        # ohm

    def test_ileri2(self):
        cikti, kod = dosya_calistir("ileri2.mp")
        self.assertEqual(kod, 0)
        self.assertTrue(os.path.exists("yuzey.svg"))
        os.remove("yuzey.svg")
        birlesik = cikti if isinstance(cikti, str) else " ".join(cikti)
        self.assertIn("x = 1, 2, 3", birlesik)    # Cardano/kübik
        self.assertIn("C1*cos(x) + C2*sin(x)", birlesik)  # 2. mertebe


class TestCLI(unittest.TestCase):
    def test_c_flag(self):
        cikti = io.StringIO()
        with redirect_stdout(cikti):
            kod = main(["-c", "yaz 2+2"])
        self.assertEqual(kod, 0)
        self.assertEqual(cikti.getvalue().strip(), "4")

    def test_hatali_kod_cikis_kodu(self):
        hata = io.StringIO()
        with redirect_stderr(hata):
            kod = main(["-c", "yaz 1/0"])
        self.assertEqual(kod, 1)
        self.assertIn("Hata", hata.getvalue())

    def test_olmayan_dosya(self):
        hata = io.StringIO()
        with redirect_stderr(hata):
            kod = main(["olmayan_dosya.mp"])
        self.assertEqual(kod, 2)

    def test_surum(self):
        cikti = io.StringIO()
        with redirect_stdout(cikti):
            kod = main(["--surum"])
        self.assertEqual(kod, 0)
        self.assertIn("MathProg", cikti.getvalue())


if __name__ == "__main__":
    unittest.main()
