"""v0.4 dil testleri: MATLAB (kolon, eleman bazlı) + Wolfram (dcoz, kokBul ...)"""

import math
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


class TestKolon(unittest.TestCase):
    """MATLAB kolon operatörü — en sevilen operatörlerden biri."""

    def test_basit(self):
        self.assertEqual(calistir("yaz 1:5"), ["[1  2  3  4  5]"])

    def test_adimli(self):
        self.assertEqual(calistir("yaz 1:2:9"), ["[1  3  5  7  9]"])

    def test_negatif_adim(self):
        self.assertEqual(calistir("yaz 5:-2:1"), ["[5  3  1]"])

    def test_ondalik(self):
        self.assertEqual(calistir("yaz 0.5:2.5"), ["[0.5  1.5  2.5]"])

    def test_degiskende(self):
        self.assertEqual(calistir("A = 1:3\nyaz A(2)"), ["2"])

    def test_ingilizce_cagri(self):
        self.assertEqual(calistir("yaz colon(1, 3)"), ["[1  2  3]"])

    def test_bos_aralik(self):
        with self.assertRaises(EvalError):
            calistir("yaz 5:1")

    def test_sifir_adim(self):
        with self.assertRaises(EvalError):
            calistir("yaz 1:0:5")


class TestElemanBazli(unittest.TestCase):
    """MATLAB .operatör ailesi: .* ./ .^"""

    def test_carpim(self):
        self.assertEqual(
            calistir("yaz matris(1, 2; 3, 4) .* matris(2, 2; 2, 2)"),
            ["[2  4]", "[6  8]"])

    def test_bolme(self):
        self.assertEqual(calistir("yaz matris(4, 8) ./ 2"), ["[2  4]"])

    def test_us(self):
        self.assertEqual(calistir("yaz matris(2, 3) .^ 2"), ["[4  9]"])

    def test_skaler_sola(self):
        # 2 ./ A = A'nın her elemanına 2 bölü (sıra önemli!)
        self.assertEqual(calistir("yaz 2 ./ matris(1, 4)"), ["[  2  0.5]"])
        self.assertEqual(calistir("yaz 2 .^ matris(3, 0)"), ["[8  1]"])

    def test_sayilarda_normal(self):
        self.assertEqual(calistir("yaz 2 .* 3"), ["6"])
        self.assertEqual(calistir("yaz 2 .^ 10"), ["1024"])

    def test_uyumsuz(self):
        with self.assertRaises(EvalError):
            calistir("yaz matris(1, 2) .* matris(1, 2, 3)")

    def test_sifira_bolme(self):
        with self.assertRaises(EvalError):
            calistir("yaz matris(1, 2) ./ matris(1, 0)")


class TestMatrisIstatistik(unittest.TestCase):
    """MATLAB sum/mean/median/sort/dot/cross/norm/diag ailesi."""

    def test_toplam_matris(self):
        self.assertEqual(calistir("yaz toplam(matris(1, 2, 3))"), ["6"])

    def test_ortalama_ortanca(self):
        self.assertEqual(
            calistir("yaz ortalama(matris(1, 2, 3))\nyaz ortanca(matris(4, 1, 3))"),
            ["2", "3"])

    def test_ortanca_cift(self):
        self.assertEqual(calistir("yaz ortanca(matris(1, 2))"), ["1.5"])

    def test_sirala(self):
        self.assertEqual(calistir("yaz sirala(matris(3, 1, 2))"),
                         ["[1  2  3]"])

    def test_min_max_matris(self):
        self.assertEqual(
            calistir("yaz min(matris(3, 1, 2))\nyaz max(matris(3, 1, 2))"),
            ["1", "3"])

    def test_ic_carpim(self):
        self.assertEqual(
            calistir("yaz icCarpim(matris(1, 2, 3), matris(4, 5, 6))"), ["32"])

    def test_dis_carpim(self):
        self.assertEqual(
            calistir("yaz disCarpim(matris(1, 0, 0), matris(0, 1, 0))"),
            ["[0  0  1]"])

    def test_norm(self):
        self.assertEqual(calistir("yaz norm(matris(3, 4))"), ["5"])

    def test_diyagonal(self):
        self.assertEqual(
            calistir("yaz diyagonal(matris(1, 2; 3, 4))"), ["[1  4]"])
        self.assertEqual(
            calistir("yaz diyagonal(matris(7, 8))"), ["[7  0]", "[0  8]"])

    def test_ingilizce(self):
        self.assertEqual(
            calistir("yaz sum(matris(1, 2))\nyaz mean(matris(2, 4))\nyaz sort(matris(2, 1))"),
            ["3", "3", "[1  2]"])


class TestSayiKurami(unittest.TestCase):
    """Wolfram GCD, LCM, PrimeQ, FactorInteger, Binomial, Factorial."""

    def test_ebob_ekok(self):
        self.assertEqual(calistir("yaz ebob(12, 18)\nyaz ekok(4, 6)"),
                         ["6", "12"])

    def test_asal(self):
        self.assertEqual(calistir("yaz asalMi(7)\nyaz asalMi(9)\nyaz asalMi(2)"),
                         ["doğru", "yanlış", "doğru"])

    def test_asal_carpanlar(self):
        self.assertEqual(calistir("yaz asalCarpanlar(360)"),
                         ["360 = 2^3 * 3^2 * 5"])

    def test_binom_faktoriyel(self):
        self.assertEqual(calistir("yaz binom(10, 3)\nyaz faktoriyel(5)"),
                         ["120", "120"])

    def test_ingilizce(self):
        self.assertEqual(calistir("yaz gcd(8, 12)\nyaz primeq(11)\nyaz factorial(4)"),
                         ["4", "doğru", "24"])


