"""
MathProg Studio — tarayıcı tabanlı mini IDE.

Kendi editörümüz: logo, kod editörü, çalıştır düğmesi ve çıktı penceresi.
Yerel sunucu olarak çalışır; MathProg kodunu tarayıcıdan yürütür.

    python -m mathprog --studio          # http://localhost:8787
    python -m mathprog --studio 9000     # farklı port
"""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from . import __version__
from .cli import execute
from .errors import MathProgError

# Logo dosyası (repo içindeki assets/logo.png) — yoksa SVG mark kullanılır
_ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
_LOGO_YOLU = os.path.join(_ASSETS, "logo.png")

# Logodaki tasarımın vektör markası (öz-yeterli — assets olmasa da görünür)
_MARK_SVG = """<svg viewBox="0 0 512 512" width="44" height="44" aria-hidden="true">
<rect width="512" height="512" rx="110" fill="#232664"/>
<path d="M 196 402 C 236 414 252 392 250 356 C 247 300 233 246 252 196
C 268 154 310 122 336 140" fill="none" stroke="#40e0d3" stroke-width="38"
stroke-linecap="round"/><circle cx="356" cy="152" r="25" fill="#f6b93b"/>
<path d="M 246 348 C 212 348 214 380 182 388 C 214 396 212 428 246 428"
fill="none" stroke="#40e0d3" stroke-width="32" stroke-linecap="round"/>
<path d="M 266 348 C 300 348 298 380 330 388 C 298 396 300 428 266 428"
fill="none" stroke="#40e0d3" stroke-width="32" stroke-linecap="round"/>
</svg>"""

ORNEKLER = {
    "Merhaba": 'yaz "Merhaba, MathProg!"\nyaz 2 ^ 10\nyaz pi',
    "Sembolik türev": "f = turev(x^3 - 2x)\nyaz f\nyaz f(2)",
    "Denklem + acikla": "acikla 2x + 3 = 7",
    "Kesin kesirler": "yaz kesir(1,3) + kesir(1,6)\nyaz sadelestir((x^2 - 1)/(x - 1))",
    "Faktöriyel": "fonk fakt(n)\n eger n <= 1\n  dondur 1\n son\n dondur n * fakt(n - 1)\nson\nyaz fakt(10)",
}


def kod_calistir(kaynak):
    """MathProg kodunu çalıştırır; sözlük döndürür (test edilebilir API)."""
    cikti = []

    def out(metin, end="\n"):
        cikti.append(metin + end)

    try:
        execute(kaynak, filename="<studio>", input_fn=lambda _p="": "", output_fn=out)
        return {"hata": None, "cikti": "".join(cikti)}
    except MathProgError as e:
        return {"hata": str(e), "cikti": "".join(cikti)}


