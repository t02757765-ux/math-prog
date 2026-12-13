"""v0.3 dil entegrasyonu testleri: matrisler ve çizim (TR + EN anahtarlar)."""

import os
import tempfile
import unittest

from mathprog.cli import execute
from mathprog.errors import EvalError


def calistir(kaynak, girdiler=None):
    """Kodu çalıştırır, çıktı satırlarını liste olarak döndürür."""
    ciktilar = []
    girdiler = iter(girdiler or [])

    def out(metin, end="\n"):
        ciktilar.append(metin + end)

    execute(kaynak, input_fn=lambda _p="": next(girdiler), output_fn=out)
    return "".join(ciktilar).splitlines()


class TestMatrisDili(unittest.TestCase):
    def test_matris_sozdizimi(self):
        cikti = calistir("A = matris(1, 2; 3, 4)\nyaz A")
        self.assertEqual(cikti, ["[1  2]", "[3  4]"])

    def test_tek_satir_ve_sutun(self):
        self.assertEqual(calistir("yaz matris(1, 2, 3)"), ["[1  2  3]"])
        self.assertEqual(calistir("yaz matris(1; 2; 3)"),
                         ["[1]", "[2]", "[3]"])

    def test_det_ve_indeks(self):
        cikti = calistir("A = matris(1, 2; 3, 4)\nyaz det(A)\nyaz A(2, 1)")
        self.assertEqual(cikti, ["-2", "3"])

    def test_indeks_atama(self):
        cikti = calistir("A = matris(1, 2; 3, 4)\nA(1, 1) = 9\nyaz A(1, 1)")
        self.assertEqual(cikti, ["9"])

    def test_matris_islemleri(self):
        cikti = calistir(
            "A = matris(1, 2; 3, 4)\n"
            "B = matris(2, 0; 1, 2)\n"
            "yaz A * B\n"
            "yaz A + B")
        self.assertEqual(cikti, ["[ 4   4]", "[10   8]", "[3  2]", "[4  6]"])

    def test_skaler_carpim(self):
        cikti = calistir("yaz 2 * matris(1, 2)")
        self.assertEqual(cikti, ["[2  4]"])

    def test_kuvvet(self):
        self.assertEqual(calistir("yaz matris(1, 1; 0, 1) ^ 3"),
                         ["[1  3]", "[0  1]"])

    def test_ters_kesirli(self):
        cikti = calistir("yaz ters(matris(2, 1; 1, 3))")
        self.assertEqual(cikti, ["[ 3/5  -1/5]", "[-1/5   2/5]"])

    def test_sistem_coz(self):
        cikti = calistir("yaz sistemCoz(matris(2, 1; 1, 3), matris(5; 10))")
        self.assertEqual(cikti, ["[1]", "[3]"])

    def test_transpoze_iz_mertebe(self):
        cikti = calistir(
            "A = matris(1, 2; 2, 4)\n"
            "yaz transpoze(A)\nyaz iz(A)\nyaz mertebe(A)")
        self.assertEqual(cikti, ["[1  2]", "[2  4]", "5", "1"])

    def test_boyutlar(self):
        cikti = calistir("A = matris(1, 2, 3; 4, 5, 6)\nyaz satirlar(A)\nyaz sutunlar(A)")
        self.assertEqual(cikti, ["2", "3"])

    def test_ureticiler(self):
        cikti = calistir("yaz birimMatris(2)\nyaz sifirMatris(1, 2)\nyaz birlerMatris(1, 3)")
        self.assertEqual(cikti, ["[1  0]", "[0  1]", "[0  0]", "[1  1  1]"])

    def test_aralik(self):
        self.assertEqual(calistir("yaz aralik(0, 1, 3)"), ["[  0  0.5    1]"])

    def test_ingilizce_esanlamlar(self):
        cikti = calistir(
            "A = matrix(1, 2; 3, 4)\n"
            "yaz det(A)\nyaz transpose(A)\nyaz inv(A)\n"
            "yaz rows(A)\nyaz cols(A)\n"
            "yaz eye(2)\nyaz linspace(0, 1, 3)")
        self.assertEqual(cikti, [
            "-2", "[1  3]", "[2  4]",
            "[  -2     1]", "[ 3/2  -1/2]",
            "2", "2",
            "[1  0]", "[0  1]",
            "[  0  0.5    1]"])

    def test_kesir_elemanlar(self):
        cikti = calistir("A = matris(kesir(1,2), 0; 0, 1)\nyaz det(A)")
        self.assertEqual(cikti, ["1/2"])

    def test_matris_esitlik(self):
        cikti = calistir("yaz matris(1) == matris(1)\nyaz matris(1) == matris(2)")
        self.assertEqual(cikti, ["doğru", "yanlış"])


