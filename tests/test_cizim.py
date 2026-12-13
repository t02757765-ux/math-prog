"""Çizim modülü birim testleri (v0.3) — cizim.py doğrudan sınanır."""

import os
import tempfile
import unittest

from mathprog.cizim import (ciz_ekran, ciz_nokta_ekran, cubuk_ekran, ornekler,
                            svg_yaz)


class TestOrnekler(unittest.TestCase):
    def test_sayi(self):
        n = ornekler(lambda x: x * 2, 0, 1, n=5)
        self.assertEqual(len(n), 5)
        self.assertEqual(n[0], (0.0, 0.0))
        self.assertEqual(n[-1][0], 1.0)
        self.assertEqual(n[-1][1], 2.0)

    def test_kesinti_none(self):
        def f(x):
            if x == 0:
                raise ZeroDivisionError
            return 1 / x
        n = ornekler(f, -1, 1, n=3)     # 0 tam ortada
        self.assertIsNone(n[1][1])

    def test_tanimdisi(self):
        import math
        n = ornekler(math.sqrt, -1, 1, n=5)
        self.assertIsNone(n[0][1])      # sqrt(-1) tanımsız
        self.assertIsNotNone(n[-1][1])

    def test_sonsuz(self):
        n = ornekler(lambda x: float("inf"), 0, 1, n=3)
        self.assertTrue(all(y is None for _, y in n))


class TestCizEkran(unittest.TestCase):
    def test_yapı(self):
        cikti = ciz_ekran([(0, 0), (1, 1), (2, 0)], "deneme")
        satirlar = cikti.splitlines()
        self.assertEqual(satirlar[0].strip(), "deneme")   # başlık
        self.assertIn("#", cikti)                          # eğri
        self.assertTrue(any("|" in s for s in satirlar))   # eksen
        self.assertTrue(any("+" in s for s in satirlar))   # alt köşe

    def test_deterministik(self):
        noktalar = [(i / 10, (i / 10) ** 2) for i in range(11)]
        self.assertEqual(ciz_ekran(noktalar), ciz_ekran(noktalar))

    def test_bos(self):
        self.assertIn("geçerli nokta yok", ciz_ekran([(0, None)]))

    def test_duz_egri(self):
        cikti = ciz_ekran([(0, 5), (1, 5)])
        self.assertIn("#", cikti)

    def test_sutun_genisligi(self):
        cikti = ciz_ekran([(i, i) for i in range(10)])
        for satir in cikti.splitlines()[1:]:
            self.assertLessEqual(len(satir), 8 + 1 + 62 + 10)


class TestCizNoktaCubuk(unittest.TestCase):
    def test_nokta(self):
        cikti = ciz_nokta_ekran([1, 2, 3], [1, 4, 9], "b")
        self.assertIn("*", cikti)
        self.assertIn("b", cikti)

    def test_cubuk(self):
        cikti = cubuk_ekran([3, 7, 5])
        self.assertIn("#", cikti)

    def test_cubuk_negatif(self):
        cikti = cubuk_ekran([3, -2, 5])
        self.assertIn("#", cikti)

    def test_cubuk_bos(self):
        self.assertIn("değer yok", cubuk_ekran([]))


class TestSvg(unittest.TestCase):
    def test_yaz(self):
        with tempfile.TemporaryDirectory() as d:
            yol = os.path.join(d, "g.svg")
            sonuc = svg_yaz([(0, 0), (1, 1)], yol, "grafik")
            self.assertEqual(sonuc, yol)
            with open(yol, encoding="utf-8") as f:
                svg = f.read()
            self.assertTrue(svg.startswith("<svg"))
            self.assertIn("<polyline", svg)
            self.assertIn("grafik", svg)
            self.assertIn("</svg>", svg)

    def test_deterministik(self):
        with tempfile.TemporaryDirectory() as d:
            y1 = os.path.join(d, "a.svg")
            y2 = os.path.join(d, "b.svg")
            svg_yaz([(0, 0), (1, 1)], y1, "t")
            svg_yaz([(0, 0), (1, 1)], y2, "t")
            with open(y1, encoding="utf-8") as f1, open(y2, encoding="utf-8") as f2:
                self.assertEqual(f1.read(), f2.read())

    def test_gecerli_yok(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                svg_yaz([(0, None)], os.path.join(d, "g.svg"))


if __name__ == "__main__":
    unittest.main()