def _sayfa():
    """Studio'nun tek sayfalık arayüzü (logo + editör + çıktı)."""
    ornek_secenekleri = "\n".join(
        f'<option value="{ad}">{ad}</option>' for ad in ORNEKLER)
    ornek_json = json.dumps(ORNEKLER, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MathProg Studio</title>
<style>
  :root {{
    --lacivert: #232664; --turkuaz: #40e0d3; --altin: #f6b93b;
    --koyu: #1b1d4a; --yazi: #e8e9f6;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Segoe UI', system-ui, sans-serif;
    background: linear-gradient(160deg, var(--koyu), var(--lacivert));
    color: var(--yazi); min-height: 100vh; display: flex; flex-direction: column;
  }}
  header {{
    display: flex; align-items: center; gap: 14px;
    padding: 18px 26px; border-bottom: 1px solid rgba(64,224,211,.25);
  }}
  header .logo {{ width: 46px; height: 46px; border-radius: 12px;
    box-shadow: 0 4px 18px rgba(64,224,211,.35); }}
  header h1 {{ font-size: 1.35rem; font-weight: 650; letter-spacing: .3px; }}
  header h1 span {{ color: var(--turkuaz); }}
  header .surum {{ margin-left: auto; font-size: .8rem; opacity: .6; }}
  main {{
    flex: 1; display: grid; grid-template-columns: 1fr 1fr; gap: 18px;
    padding: 22px 26px; max-width: 1500px; width: 100%; margin: 0 auto;
  }}
  @media (max-width: 900px) {{ main {{ grid-template-columns: 1fr; }} }}
  .panel {{
    background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.1);
    border-radius: 14px; display: flex; flex-direction: column; overflow: hidden;
  }}
  .panel .baslik {{
    padding: 11px 16px; font-size: .82rem; font-weight: 600;
    letter-spacing: .8px; text-transform: uppercase; opacity: .75;
    border-bottom: 1px solid rgba(255,255,255,.08);
    display: flex; align-items: center; gap: 10px;
  }}
  textarea {{
    flex: 1; min-height: 380px; resize: none; border: 0; outline: none;
    background: rgba(12,14,42,.55); color: var(--turkuaz);
    font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace;
    font-size: 15px; line-height: 1.65; padding: 16px;
  }}
  #cikti {{
    flex: 1; min-height: 380px; padding: 16px; overflow: auto;
    background: rgba(12,14,42,.55); white-space: pre-wrap;
    font-family: 'JetBrains Mono', 'Fira Code', Consolas, monospace;
    font-size: 15px; line-height: 1.65;
  }}
  #cikti.hata {{ color: #ff8fa3; }}
  .araclar {{ display: flex; gap: 10px; align-items: center; margin-left: auto; }}
  button, select {{
    border: 0; border-radius: 9px; padding: 8px 16px; font-size: .86rem;
    font-weight: 600; cursor: pointer; transition: transform .08s, opacity .2s;
  }}
  button:active {{ transform: scale(.96); }}
  .btn-calistir {{ background: var(--turkuaz); color: #10233f; }}
  .btn-sade {{ background: rgba(255,255,255,.12); color: var(--yazi); }}
  select {{ background: rgba(255,255,255,.12); color: var(--yazi); }}
  .ipucu {{ font-size: .78rem; opacity: .55; padding: 10px 16px 14px; }}
  kbd {{
    background: rgba(255,255,255,.15); border-radius: 5px; padding: 1px 7px;
    font-size: .75rem;
  }}
</style>
</head>
<body>
<header>
  <img class="logo" src="/logo.png" alt="MathProg"
       onerror="this.outerHTML = `{_MARK_SVG.replace(chr(10), ' ')}`">
  <h1>Math<span>Prog</span> Studio</h1>
  <div class="surum">v{__version__}</div>
</header>
<main>
  <section class="panel">
    <div class="baslik">
      Kod
      <div class="araclar">
        <select id="ornek" onchange="ornekYukle(this.value)">
          <option value="">Örnek seç…</option>
          {ornek_secenekleri}
        </select>
        <button class="btn-sade" onclick="temizle()">Temizle</button>
        <button class="btn-calistir" onclick="calistir()">▶ Çalıştır</button>
      </div>
    </div>
    <textarea id="editor" spellcheck="false"># MathProg Studio'ya hoş geldiniz!
# Ctrl+Enter ile çalıştırabilirsiniz.

fonk fib(n)
    eger n <= 1
        dondur n
    son
    dondur fib(n - 1) + fib(n - 2)
son

tekrar 8
    yaz fib(10)
son

acikla 2x + 3 = 7</textarea>
    <div class="ipucu"><kbd>Ctrl</kbd>+<kbd>Enter</kbd> çalıştırır ·
      Türkçe/İngilizce anahtar kelimeler · sembolik: <code>turev</code>,
      <code>coz</code>, <code>acikla</code></div>
  </section>
  <section class="panel">
    <div class="baslik">Çıktı</div>
    <div id="cikti">Hazır. Kodu çalıştırın…</div>
  </section>
</main>
<script>
  const ORNEKLER = {ornek_json};
  function temizle() {{ document.getElementById('editor').value = '';
    document.getElementById('cikti').textContent = 'Temizlendi.'; }}
  function ornekYukle(ad) {{
    if (ad) document.getElementById('editor').value = ORNEKLER[ad];
  }}
  async function calistir() {{
    const kod = document.getElementById('editor').value;
    const c = document.getElementById('cikti');
    c.textContent = 'Çalışıyor…'; c.classList.remove('hata');
    try {{
      const r = await fetch('/run', {{ method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ kod }}) }});
      const v = await r.json();
      if (v.hata) {{ c.textContent = (v.cikti ? v.cikti + '\\n' : '') + v.hata;
        c.classList.add('hata'); }}
      else {{ c.textContent = v.cikti || '(çıktı yok)'; }}
    }} catch (e) {{
      c.textContent = 'Sunucuya ulaşılamadı: ' + e; c.classList.add('hata');
    }}
  }}
  document.getElementById('editor').addEventListener('keydown', (e) => {{
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {{ e.preventDefault(); calistir(); }}
  }});
</script>
</body>
</html>"""


class _Handler(BaseHTTPRequestHandler):
    """Basit HTTP işleyicisi: / (sayfa), /logo.png, /run (kod çalıştır)."""

    def log_message(self, *args):  # sunucu sessiz
        pass

    def _gonder(self, kod, icerik, tur="text/html; charset=utf-8"):
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(icerik)))
        self.end_headers()
        self.wfile.write(icerik)

    def do_GET(self):
        if self.path.startswith("/logo.png") and os.path.exists(_LOGO_YOLU):
            with open(_LOGO_YOLU, "rb") as f:
                self._gonder(200, f.read(), "image/png")
            return
        self._gonder(200, _sayfa().encode("utf-8"))

    def do_POST(self):
        if self.path == "/run":
            uzunluk = int(self.headers.get("Content-Length", 0))
            try:
                veri = json.loads(self.rfile.read(uzunluk) or b"{}")
                sonuc = kod_calistir(veri.get("kod", ""))
            except (json.JSONDecodeError, ValueError):
                sonuc = {"hata": "geçersiz istek", "cikti": ""}
            self._gonder(200, json.dumps(sonuc, ensure_ascii=False).encode("utf-8"),
                         "application/json; charset=utf-8")
            return
        self._gonder(404, b"bulunamadi")


def serve(port=8787):
    """Studio'yu başlatır (0.0.0.0 — canlı önizleme için)."""
    sunucu = HTTPServer(("0.0.0.0", port), _Handler)
    print(f"MathProg Studio çalışıyor: http://localhost:{port}")
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        print("\nStudio kapatıldı.")
    return 0
