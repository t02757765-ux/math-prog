"""Sembolik motor (sembolik.py) birim testleri."""

import unittest
from fractions import Fraction

from mathprog.sembolik import (
    Denklem, Sabit, Sembol,
    bolme, carpanla, coz, genislet, integral, limit_al, metin,
    neg, sadelestir, seri_ac, topla, turev, us_al, carp,
    fonk_kur, latex_metni, guzel_metin, yerine_koy,
)

x = Sembol("x")


def m(f):
    return metin(f)


class TestKurucular(unittest.TestCase):
    """Akıllı kurucuların otomatik sadeleştirmesi."""

    def test_benzer_terimler(self):
        self.assertEqual(m(topla(carp(Sabit(2), x), carp(Sabit(3), x))), "5*x")
        self.assertEqual(m(topla(x, neg(x))), "0")
        self.assertEqual(m(carp(x, x)), "x^2")
        self.assertEqual(m(carp(x, us_al(x, Sabit(2)))), "x^3")

    def test_kesin_kesirler(self):
        self.assertEqual(m(bolme(Sabit(1), Sabit(3))), "1/3")
        self.assertEqual(m(topla(bolme(Sabit(1), Sabit(3)), bolme(Sabit(1), Sabit(6)))), "1/2")
        self.assertEqual(m(bolme(Sabit(2), Sabit(4))), "1/2")

    def test_us_kurallari(self):
        self.assertEqual(m(us_al(Sabit(2), Sabit(10))), "1024")
        self.assertEqual(m(us_al(Sabit(2), Sabit(-1))), "1/2")
        self.assertEqual(m(us_al(x, Sabit(0))), "1")
        self.assertEqual(m(us_al(x, Sabit(1))), "x")

    def test_kok_sadelestirme(self):
        self.assertEqual(m(fonk_kur("sqrt", [Sabit(9)])), "3")
        self.assertEqual(m(fonk_kur("sqrt", [Sabit(8)])), "2*2^(1/2)")

    def test_bolme_negatif_kuvvet(self):
        self.assertEqual(m(bolme(Sabit(1), x)), "1/x")
        self.assertEqual(m(bolme(x, x)), "1")


class TestTurev(unittest.TestCase):
    def test_polinom(self):
        f = topla(us_al(x, Sabit(3)), neg(carp(Sabit(2), x)))
        self.assertEqual(m(turev(f, "x")), "3*x^2 - 2")

    def test_sabit(self):
        self.assertEqual(m(turev(Sabit(5), "x")), "0")

    def test_zincir_kurali(self):
        d = turev(fonk_kur("sin", [carp(Sabit(2), x)]), "x")
        self.assertEqual(m(d), "2*cos(2*x)")

    def test_kesir(self):
        d = turev(bolme(Sabit(1), x), "x")
        self.assertEqual(m(d), "-1/x^2")

    def test_adimlar(self):
        iz = []
        turev(us_al(x, Sabit(3)), "x", iz)
        self.assertTrue(any("kuvvet kuralı" in a for a in iz))


class TestIntegral(unittest.TestCase):
    def test_polinom(self):
        self.assertEqual(m(integral(us_al(x, Sabit(2)), "x")), "x^3/3")

    def test_toplam(self):
        f = topla(us_al(x, Sabit(3)), neg(carp(Sabit(2), x)))
        self.assertEqual(m(integral(f, "x")), "x^4/4 - x^2")

    def test_trigonometri(self):
        self.assertEqual(m(integral(fonk_kur("sin", [x]), "x")), "-cos(x)")

    def test_adimlar(self):
        iz = []
        integral(us_al(x, Sabit(2)), "x", iz)
        self.assertTrue(any("kuvvet kuralı" in a for a in iz))
        self.assertTrue(any("+ C" in a for a in iz))


class TestCoz(unittest.TestCase):
    def test_lineer(self):
        c = coz(Denklem(topla(carp(Sabit(2), x), Sabit(3)), Sabit(7)))
        self.assertEqual([m(v) for v in c.degerler], ["2"])

    def test_ikinci_derece(self):
        c = coz(Denklem(topla(us_al(x, Sabit(2)), neg(Sabit(4))), Sabit(0)))
        self.assertEqual(sorted(m(v) for v in c.degerler), ["-2", "2"])

    def test_diskriminant_negatif(self):
        c = coz(Denklem(topla(us_al(x, Sabit(2)), Sabit(1)), Sabit(0)))
        self.assertEqual(c.degerler, [])

    def test_kok_ifade(self):
        c = coz(Denklem(us_al(x, Sabit(2)), Sabit(2)))
        self.assertEqual(sorted(m(v) for v in c.degerler),
                         sorted(["2^(1/2)", "-2^(1/2)"]))

    def test_adimlar_turkce(self):
        iz = []
        coz(Denklem(topla(carp(Sabit(2), x), Sabit(3)), Sabit(7)), iz=iz)
        metinler = " ".join(iz)
        self.assertIn("Her iki taraftan 3 çıkarıldı", metinler)
        self.assertIn("bölündü", metinler)


class TestGenisletSadelestir(unittest.TestCase):
    def test_genislet(self):
        g = genislet(carp(topla(x, Sabit(1)), topla(x, Sabit(1))))
        self.assertEqual(m(g), "x^2 + 2*x + 1")

    def test_carpanla(self):
        g = genislet(carp(topla(x, Sabit(1)), topla(x, Sabit(-1))))
        self.assertEqual(m(carpanla(g)), "(x + 1)*(x - 1)")

    def test_kesir_sadelestirme(self):
        k = bolme(topla(us_al(x, Sabit(2)), Sabit(-1)), topla(x, Sabit(-1)))
        self.assertEqual(m(sadelestir(k)), "x + 1")

    def test_yerine_koy(self):
        f = topla(us_al(x, Sabit(2)), Sabit(1))
        self.assertEqual(m(yerine_koy(f, "x", Sabit(3))), "10")


class TestLimitSeri(unittest.TestCase):
    def test_limit_yerine_koyma(self):
        f = topla(us_al(x, Sabit(2)), Sabit(1))
        self.assertEqual(m(limit_al(f, "x", Sabit(2))), "5")

    def test_limit_lhopital(self):
        f = bolme(fonk_kur("sin", [x]), x)
        self.assertEqual(m(limit_al(f, "x", Sabit(0))), "1")

    def test_limit_sonsuz(self):
        f = bolme(topla(carp(Sabit(2), x), Sabit(1)), topla(x, Sabit(3)))
        self.assertEqual(m(limit_al(f, "x", Sembol("sonsuz"))), "2")

    def test_seri(self):
        s = seri_ac(fonk_kur("exp", [x]), x, Sabit(0), Sabit(3))
        self.assertEqual(m(s), "x^3/6 + x^2/2 + x + 1")


class TestGosterim(unittest.TestCase):
    def test_latex(self):
        d = turev(topla(us_al(x, Sabit(3)), neg(carp(Sabit(2), x))), "x")
        self.assertIn("x^{2}", latex_metni(d))

    def test_latex_kesir(self):
        self.assertIn(r"\frac", latex_metni(bolme(Sabit(1), Sabit(3))))

    def test_guzel_kesir(self):
        g = guzel_metin(bolme(Sabit(1), Sabit(3)))
        self.assertIn("─", g)

    def test_metin_parantez(self):
        f = carp(topla(x, Sabit(1)), topla(x, Sabit(-1)))
        self.assertEqual(m(f), "(x + 1)*(x - 1)")


if __name__ == "__main__":
    unittest.main()