class TestWolframSembolik(unittest.TestCase):
    """D[f,x], Gradient, FindRoot, NIntegrate, Sum, DSolve."""

    def test_kismi_turev(self):
        self.assertEqual(calistir("yaz kismiTurev(x^2 * y, x)"), ["2*x*y"])
        self.assertEqual(calistir("yaz partial(x^2 * y, y)"), ["x^2"])

    def test_turev_sira(self):
        self.assertEqual(calistir("yaz turev(x^5, x, 2)"), ["20*x^3"])

    def test_zincir_kurali_regresyon(self):
        # sembolik motorda carp(a, b, iz) yanlışlıkla iç türevi yutuyordu
        self.assertEqual(calistir("yaz turev(sin(x)^2)"), ["2*cos(x)*sin(x)"])
        self.assertEqual(calistir("yaz kismiTurev(x^2, y)"), ["0"])

    def test_gradyan(self):
        self.assertEqual(calistir("yaz gradyan(x^2 + 2*y)"),
                         ["gradyan = 2*x, 2"])

    def test_kok_bul(self):
        cikti = calistir("yaz kokBul(cos(x) - x, 1)")
        self.assertAlmostEqual(float(cikti[0]), 0.7390851332, places=8)

    def test_kok_bul_polinom(self):
        cikti = calistir("yaz kokBul(x^2 - 2, 1)")
        self.assertAlmostEqual(float(cikti[0]), math.sqrt(2), places=8)

    def test_sayisal_integral(self):
        self.assertEqual(calistir("yaz sayisalIntegral(x^2, 0, 3)"), ["9"])

    def test_sayisal_integral_duz(self):
        cikti = calistir("yaz sayisalIntegral(sin(x), 0, pi)")
        self.assertAlmostEqual(float(cikti[0]), 2.0, places=6)

    def test_nintegrate_ingilizce(self):
        self.assertEqual(calistir("yaz nintegrate(x, 0, 4)"), ["8"])

    def test_seri_toplam(self):
        self.assertEqual(calistir("yaz toplam(i^2, i, 1, 10)"), ["385"])
        self.assertEqual(calistir("yaz toplam(i, i, 1, 100)"), ["5050"])

    def test_seri_carpim(self):
        self.assertEqual(calistir("yaz carpim(i, i, 1, 5)"), ["120"])

    def test_bos_seri(self):
        self.assertEqual(calistir("yaz toplam(i, i, 5, 1)"), ["0"])
        self.assertEqual(calistir("yaz carpim(i, i, 5, 1)"), ["1"])

    def test_dcoz_basit(self):
        self.assertEqual(calistir("yaz dcoz(turev(y) = x^2, y)"),
                         ["y = x^3/3 + C"])

    def test_dcoz_sabit(self):
        self.assertEqual(calistir("yaz dcoz(turev(y) = 3, y)"),
                         ["y = C + 3*x"])

    def test_dcoz_ayrisir(self):
        # y' = 2xy  ->  y = C·e^(x²)
        self.assertEqual(calistir("yaz dcoz(turev(y) = 2*x*y, y)"),
                         ["y = C*e^x^2"])

    def test_dcoz_ingilizce(self):
        self.assertEqual(calistir("yaz dsolve(turev(y) = x, y)"),
                         ["y = x^2/2 + C"])

    def test_dcoz_zincir(self):
        # y' = sin(x) → y = -cos(x) + C
        self.assertEqual(calistir("yaz dcoz(turev(y) = sin(x), y)"),
                         ["y = -cos(x) + C"])


class TestV04Hatalar(unittest.TestCase):
    def test_dcoz_yanlis_bicim(self):
        with self.assertRaises(EvalError):
            calistir("yaz dcoz(y = x, y)")

    def test_dcoz_desteklenmeyen(self):
        with self.assertRaises(EvalError):
            calistir("yaz dcoz(turev(y) = y^2 + x, y)")

    def test_kok_bul_yakinsamama(self):
        with self.assertRaises(EvalError):
            calistir("yaz kokBul(1, 0)")   # türev sıfır

    def test_gradyan_degisken_yok(self):
        with self.assertRaises(EvalError):
            calistir("yaz gradyan(5)")

    def test_ozdeger_buyuk(self):
        with self.assertRaises(EvalError):
            calistir("yaz ozdeger(sifirMatris(4, 4))")   # 4×4 henüz yok

    def test_ozdeger_karmaşık(self):
        with self.assertRaises(EvalError):
            calistir("yaz ozdeger(matris(0, -1; 1, 0))")

    def test_asal_carpanlar_kucuk(self):
        with self.assertRaises(EvalError):
            calistir("yaz asalCarpanlar(1)")

    def test_seri_tam_sayi_degil(self):
        with self.assertRaises(EvalError):
            calistir("yaz toplam(i, i, 1, 2.5)")


if __name__ == "__main__":
    unittest.main()
