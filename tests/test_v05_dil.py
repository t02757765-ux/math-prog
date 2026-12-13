"""v0.5 dil testleri: limit/taylor/laplace, 3. derece, dcoz 2. mertebe,
birim cebri, teoremler, gamma/Lambert W, 3B çizim, regresyon."""

import math
import os
import unittest

from mathprog.cli import execute
from mathprog.errors import EvalError


def calistir(kaynak, girdiler=None):
    ciktilar = []
    girdiler = iter(girdiler or [])

    def out(metin, end="\n"):
        ciktilar.append(metin + end)

    execute(kaynak, input_fn=lambda _p="": next(girdiler), output_fn=out)
    return "".join(ciktilar).splitlines()


class TestLimitGelismis(unittest.TestCase):
    """Maxima 'limit' geleneği: tek taraflı limit, sonsuz."""

    def test_tek_tarafli(self):
        f = "karekok(x^2)/x"
        self.assertEqual(calistir(f"yaz limit({f}, x, 0, \"sag\")"), ["1"])
        self.assertEqual(calistir(f"yaz limit({f}, x, 0, \"sol\")"), ["-1"])

    def test_cift_tarafli_farkli(self):
        with self.assertRaises(EvalError):
            calistir("yaz limit(karekok(x^2)/x, x, 0)")

    def test_sonsuz_sonuc(self):
        self.assertEqual(calistir("yaz limit(1/x, x, 0, \"sag\")"), ["sonsuz"])
        self.assertEqual(calistir("yaz limit(-1/x, x, 0, \"sag\")"),
                         ["-sonsuz"])

    def test_sonsuz_nokta(self):
        self.assertEqual(calistir("yaz limit(x^2, x, sonsuz)"), ["sonsuz"])
        self.assertEqual(calistir("yaz limit((2*x^2 + 1)/(x^2 - 1), x, sonsuz)"),
                         ["2"])
        self.assertEqual(calistir("yaz limit(1/x, x, sonsuz)"), ["0"])

    def test_sinir_alias(self):
        self.assertEqual(calistir("yaz sinir((x^2 - 1)/(x - 1), x, 1)"), ["2"])

    def test_lhopital(self):
        self.assertEqual(calistir("yaz limit(sin(x)/x, x, 0)"), ["1"])


class TestTaylor(unittest.TestCase):
    """Taylor/Maclaurin açılımı (Maxima 'taylor')."""

    def test_sin(self):
        self.assertEqual(
            calistir("yaz taylor(sin(x), x, 0, 5)"),
            ["x^5/120 - x^3/6 + x"])

    def test_cos(self):
        self.assertEqual(
            calistir("yaz taylor(cos(x), x, 0, 4)"),
            ["x^4/24 - x^2/2 + 1"])

    def test_exp_kaydirma(self):
        # x=1 çevresinde 1. derece: e + e·(x-1) = e·x
        self.assertEqual(calistir("yaz taylor(exp(x), x, 1, 1)"),
                         ["exp(1)*x"])

    def test_seri_alias(self):
        self.assertEqual(calistir("yaz seri(sin(x), x, 0, 3)"),
                         ["-x^3/6 + x"])


class TestLaplace(unittest.TestCase):
    """Maxima/Sage 'laplace' — tablo + çizgisellik + kaydırma."""

    def test_tablo(self):
        self.assertEqual(calistir("yaz laplace(1, t, s)"), ["1/s"])
        self.assertEqual(calistir("yaz laplace(t^2, t, s)"), ["2/s^3"])
        self.assertEqual(calistir("yaz laplace(sin(3*t), t, s)"),
                         ["3/(s^2 + 9)"])
        self.assertEqual(calistir("yaz laplace(cos(2*t), t, s)"),
                         ["s/(s^2 + 4)"])

    def test_kaydirma(self):
        self.assertEqual(calistir("yaz laplace(exp(2*t), t, s)"),
                         ["1/(s - 2)"])

    def test_cizgisellik(self):
        self.assertEqual(calistir("yaz laplace(3 + t, t, s)"),
                         ["3/s + 1/s^2"])

    def test_hata(self):
        with self.assertRaises(EvalError):
            calistir("yaz laplace(t^t, t, s)")