class TestMatrisHatalari(unittest.TestCase):
    def test_uyumsuz_carpim(self):
        with self.assertRaises(EvalError):
            calistir("yaz matris(1, 2, 3) * matris(1, 2)")

    def test_indeks_sinir(self):
        with self.assertRaises(EvalError):
            calistir("yaz matris(1, 2)(1, 5)")

    def test_sifir_tabanli_indeks(self):
        with self.assertRaises(EvalError):
            calistir("yaz matris(1, 2)(0, 1)")

    def test_eleman_metin(self):
        with self.assertRaises(EvalError):
            calistir("A = matris(1, 2)\nA(1, 1) = \"a\"")

    def test_kare_olmayan_det(self):
        with self.assertRaises(EvalError):
            calistir("yaz det(matris(1, 2))")

    def test_singuler_ters(self):
        with self.assertRaises(EvalError):
            calistir("yaz ters(matris(1, 2; 2, 4))")

    def test_matris_metin_eleman(self):
        with self.assertRaises(EvalError):
            calistir("yaz matris(1, \"a\")")


class TestCizimDili(unittest.TestCase):
    def test_ciz_temel(self):
        cikti = "\n".join(calistir("ciz(x^2, -2, 2, \"y = x^2\")"))
        self.assertIn("y = x^2", cikti)      # başlık
        self.assertIn("#", cikti)            # eğri
        self.assertIn("-2", cikti)           # eksen etiketi

    def test_ciz_basliksiz(self):
        cikti = "\n".join(calistir("ciz(x, 0, 1)"))
        self.assertIn("#", cikti)

    def test_ciz_ingilizce(self):
        cikti = "\n".join(calistir("plot(x^2, -1, 1)"))
        self.assertIn("#", cikti)

    def test_ciz_kesinti(self):
        # sin(x)/x, x=0'da tanımsız — program DURMAMALI, kesinti çizilmeli
        cikti = "\n".join(calistir("ciz(sin(x)/x, -4, 4)"))
        self.assertIn("#", cikti)

    def test_ciz_fonksiyon(self):
        cikti = "\n".join(calistir(
            "fonk kare(x) = x ^ 2\nciz(kare, -1, 1)"))
        self.assertIn("#", cikti)

    def test_ciz_sembolik(self):
        cikti = "\n".join(calistir(
            "f = turev(x^3)\nciz(f, -2, 2, \"turev\")"))
        self.assertIn("turev", cikti)

    def test_ciz_degisken_t(self):
        cikti = "\n".join(calistir("ciz(t + 1, 0, 2)"))
        self.assertIn("#", cikti)

    def test_ciz_nokta(self):
        cikti = "\n".join(calistir(
            "cizNokta(matris(1, 2, 3), matris(1, 4, 9), \"serpme\")"))
        self.assertIn("serpme", cikti)
        self.assertIn("*", cikti)

    def test_cubuk(self):
        cikti = "\n".join(calistir("cubuk(matris(3, 7, 5))"))
        self.assertIn("#", cikti)

    def test_ciz_kaydet(self):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "g.svg")
            cikti = calistir(f'yaz cizKaydet(x^2, -2, 2, "{yol}", "kare")')
            self.assertEqual(cikti, [yol])
            with open(yol, encoding="utf-8") as f:
                svg = f.read()
            self.assertIn("<svg", svg)
            self.assertIn("polyline", svg)
            self.assertIn("kare", svg)

    def test_savefig_ingilizce(self):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "g.svg")
            calistir(f'yaz savefig(x, 0, 1, "{yol}")')
            self.assertTrue(os.path.exists(yol))

    def test_ciz_yanlis_aralik(self):
        with self.assertRaises(EvalError):
            calistir("ciz(x, 5, 1)")

    def test_ciz_iki_degisken(self):
        with self.assertRaises(EvalError):
            calistir("ciz(x + y, 0, 1)")

    def test_ciz_nokta_uzunluk(self):
        with self.assertRaises(EvalError):
            calistir("cizNokta(matris(1, 2), matris(1))")


if __name__ == "__main__":
    unittest.main()
