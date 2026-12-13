"""MathProg Studio testleri — web IDE'nin kod çalıştırma API'si ve sayfası."""

import unittest

from mathprog.studio import _sayfa, kod_calistir


class TestKodCalistir(unittest.TestCase):
    def test_basari(self):
        sonuc = kod_calistir("yaz 2+2")
        self.assertIsNone(sonuc["hata"])
        self.assertEqual(sonuc["cikti"], "4\n")

    def test_cok_satir(self):
        sonuc = kod_calistir("yaz 1\nyaz 2")
        self.assertEqual(sonuc["cikti"], "1\n2\n")

    def test_hata_yakalanir(self):
        sonuc = kod_calistir("yaz 1/0")
        self.assertIsNotNone(sonuc["hata"])
        self.assertIn("Hata", sonuc["hata"])

    def test_sembolik(self):
        sonuc = kod_calistir("yaz turev(x^3 - 2x)")
        self.assertIsNone(sonuc["hata"])
        self.assertEqual(sonuc["cikti"], "3*x^2 - 2\n")

    def test_acikla(self):
        sonuc = kod_calistir("acikla 2 + 3 * 4")
        self.assertIsNone(sonuc["hata"])
        self.assertIn("3 * 4 = 12", sonuc["cikti"])
        self.assertIn("Sonuç: 14", sonuc["cikti"])


class TestSayfa(unittest.TestCase):
    def test_logo_var(self):
        sayfa = _sayfa()
        self.assertIn("/logo.png", sayfa)
        self.assertIn("<svg", sayfa)          # SVG yedek markası

    def test_icerik(self):
        sayfa = _sayfa()
        self.assertIn("MathProg Studio", sayfa)
        self.assertIn("Ctrl", sayfa)
        self.assertIn("turev", sayfa)          # sembolik ipuçları
        self.assertIn("ornekYukle", sayfa)     # örnek yükleme

    def test_ornekler_dahil(self):
        sayfa = _sayfa()
        self.assertIn("Kesin kesirler", sayfa)


if __name__ == "__main__":
    unittest.main()