class TestKubikCozum(unittest.TestCase):
    """3. derece denklemler: rasyonel kökler + Cardano + trigonometrik."""

    def test_rasyonel(self):
        # x^3 - 6x^2 + 11x - 6 = 0 → 1, 2, 3
        self.assertEqual(
            calistir("yaz coz(x^3 - 6*x^2 + 11*x - 6 = 0)"),
            ["x = 1, 2, 3"])

    def test_cardano(self):
        # x^3 + x - 1 = 0 → tek gerçek kök ≈ 0.682328
        cikti = calistir("yaz coz(x^3 + x - 1 = 0)")
        sayi = cikti[0].split("=")[1].split("(")[0].strip()
        self.assertAlmostEqual(float(sayi), 0.682328, places=5)

    def test_trigonometrik(self):
        # x^3 - 3x + 1 = 0 → üç gerçek kök ≈ -1.879, 0.347, 1.532
        cikti = calistir("yaz coz(x^3 - 3*x + 1 = 0)")
        kokler = sorted(float(k) for k in cikti[0].split("=")[1].split(","))
        beklenen = sorted([-1.879385, 0.347296, 1.532089])
        for g, b in zip(kokler, beklenen):
            self.assertAlmostEqual(g, b, places=4)

    def test_acikla_kubik(self):
        cikti = calistir("acikla coz(x^3 + x = 1)")
        birlesik = " ".join(cikti)
        self.assertIn("Rasyonel", birlesik)

    def test_dorduncu(self):
        with self.assertRaises(EvalError):
            calistir("yaz coz(x^4 + x = 0)")


class TestDcozIkinciMertebe(unittest.TestCase):
    """Wolfram DSolve: 2. mertebe + doğrusal sabit katsayı."""

    def test_cift_integral(self):
        self.assertEqual(calistir("yaz dcoz(turev(turev(y)) = 6*x, y)"),
                         ["y = x^3 + C2*x + C1"])

    def test_homojen(self):
        self.assertEqual(calistir("yaz dcoz(turev(turev(y)) + y = 0, y)"),
                         ["y = C1*cos(x) + C2*sin(x)"])
        self.assertEqual(
            calistir("yaz dcoz(turev(turev(y)) - 3*turev(y) + 2*y = 0, y)"),
            ["y = C1*exp(2*x) + C2*exp(x)"])

    def test_partikuler(self):
        self.assertEqual(
            calistir("yaz dcoz(turev(turev(y)) + y = 2, y)"),
            ["y = C1*cos(x) + C2*sin(x) + 2"])

    def test_birinci_mertebe_dogrusal(self):
        cikti = calistir("yaz dcoz(turev(y) + y = 3, y)")
        self.assertIn("C", cikti[0])
        self.assertIn("exp", cikti[0])

    def test_turevsiz_hata(self):
        with self.assertRaises(EvalError):
            calistir("yaz dcoz(y = x, y)")


class TestBirimCebri(unittest.TestCase):
    """Birim cebri: 120 km / 1.5 sa = 80 km/sa (Wolfram/Unitful tarzı)."""

    def test_kullanici_orneki(self):
        self.assertEqual(calistir("yaz 120 km / 1.5 sa"), ["80 km/sa"])

    def test_toplama_donusturme(self):
        self.assertEqual(calistir("yaz 5 kg + 500 gram"), ["5.5 kg"])
        self.assertEqual(calistir("yaz 1 km + 1 metre"), ["1.001 km"])

    def test_carpim_bolme(self):
        self.assertEqual(calistir("yaz 2 metre * 3 metre"), ["6 metre^2"])
        self.assertEqual(calistir("yaz 10 metre / 2 saniye"),
                         ["5 metre/saniye"])

    def test_donustur(self):
        cikti = calistir("yaz donustur(120 km / 1.5 sa, \"m/s\")")
        self.assertAlmostEqual(float(cikti[0].split(" ")[0]), 22.222222,
                               places=4)
        self.assertIn("m/s", cikti[0])

    def test_birimListesi(self):
        cikti = calistir("yaz birimListesi()")
        self.assertTrue(any("uzunluk" in s for s in cikti))

    def test_kiyas(self):
        self.assertEqual(
            calistir("yaz 100 km / 2 sa < 60 km/sa"), ["doğru"])

    def test_uyumsuz(self):
        with self.assertRaises(EvalError):
            calistir("yaz 5 km + 3 kg")

    def test_birim_hatasi(self):
        with self.assertRaises(EvalError):
            calistir("yaz donustur(5 km, \"s\")")


