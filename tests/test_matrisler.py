"""Matris sınıfı birim testleri (v0.3) — matrisler.py doğrudan sınanır."""

import unittest
from fractions import Fraction

from mathprog.matrisler import Matris, MatrisHatasi, matris_metni


class TestOlusturma(unittest.TestCase):
    def test_temel(self):
        m = Matris([[1, 2], [3, 4]])
        self.assertEqual((m.satir, m.sutun), (2, 2))
        self.assertEqual(m.al(1, 1), 1)
        self.assertEqual(m.al(2, 1), 3)

    def test_dikdortgen_zorunlu(self):
        with self.assertRaises(MatrisHatasi):
            Matris([[1, 2], [3]])

    def test_elemanlar_sayi(self):
        with self.assertRaises(MatrisHatasi):
            Matris([[1, "a"]])
        with self.assertRaises(MatrisHatasi):
            Matris([[True, 2]])   # bool sayı değildir

    def test_bos_satir(self):
        with self.assertRaises(MatrisHatasi):
            Matris([[]])

    def test_ureticiler(self):
        self.assertEqual(Matris.birim(2), Matris([[1, 0], [0, 1]]))
        self.assertEqual(Matris.bos(2, 3), Matris([[0, 0, 0], [0, 0, 0]]))
        self.assertEqual(Matris.dolu(2), Matris([[1, 1], [1, 1]]))
        a = Matris.aralik(0, 1, 3)
        self.assertEqual(a, Matris([[0, 0.5, 1]]))


class TestIndeksleme(unittest.TestCase):
    """1 tabanlı indeksleme — matematiğe alışkanlık."""

    def test_bir_tabanli(self):
        m = Matris([[10, 20], [30, 40]])
        self.assertEqual(m.al(1, 1), 10)
        self.assertEqual(m.al(2, 2), 40)

    def test_sifir_hata(self):
        m = Matris([[1]])
        with self.assertRaises(MatrisHatasi):
            m.al(0, 1)
        with self.assertRaises(MatrisHatasi):
            m.al(1, 0)

    def test_tas_hata(self):
        m = Matris([[1, 2]])
        with self.assertRaises(MatrisHatasi):
            m.al(1, 3)

    def test_vektor_indeksi(self):
        v = Matris([[5, 6, 7]])
        self.assertEqual(v.tek_al(2), 6)
        s = Matris([[5], [6]])
        self.assertEqual(s.tek_al(2), 6)
        m = Matris([[1, 2], [3, 4]])
        with self.assertRaises(MatrisHatasi):
            m.tek_al(1)

    def test_koy(self):
        m = Matris([[1, 2], [3, 4]])
        m.koy(1, 2, 99)
        self.assertEqual(m.al(1, 2), 99)


class TestAritmetik(unittest.TestCase):
    def test_toplama_cikarma(self):
        a = Matris([[1, 2], [3, 4]])
        b = Matris([[10, 20], [30, 40]])
        self.assertEqual(a + b, Matris([[11, 22], [33, 44]]))
        self.assertEqual(b - a, Matris([[9, 18], [27, 36]]))
        self.assertEqual(-a, Matris([[-1, -2], [-3, -4]]))

    def test_uyumsuz(self):
        with self.assertRaises(MatrisHatasi):
            Matris([[1, 2]]) + Matris([[1], [2]])

    def test_carpim(self):
        a = Matris([[1, 2], [3, 4]])
        b = Matris([[2, 0], [1, 2]])
        self.assertEqual(a * b, Matris([[4, 4], [10, 8]]))

    def test_carpim_uyumsuz(self):
        with self.assertRaises(MatrisHatasi):
            Matris([[1, 2, 3]]) * Matris([[1, 2]])

    def test_skaler(self):
        a = Matris([[1, 2], [3, 4]])
        self.assertEqual(a * 2, Matris([[2, 4], [6, 8]]))
        self.assertEqual(2 * a, Matris([[2, 4], [6, 8]]))
        self.assertEqual(a / 2, Matris([[0.5, 1], [1.5, 2]]))
        with self.assertRaises(MatrisHatasi):
            a / 0

    def test_kuvvet(self):
        a = Matris([[1, 1], [0, 1]])
        self.assertEqual(a ^ 3, Matris([[1, 3], [0, 1]]))
        self.assertEqual(a ^ 0, Matris.birim(2))
        with self.assertRaises(MatrisHatasi):
            Matris([[1, 2]]).kuvvet(2)   # kare değil


class TestDogrusalCebir(unittest.TestCase):
    def test_transpoze(self):
        self.assertEqual(Matris([[1, 2, 3]]).transpoze(),
                         Matris([[1], [2], [3]]))

    def test_det_tam(self):
        self.assertEqual(Matris([[1, 2], [3, 4]]).det(), -2)
        self.assertEqual(Matris([[2, 1], [1, 3]]).det(), 5)

    def test_det_kesir(self):
        m = Matris([[Fraction(1, 2), 1], [1, 1]])
        self.assertEqual(m.det(), Fraction(-1, 2))

    def test_det_kare_degil(self):
        with self.assertRaises(MatrisHatasi):
            Matris([[1, 2]]).det()

    def test_ters_kesin(self):
        t = Matris([[2, 1], [1, 3]]).ters()
        self.assertEqual(t, Matris([[Fraction(3, 5), Fraction(-1, 5)],
                                    [Fraction(-1, 5), Fraction(2, 5)]]))

    def test_ters_yok(self):
        with self.assertRaises(MatrisHatasi):
            Matris([[1, 2], [2, 4]]).ters()

    def test_mertebe(self):
        self.assertEqual(Matris([[1, 2], [2, 4]]).mertebe(), 1)
        self.assertEqual(Matris([[1, 2], [3, 4]]).mertebe(), 2)
        self.assertEqual(Matris([[1, 2, 3], [2, 4, 6]]).mertebe(), 1)

    def test_iz(self):
        self.assertEqual(Matris([[1, 2], [3, 4]]).iz(), 5)

    def test_sistem_coz(self):
        x = Matris([[2, 1], [1, 3]]).sistemCoz(Matris([[5], [10]]))
        self.assertEqual(x, Matris([[1], [3]]))

    def test_sistem_coz_kesir(self):
        x = Matris([[1, 2], [3, 4]]).sistemCoz(Matris([[1], [2]]))
        self.assertEqual(x, Matris([[0], [Fraction(1, 2)]]))

    def test_sistem_coz_singuler(self):
        with self.assertRaises(MatrisHatasi):
            Matris([[1, 2], [2, 4]]).sistemCoz(Matris([[1], [2]]))


class TestGorunum(unittest.TestCase):
    def test_metin(self):
        m = Matris([[1, 20], [3, 4]])
        self.assertEqual(matris_metni(m), "[ 1  20]\n[ 3   4]")

    def test_kesir_gorunum(self):
        m = Matris([[Fraction(1, 2)]])
        self.assertEqual(matris_metni(m), "[1/2]")


if __name__ == "__main__":
    unittest.main()
