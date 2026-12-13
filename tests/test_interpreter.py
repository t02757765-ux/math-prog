"""Yorumlayıcı (interpreter) testleri — dilin çalışma zamanı davranışını doğrular."""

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
    # Yalnızca tam satırları döndür
    return "".join(ciktilar).splitlines()


class TestAritmetik(unittest.TestCase):
    def test_temel_operatorler(self):
        self.assertEqual(calistir("yaz 2 + 3 * 4"), ["14"])
        self.assertEqual(calistir("yaz (2 + 3) * 4"), ["20"])
        self.assertEqual(calistir("yaz 10 / 4"), ["2.5"])
        self.assertEqual(calistir("yaz 17 % 5"), ["2"])
        self.assertEqual(calistir("yaz 2 ^ 10"), ["1024"])
        self.assertEqual(calistir("yaz -2 ^ 2"), ["-4"])
        self.assertEqual(calistir("yaz 2 ^ 3 ^ 2"), ["512"])
        self.assertEqual(calistir("yaz 2 ^ -1"), ["0.5"])

    def test_sayi_bicimi(self):
        self.assertEqual(calistir("yaz 5.0"), ["5"])
        self.assertEqual(calistir("yaz 6 / 3"), ["2"])

    def test_metin_islemleri(self):
        self.assertEqual(calistir('yaz "a" + "b"'), ["ab"])
        self.assertEqual(calistir('yaz "ha" * 3'), ["hahaha"])

    def test_karsilastirma_ve_mantik(self):
        self.assertEqual(calistir("yaz 3 < 5"), ["doğru"])
        self.assertEqual(calistir("yaz 3 == 3.0"), ["doğru"])
        self.assertEqual(calistir("yaz dogru == 1"), ["yanlış"])  # bool != sayı
        self.assertEqual(calistir("yaz 1 < 2 ve 2 < 3"), ["doğru"])
        self.assertEqual(calistir("yaz 1 > 2 veya 2 == 2"), ["doğru"])
        self.assertEqual(calistir("yaz degil yanlis"), ["doğru"])

    def test_kisa_devre(self):
        # x != 0 olmadan bölme yapılmaz
        self.assertEqual(calistir("x = 0\nyaz x != 0 ve 10 / x > 1"), ["yanlış"])


class TestDegiskenVeAkis(unittest.TestCase):
    def test_degisken_atama(self):
        self.assertEqual(calistir("x = 5\nyaz x * x"), ["25"])

    def test_kosul_zinciri(self):
        kod = "x = 0\neger x > 0\n yaz 1\ndegilse eger x == 0\n yaz 2\ndegilse\n yaz 3\nson"
        self.assertEqual(calistir(kod), ["2"])

    def test_dongu(self):
        kod = "t = 0\ni = 1\ndongu i <= 100\n t = t + i\n i = i + 1\nson\nyaz t"
        self.assertEqual(calistir(kod), ["5050"])

    def test_tekrar(self):
        kod = "n = 0\ntekrar 5\n n = n + 2\nson\nyaz n"
        self.assertEqual(calistir(kod), ["10"])

    def test_cik_ve_devam(self):
        kod = ("n = 0\n"
               "dongu dogru\n"
               " n = n + 1\n"
               " eger n % 2 == 1\n  devam\n son\n"
               " eger n > 4\n  cik\n son\n"
               "son\n"
               "yaz n")
        self.assertEqual(calistir(kod), ["6"])


class TestFonksiyonlar(unittest.TestCase):
    def test_tek_satir_fonk(self):
        self.assertEqual(calistir("fonk kare(x) = x ^ 2\nyaz kare(5)"), ["25"])

    def test_oyinyineleme(self):
        kod = ("fonk fakt(n)\n"
               " eger n <= 1\n  dondur 1\n son\n"
               " dondur n * fakt(n - 1)\n"
               "son\n"
               "yaz fakt(6)")
        self.assertEqual(calistir(kod), ["720"])

    def test_fibonacci(self):
        kod = ("fonk fib(n)\n"
               " eger n <= 1\n  dondur n\n son\n"
               " dondur fib(n - 1) + fib(n - 2)\n"
               "son\n"
               "yaz fib(10)")
        self.assertEqual(calistir(kod), ["55"])

    def test_dondur_yoksa_bos(self):
        kod = "fonk f()\n yaz \"iç\"\nson\nyaz f()"
        self.assertEqual(calistir(kod), ["iç", "bos"])

    def test_kapsam(self):
        # Var olan değişkene fonksiyon içinde atama dışarıyı etkiler
        kod = "x = 1\nfonk f()\n x = 99\nson\nf()\nyaz x"
        self.assertEqual(calistir(kod), ["99"])
        # Fonksiyonda tanımlanan YENİ değişken dışarı sızamaz
        with self.assertRaises(EvalError):
            calistir("fonk f()\n y = 5\nson\nf()\nyaz y")


class TestYerlesikFonksiyonlar(unittest.TestCase):
    def test_matematik(self):
        self.assertEqual(calistir("yaz karekok(9)"), ["3"])
        self.assertEqual(calistir("yaz mutlak(-4)"), ["4"])
        self.assertEqual(calistir("yaz yuvarla(sin(pi / 6), 3)"), ["0.5"])
        self.assertEqual(calistir("yaz ln(e)"), ["1"])
        self.assertEqual(calistir("yaz log(1000)"), ["3"])
        self.assertEqual(calistir("yaz log(8, 2)"), ["3"])
        self.assertEqual(calistir("yaz min(3, 1, 2)"), ["1"])
        self.assertEqual(calistir("yaz max(3, 1, 2)"), ["3"])
        self.assertEqual(calistir("yaz uzunluk(\"merhaba\")"), ["7"])
        self.assertEqual(calistir("yaz derece(pi)"), ["180"])

    def test_sabitler(self):
        self.assertEqual(calistir("yaz pi > 3.14"), ["doğru"])
        self.assertEqual(calistir("yaz yuvarla(e, 4)"), ["2.7183"])

    def test_oku(self):
        self.assertEqual(calistir("oku x\nyaz x * 2", ["21"]), ["42"])
        self.assertEqual(calistir('oku "Ad: ", isim\nyaz isim', ["Ali"]), ["Ad: Ali"])


class TestHatalar(unittest.TestCase):
    def _hata(self, kod):
        with self.assertRaises(EvalError) as cm:
            calistir(kod)
        return cm.exception

    def test_tanimimsiz_degisken(self):
        e = self._hata("yaz xyz")
        self.assertIn("tanımsız", e.message)

    def test_sifira_bolme(self):
        e = self._hata("yaz 5 / 0")
        self.assertIn("sıfıra bölme", e.message)

    def test_tip_hatasi(self):
        e = self._hata('yaz "a" - 1')
        self.assertIn("sayı bekler", e.message)

    def test_parametre_sayisi(self):
        e = self._hata("fonk f(a)\n dondur a\nson\nf(1, 2)")
        self.assertIn("parametre", e.message)

    def test_fonksiyon_degil(self):
        e = self._hata("x = 5\nyaz x(1)")
        self.assertIn("fonksiyon değil", e.message)

    def test_dondur_disarida(self):
        e = self._hata("dondur 5")
        self.assertIn("dondur", e.message)

    def test_satir_bilgisi(self):
        e = self._hata("yaz 1\nyaz xyz")
        self.assertEqual(e.line, 2)


if __name__ == "__main__":
    unittest.main()
