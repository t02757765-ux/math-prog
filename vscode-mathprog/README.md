# MathProg — VS Code Eklentisi

`.mp` dosyaları için MathProg desteği:

- 🎨 **Söz dizimi renklendirme** — Türkçe/İngilizce anahtar kelimeler, sembolik
  formlar (`turev`, `coz`, `acikla` ...), sayılar, metinler, yorumlar
- 🔣 **Otomatik parantez/tırnak** kapatma
- 🖼️ **Logo** — uzantı simgesi ve (isteğe bağlı) dosya simgesi teması

## Kurulum (geliştirme modu)

1. VS Code'da bu klasörü (`vscode-mathprog/`) açın
2. `F5` tuşuna basın (Extension Development Host açılır)
3. Açılan pencerede herhangi bir `.mp` dosyası açın — renklendirme ve logo görünür

## Kalıcı kurulum

> ⚠️ **Önemli:** `vsce package` komutunu **bu klasörün içinde** (`vscode-mathprog/`)
> çalıştırın. Depo kökünde (`math-prog/`) çalıştırırsanız
> `ERROR Extension manifest not found` hatası alırsınız — çünkü eklentinin
> `package.json`'ı bu klasörün içindedir.

```powershell
# Windows (PowerShell) — depo kökünden:
cd vscode-mathprog
npm install -g @vscode/vsce     # bir kez
vsce package                    # mathprog-0.2.1.vsix üretir (bu klasörde)
code --install-extension .\mathprog-0.2.1.vsix
```

```bash
# macOS / Linux — depo kökünden:
cd vscode-mathprog
npm install -g @vscode/vsce     # bir kez
vsce package                    # mathprog-0.2.1.vsix üretir (bu klasörde)
code --install-extension ./mathprog-0.2.1.vsix
```

## Dosya simgesi (isteğe bağlı)

`.mp` dosyaları Gezgin'de MathProg logosuyla görünsün isterseniz
`settings.json` içine ekleyin:

```json
"workbench.iconTheme": "mathprog-icons"
```

Tema, `.mp` dosyalarına **logoyu** verir; diğer dosyalar ve klasörler kendi
yedek ikonlarını kullanır (boş ikon kalmaz). İkon yolları `mathprog-icon-theme.json`
içinde **tema dosyasına göre** çözümlenir — bu bütünlük `tests/test_vscode_theme.py`
ile korunur.

## Sözdizimi kapsamı

| Renk | Kapsam |
|------|--------|
| Kontrol anahtar kelimeleri | `yaz`, `eger`, `dongu`, `fonk`, `acikla` ... |
| Sembolik formlar | `turev`, `integral`, `coz`, `sadelestir` ... |
| Matematik fonksiyonları | `karekok`, `sin`, `ln`, `yuvarla` ... |
| Sabitler | `pi`, `e`, `tau`, `dogru`, `yanlis` |
