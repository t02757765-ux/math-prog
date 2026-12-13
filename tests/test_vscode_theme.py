"""
VS Code eklentisi doğrulama testleri.

Dosya simgesi temasındaki ikon yolları VS Code'da "tema dosyasına göre"
çözümlenir; yanlış yazılarsa tema etkin olur ama ikonlar BOŞ görünür
(gerçek bir kullanıcı hatasının regresyon koruması).
"""

import json
import os
import unittest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EKLENTI = os.path.join(KOK, "vscode-mathprog")


def _json_oku(*yol):
    with open(os.path.join(EKLENTI, *yol), encoding="utf-8") as f:
        return json.load(f)


class TestIconTheme(unittest.TestCase):
    def setUp(self):
        self.tema = _json_oku("mathprog-icon-theme.json")

    def test_ikon_yollari_var(self):
        """Her iconPath, tema dosyasına göre çözüldüğünde gerçekten var olmalı."""
        self.assertTrue(self.tema["iconDefinitions"])
        for ad, tanim in self.tema["iconDefinitions"].items():
            yol = tanim["iconPath"]
            gercek = os.path.normpath(os.path.join(EKLENTI, yol))
            self.assertTrue(os.path.isfile(gercek),
                            f"{ad} ikonu bulunamadı: {yol} -> {gercek}")

    def test_zorunlu_tuslar(self):
        """Eksik yedek anahtarlar VS Code'ta boş ikonlara yol açar."""
        for tus in ("file", "folder", "folderExpanded",
                    "rootFolder", "rootFolderExpanded", "fileExtensions"):
            self.assertIn(tus, self.tema, f"tema anahtarı eksik: {tus}")

    def test_mp_logoya_eslesir(self):
        """'.mp' uzantısı ve 'mathprog' dili logo ikonuna bağlanmalı."""
        logo = self.tema["iconDefinitions"]["_mp"]["iconPath"]
        self.assertIn("icon.png", logo)
        self.assertEqual(self.tema["fileExtensions"]["mp"], "_mp")
        self.assertEqual(self.tema["languageIds"]["mathprog"], "_mp")

    def test_yedekler_farkli_ikonlar(self):
        """Genel dosya/klasör yedekleri logodan ayrı ikonlar kullanmalı."""
        logo = self.tema["iconDefinitions"]["_mp"]["iconPath"]
        for ad in ("_file", "_folder", "_folderOpen"):
            self.assertNotEqual(self.tema["iconDefinitions"][ad]["iconPath"], logo)


class TestManifesto(unittest.TestCase):
    def test_tema_basvurusu_gecerli(self):
        pkg = _json_oku("package.json")
        konular = pkg["contributes"]["iconThemes"]
        self.assertEqual(konular[0]["id"], "mathprog-icons")
        yol = konular[0]["path"]
        self.assertTrue(os.path.isfile(os.path.join(EKLENTI, yol)),
                        f"manifesto tema yolunu göstermiyor: {yol}")

    def test_eklenti_ikonu_var(self):
        pkg = _json_oku("package.json")
        self.assertTrue(os.path.isfile(os.path.join(EKLENTI, pkg["icon"])))


if __name__ == "__main__":
    unittest.main()