class TestTeoremler(unittest.TestCase):
    """Hazır teorem kütüphanesi: bilinenleri ver, bilinmeyeni çöz."""

    def test_pisagor(self):
        self.assertEqual(
            calistir("yaz teorem(\"pisagor\", \"a\", 3, \"b\", 4)"),
            ["c = 5"])

    def test_hiz(self):
        self.assertEqual(
            calistir("yaz teorem(\"hiz\", \"mesafe\", 120, \"zaman\", 1.5)"),
            ["hiz = 80"])

    def test_ters_yon(self):
        self.assertEqual(
            calistir("yaz teorem(\"kuvvet\", \"kutle\", 5, \"ivme\", 2)"),
            ["kuvvet = 10"])
        self.assertEqual(
            calistir("yaz teorem(\"kuvvet\", \"kuvvet\", 10, \"ivme\", 2)"),
            ["kutle = 5"])

    def test_ohm(self):
        self.assertEqual(
            calistir("yaz teorem(\"ohm\", \"voltaj\", 12, \"akim\", 2)"),
            ["direnc = 6"])

    def test_bilgi_ve_liste(self):
        cikti = calistir("yaz teorem(\"pisagor\")")
        self.assertIn("c^2 = a^2 + b^2", cikti[0])
        liste = calistir("yaz teoremListesi()")
        self.assertTrue(any("cemberAlan" in s for s in liste))

    def test_alias(self):
        self.assertEqual(
            calistir("yaz teorem(\"pythagoras\", \"a\", 3, \"b\", 4)"),
            ["c = 5"])

    def test_bilinmeyen_fazla(self):
        with self.assertRaises(EvalError):
            calistir("yaz teorem(\"pisagor\", \"a\", 3)")

    def test_bilinmeyen_yok(self):
        with self.assertRaises(EvalError):
            calistir("yaz teorem(\"pisagor\", \"a\", 3, \"b\", 4, \"c\", 5)")

    def test_bilinmeyen_ad(self):
        with self.assertRaises(EvalError):
            calistir("yaz teorem(\"yokBoyleBirSey\", \"a\", 1)")


class TestOzelFonksiyonlar(unittest.TestCase):
    """Gamma, beta, Lambert W (özel fonksiyonlar)."""

    def test_gamma(self):
        self.assertEqual(calistir("yaz gamma(5)"), ["24"])
        self.assertAlmostEqual(
            float(calistir("yaz gamma(0.5)")[0]), math.sqrt(math.pi),
            places=9)

    def test_beta(self):
        self.assertAlmostEqual(
            float(calistir("yaz beta(2, 3)")[0]), 1 / 12, places=9)

    def test_lambert(self):
        # W(1) = Ω ≈ 0.5671432904
        self.assertAlmostEqual(
            float(calistir("yaz lambertW(1)")[0]), 0.5671432904, places=8)
        # W(2): w·e^w = 2
        w = float(calistir("yaz lambertW(2)")[0])
        self.assertAlmostEqual(w * math.exp(w), 2.0, places=8)

    def test_gamma_hatasi(self):
        with self.assertRaises(EvalError):
            calistir("yaz gamma(0)")
        with self.assertRaises(EvalError):
            calistir("yaz lambertW(-1)")


class TestSayiKurami(unittest.TestCase):
    def test_fib_asallar(self):
        self.assertEqual(calistir("yaz fib(10)"), ["55"])
        self.assertEqual(calistir("yaz asallar(10)"),
                         ["[2  3  5  7]"])

    def test_carpanlar(self):
        self.assertEqual(calistir("yaz carpanlar(6)"), ["[1  2  3  6]"])

    def test_usmod(self):
        self.assertEqual(calistir("yaz usMod(3, 200, 7)"), ["2"])


class TestCizimV05(unittest.TestCase):
    """Matplotlib eksikleri: histogram + 3B yüzey + 3B serpme."""

    def test_histogram(self):
        cikti = calistir("histogram(matris(1, 2, 2, 3), 3, \"v\")")
        self.assertEqual(cikti[0], "v")
        self.assertTrue(any("#" in s for s in cikti))

    def test_histogram_kaydet(self):
        yol = calistir("yaz histogramKaydet(matris(1, 2, 3, 4), 2, \"t_hist.svg\")")
        self.assertEqual(yol[0], "t_hist.svg")
        self.assertTrue(os.path.exists("t_hist.svg"))

    def test_yuzey_kaydet(self):
        yol = calistir("yaz yuzeyKaydet(x^2 + y^2, -1, 1, -1, 1, \"t_yuzey.svg\")")
        self.assertEqual(yol[0], "t_yuzey.svg")
        with open("t_yuzey.svg") as f:
            self.assertIn("<polyline", f.read())

    def test_nokta3d_kaydet(self):
        yol = calistir("yaz nokta3dKaydet(matris(1, 2), matris(1, 2), "
                       "matris(1, 4), \"t_n3d.svg\")")
        self.assertEqual(yol[0], "t_n3d.svg")
        with open("t_n3d.svg") as f:
            self.assertIn("<circle", f.read())


