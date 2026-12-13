"""v0.2 dil entegrasyonu testleri: sembolik formlar, acikla, kesirler."""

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


class TestSembolikFormlar(unittest.TestCase):
    def test_turev_ve_deger(self):
        cikti = calistir("f = turev(x^3 - 2x)\nyaz f\nyaz f(2)")
        self.assertEqual(cikti, ["3*x^2 - 2", "10"])

    def test_carpisiz_yazim(self):
        # 2x + 3 = 7 -> çarpmasız yazım ve denklem
        self.assertEqual(calistir("yaz coz(2x + 3 = 7)"), ["x = 2"])

    def test_tek_satir_fonk_turev(self):
        cikti = calistir("fonk kare(x) = x ^ 2\ng = turev(kare)\nyaz g(4)")
        self.assertEqual(cikti, ["8"])

    def test_integral(self):
        self.assertEqual(calistir("yaz integral(x^2)"), ["x^3/3"])

    def test_sadelestir_genislet_carpanla(self):
        self.assertEqual(calistir("yaz sadelestir((x^2 - 1)/(x - 1))"), ["x + 1"])
        self.assertEqual(calistir("yaz genislet((x+1)^2)"), ["x^2 + 2*x + 1"])
        self.assertEqual(calistir("yaz carpanla(x^2 - 1)"), ["(x + 1)*(x - 1)"])

    def test_limit_seri(self):
        self.assertEqual(calistir("yaz limit(sin(x)/x, x, 0)"), ["1"])
        self.assertEqual(calistir("yaz seri(exp(x), x, 0, 2)"), ["x^2/2 + x + 1"])

    def test_yerine_koy(self):
        self.assertEqual(calistir("yaz yerineKoy(x^2 + 1, x, 3)"), ["10"])

    def test_latex_ve_sayisal(self):
        self.assertEqual(calistir("yaz latex(turev(x^2))"), ["2 x"])
        self.assertEqual(calistir("yaz yuvarla(sayisal(karekok(2)), 4)"), ["1.4142"])

    def test_zorunlu_sembol(self):
        # x sayısal olarak tanımlı olsa bile turev(x^2) d/dx demektir
        cikti = calistir("x = 5\nyaz turev(x^2)")
        self.assertEqual(cikti, ["2*x"])

    def test_kesin_kesirler(self):
        self.assertEqual(calistir("yaz kesir(1,3) + kesir(1,6)"), ["1/2"])
        self.assertEqual(calistir("yaz kesir(2,4)"), ["1/2"])

    def test_sembol_ile_calisma(self):
        cikti = calistir("y = sembol(\"y\")\nyaz y * y + 1")
        self.assertEqual(cikti, ["y^2 + 1"])


class TestAcikla(unittest.TestCase):
    def test_aritmetik_adimlari(self):
        cikti = calistir("acikla 2 + 3 * 4")
        self.assertEqual(cikti, ["1) 3 * 4 = 12", "2) 2 + 12 = 14", "Sonuç: 14"])

    def test_denklem_adimlari(self):
        cikti = calistir("acikla 2x + 3 = 7")
        self.assertTrue(any("Her iki taraftan 3 çıkarıldı" in s for s in cikti))
        self.assertEqual(cikti[-1], "Sonuç: x = 2")

    def test_turev_adimlari(self):
        cikti = calistir("acikla turev(x^3 - 2x)")
        self.assertTrue(any("kuvvet kuralı" in s for s in cikti))
        self.assertEqual(cikti[-1], "Sonuç: 3*x^2 - 2")

    def test_kesir_sadelestirme_adimlari(self):
        cikti = calistir("acikla (x^2 - 1)/(x - 1)")
        self.assertTrue(any("pay-payda sadeleşti" in s for s in cikti))
        self.assertEqual(cikti[-1], "Sonuç: x + 1")


class TestHatalar(unittest.TestCase):
    def _hata(self, kod):
        with self.assertRaises(EvalError) as cm:
            calistir(kod)
        return cm.exception

    def test_denklem_bagimsiz_kullanilamaz(self):
        e = self._hata("yaz x = 5")
        self.assertIn("coz", e.message)

    def test_sembolik_karsilastirma(self):
        e = self._hata("y = sembol(\"y\")\nyaz y > 1")
        self.assertIn("karşılaştırılamaz", e.message)

    def test_kosul_sembolik_olamaz(self):
        e = self._hata("y = sembol(\"y\")\neger y\n yaz 1\nson")
        self.assertIn("sembolik", e.message)

    def test_acikla_ifade_yok(self):
        from mathprog.errors import MathProgError
        with self.assertRaises(MathProgError):
            calistir("acikla")

    def test_yuksek_derece_denklem(self):
        # v0.5: 3. derece artık çözülüyor (Cardano); sınır 4. derece
        e = self._hata("yaz coz(x^4 + x = 0)")
        self.assertIn("kokBul", e.message)


if __name__ == "__main__":
    unittest.main()