class TestIstatistikGelismis(unittest.TestCase):
    """GeoGebra/Desmos: FitLine, PMCC, Polynomial (interpolasyon)."""

    def test_korelasyon(self):
        self.assertAlmostEqual(
            float(calistir("yaz korelasyon(matris(1, 2, 3), matris(2, 4, 6)")[0]
                  if False else
                  calistir("yaz korelasyon(matris(1, 2, 3), matris(2, 4, 6))")[0]),
            1.0, places=9)

    def test_en_kucuk_kareler(self):
        cikti = calistir("yaz enKucukKareler(matris(1, 2, 3), matris(3, 5, 7))")
        self.assertTrue(cikti[0].startswith("y = "))
        self.assertIn("2*x", cikti[0])
        self.assertTrue(any("r =" in s for s in cikti))

    def test_interpolasyon(self):
        # (0,1), (1,3), (2,7) → x^2 + x + 1
        cikti = calistir("yaz interpolasyon(matris(0, 1, 2), matris(1, 3, 7))")
        self.assertIn("x^2", cikti[0])

    def test_bicim(self):
        self.assertEqual(calistir("yaz bicim(pi, 3)"), ["3.142"])


class TestOzdeger3(unittest.TestCase):
    def test_uc_uc(self):
        self.assertEqual(
            calistir("yaz ozdeger(matris(2, 0, 0; 0, 3, 0; 0, 0, 1))"),
            ["[1  2  3]"])

    def test_karmaşık_uc(self):
        with self.assertRaises(EvalError):
            calistir("yaz ozdeger(matris(0, -1, 0; 1, 0, 0; 0, 0, 1))")


def temizle():
    for f in ("t_hist.svg", "t_yuzey.svg", "t_n3d.svg"):
        if os.path.exists(f):
            os.remove(f)


class TestTemizlik(unittest.TestCase):
    def test_dosyalari_temizle(self):
        temizle()
        self.assertTrue(True)


class TestTrigTamDegerVeLimit(unittest.TestCase):
    """Trigonometrik tam değerler (k·π) + π civarı limitler (v0.5.1).

    Kullanıcı raporu: limit(x/cos(x), x, pi/2, "sag") ifadesinin aynısını
    (pi/(2*cos(pi/2))) söylüyordu — cos(pi/2) tam değere inmeli, kutup
    taraflara göre (+-sonsuz) sınıflanmalı."""

    def test_trig_tam_deger(self):
        self.assertEqual(calistir("yaz sadelestir(cos(pi/2))"), ["0"])
        self.assertEqual(calistir("yaz sadelestir(sin(pi))"), ["0"])
        self.assertEqual(calistir("yaz sadelestir(cos(pi))"), ["-1"])
        self.assertEqual(calistir("yaz sadelestir(sin(pi/2))"), ["1"])
        self.assertEqual(calistir("yaz sadelestir(cos(3*pi/2))"), ["0"])
        self.assertEqual(calistir("yaz sadelestir(tan(pi/4))"), ["1"])
        self.assertEqual(calistir("yaz sadelestir(sin(pi/6))"), ["0.5"])
        self.assertEqual(calistir("yaz sadelestir(cos(pi/3))"), ["0.5"])

    def test_trig_tam_deger_koklu(self):
        self.assertEqual(calistir("yaz sadelestir(sin(pi/3))"), ["3^(1/2)/2"])
        self.assertEqual(calistir("yaz sadelestir(sin(pi/2 + pi/6))"),
                         ["3^(1/2)/2"])
        self.assertEqual(calistir("yaz sadelestir(sin(5*pi/6))"), ["0.5"])

    def test_tan_tanimiz_sembolik_kalir(self):
        # tan(π/2) tanımsız — sembolik kalır ki limitlerde kutup
        # tespiti (sayısal yoklama) devreye girsin.
        self.assertEqual(calistir("yaz sadelestir(tan(pi/2))"), ["tan(pi/2)"])

    def test_kutup_tek_tarafli(self):
        self.assertEqual(
            calistir('yaz limit(x/cos(x), x, pi/2, "sag")'), ["-sonsuz"])
        self.assertEqual(
            calistir('yaz limit(x/cos(x), x, pi/2, "sol")'), ["sonsuz"])

    def test_kutup_cift_tarafli_uyari(self):
        with self.assertRaises(EvalError):
            calistir("yaz limit(x/cos(x), x, pi/2)")

    def test_limit_piyari(self):
        self.assertEqual(calistir("yaz limit(cos(x), x, pi/2)"), ["0"])
        self.assertEqual(calistir("yaz limit(sin(x)/(x - pi), x, pi)"), ["-1"])
        self.assertEqual(
            calistir("yaz limit((x - pi/2)/cos(x), x, pi/2)"), ["-1"])
        self.assertEqual(calistir("yaz limit(sin(x)/x, x, pi)"), ["0"])


if __name__ == "__main__":
    unittest.main()
