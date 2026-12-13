"""
Çizim (v0.3) — Matplotlib esintili grafikler.

İki çıktı kanalı:
    1. Ekrana çizim (Unicode):  ciz, cizNokta, cubuk
       — terminalde ve MathProg Studio'da aynı anda çalışır
    2. Dosyaya çizim (SVG):     cizKaydet / savefig
       — Matplotlib'deki savefig gibi, kaliteli vektör çıktı

Tasarım notları:
    * Örnekleme 97 nokta; kesinti (tanımsız/sonsuz) noktaları None
      olur ve eğri orada kırılır
    * Ekran grafiği sabit ölçüdedir (64×16) — test edilebilir çıktı
    * SVG çıktısı zaman damgası içermez — deterministiktir
"""

import math

from .errors import MathProgError

GENISLIK = 62      # çizim alanı genişliği (karakter)
YUKSEKLIK = 16     # çizim alanı yüksekliği (satır)
ETIKET = 8         # sol eksen etiketi genişliği


def ornekler(f, bas, bit, n=97):
    """f fonksiyonunu [bas, bit] aralığında n noktada örnekler.

    Dönen değer: [(x, y | None), ...] — None, o noktada tanımsızlık
    (kesinti, bölen sıfır, negatif karekök ...) olduğunu gösterir.
    """
    adim = (bit - bas) / (n - 1)
    noktalar = []
    for i in range(n):
        x = bas + i * adim
        try:
            y = f(x)
            y = float(y)
            if not math.isfinite(y):
                y = None
        except (ValueError, OverflowError, ZeroDivisionError, TypeError,
                MathProgError):
            # MathProgError: dilin kendi "sıfıra bölme" gibi çalışma zamanı
            # hataları — grafikte bu nokta kesinti sayılır, program durmaz
            y = None
        noktalar.append((x, y))
    return noktalar


def _alan_olcu(noktalar, x_min, x_max):
    """Y aralığını hesaplar (düz eğri için ±1 açma payıyla)."""
    ys = [y for _, y in noktalar if y is not None]
    if not ys:
        return -1.0, 1.0
    y_min, y_max = min(ys), max(ys)
    if y_min == y_max:
        return y_min - 1.0, y_max + 1.0
    bosluk = (y_max - y_min) * 0.05
    return y_min - bosluk, y_max + bosluk


def _sayi_etiketi(v):
    """Eksen etiketi: kısa ve okunur (ör. -2.5, 3, 1.25)."""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return f"{v:.4g}"


def _izgara_ciz(x_min, x_max, y_min, y_max, isaretler, baslik=None):
    """Ortak ızgara çizimi. isaretler: [(px, py, karakter), ...]"""
    g = [[" "] * GENISLIK for _ in range(YUKSEKLIK)]

    # Eksenler (boş hücrelerde görünür)
    if y_min <= 0 <= y_max:
        sifir_satir = int(round((y_max - 0) / (y_max - y_min) * (YUKSEKLIK - 1)))
        for px in range(GENISLIK):
            if g[sifir_satir][px] == " ":
                g[sifir_satir][px] = "-"
    if x_min <= 0 <= x_max:
        sifir_sutun = int(round((0 - x_min) / (x_max - x_min) * (GENISLIK - 1)))
        if sifir_sutun > 0:      # kenar sütunlarda sol ayraçla çakışmasın
            for py in range(YUKSEKLIK):
                if g[py][sifir_sutun] == " ":
                    g[py][sifir_sutun] = "|"

    # İşaretler eksenlerin ÜZERİNE biner
    for px, py, kr in isaretler:
        if 0 <= px < GENISLIK and 0 <= py < YUKSEKLIK:
            g[py][px] = kr

    # Satırları birleştir + sol etiketler
    satirlar = []
    etiket_satirlari = {0: y_max, YUKSEKLIK // 2: (y_min + y_max) / 2,
                        YUKSEKLIK - 1: y_min}
    for py in range(YUKSEKLIK):
        etiket = _sayi_etiketi(etiket_satirlari[py]) if py in etiket_satirlari else ""
        satirlar.append(f"{etiket:>{ETIKET}}|" + "".join(g[py]))

    alt = " " * ETIKET + "+" + "-" * GENISLIK
    satirlar.append(alt)
    sol = _sayi_etiketi(x_min)
    sag = _sayi_etiketi(x_max)
    satirlar.append(" " * (ETIKET + 1) + sol + " " * max(1, GENISLIK - len(sol) - len(sag)) + sag)

    if baslik:
        bos = ETIKET + 1 + GENISLIK
        satirlar.insert(0, baslik.center(bos))
    return "\n".join(satirlar)


def ciz_ekran(noktalar, baslik=None):
    """Çizgi grafiği: eğri '#' işaretleriyle çizilir."""
    gecerli = [(x, y) for x, y in noktalar if y is not None]
    if not gecerli:
        return "(grafik: çizilecek geçerli nokta yok)"
    x_min = noktalar[0][0]
    x_max = noktalar[-1][0]
    y_min, y_max = _alan_olcu(noktalar, x_min, x_max)
    isaretler = []
    for x, y in gecerli:
        px = int(round((x - x_min) / (x_max - x_min) * (GENISLIK - 1))) if x_max != x_min else 0
        py = int(round((y_max - y) / (y_max - y_min) * (YUKSEKLIK - 1)))
        isaretler.append((px, py, "#"))
    return _izgara_ciz(x_min, x_max, y_min, y_max, isaretler, baslik)


def ciz_nokta_ekran(xs, ys, baslik=None):
    """Serpme (scatter) grafiği: noktalar '*' ile işaretlenir."""
    ciftler = [(x, y) for x, y in zip(xs, ys)]
    if not ciftler:
        return "(grafik: çizilecek nokta yok)"
    xs2 = [x for x, _ in ciftler]
    ys2 = [y for _, y in ciftler]
    x_min, x_max = min(xs2), max(xs2)
    y_min, y_max = min(ys2), max(ys2)
    if x_min == x_max:
        x_min, x_max = x_min - 1, x_max + 1
    if y_min == y_max:
        y_min, y_max = y_min - 1, y_max + 1
    b_x = (x_max - x_min) * 0.05
    b_y = (y_max - y_min) * 0.05
    x_min, x_max = x_min - b_x, x_max + b_x
    y_min, y_max = y_min - b_y, y_max + b_y
    isaretler = []
    for x, y in ciftler:
        px = int(round((x - x_min) / (x_max - x_min) * (GENISLIK - 1)))
        py = int(round((y_max - y) / (y_max - y_min) * (YUKSEKLIK - 1)))
        isaretler.append((px, py, "*"))
    return _izgara_ciz(x_min, x_max, y_min, y_max, isaretler, baslik)


def cubuk_ekran(degerler, baslik=None):
    """Sütun (bar) grafiği: her değer için bir sütun, '#' ile."""
    if not degerler:
        return "(grafik: çizilecek değer yok)"
    y_min = min(min(degerler), 0)
    y_max = max(max(degerler), 0)
    if y_min == y_max:
        y_max = y_min + 1
    b = (y_max - y_min) * 0.05
    y_min, y_max = y_min - b, y_max + b
    # Her sütun 2 karakter genişlik: "# "
    toplam = len(degerler) * 2 - 1
    isaretler = []
    for k, v in enumerate(degerler):
        px_base = k * 2
        py = int(round((y_max - v) / (y_max - y_min) * (YUKSEKLIK - 1)))
        sifir = int(round((y_max - 0) / (y_max - y_min) * (YUKSEKLIK - 1)))
        if v >= 0:
            for sat in range(py, sifir + 1):
                isaretler.append((px_base, sat, "#"))
        else:
            for sat in range(sifir, py + 1):
                isaretler.append((px_base, sat, "#"))
    # Genişlik toplam'a göre ölçekle (GENISLIK'e sığdır)
    if toplam > GENISLIK - 1:
        olcek = (GENISLIK - 1) / toplam
        isaretler = [(int(round(px * olcek)), py, kr) for px, py, kr in isaretler]
    x_min, x_max = 0, max(1, toplam)
    return _izgara_ciz(x_min, x_max, y_min, y_max, isaretler, baslik)


# ---- SVG (savefig) ----------------------------------------------------

def svg_yaz(noktalar, yol, baslik=None):
    """Çizgi grafiğini SVG dosyasına yazar (savefig); yol döner."""
    gecerli = [(x, y) for x, y in noktalar if y is not None]
    if not gecerli:
        raise ValueError("grafik için çizilecek geçerli nokta yok")
    G, Y = 640, 400
    sol, sag, ust, alt = 70, 30, 50, 50
    x_min, x_max = noktalar[0][0], noktalar[-1][0]
    y_min, y_max = _alan_olcu(noktalar, x_min, x_max)

    def sx(x):
        return sol + (x - x_min) / (x_max - x_min) * (G - sol - sag)

    def sy(y):
        return ust + (y_max - y) / (y_max - y_min) * (Y - ust - alt)

    nokta_str = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in gecerli)
    parcalar = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{G}" height="{Y}" '
        f'viewBox="0 0 {G} {Y}">',
        f'<rect width="{G}" height="{Y}" fill="#f7f8ff"/>',
    ]
    if baslik:
        parcalar.append(f'<text x="{G / 2:.0f}" y="30" text-anchor="middle" '
                        f'font-family="Segoe UI, sans-serif" font-size="18" '
                        f'fill="#232664">{baslik}</text>')
    # Eksenler
    parcalar.append(f'<line x1="{sol}" y1="{Y - alt}" x2="{G - sag}" '
                    f'y2="{Y - alt}" stroke="#9aa0c3" stroke-width="2"/>')
    parcalar.append(f'<line x1="{sol}" y1="{ust}" x2="{sol}" '
                    f'y2="{Y - alt}" stroke="#9aa0c3" stroke-width="2"/>')
    # Eğri
    parcalar.append(f'<polyline points="{nokta_str}" fill="none" '
                    f'stroke="#232664" stroke-width="2.5" '
                    f'stroke-linejoin="round"/>')
    # Eksen etiketleri
    parcalar.append(f'<text x="{sol}" y="{Y - alt + 24}" font-family="Consolas, monospace" '
                    f'font-size="13" fill="#4a4f7a">{_sayi_etiketi(x_min)}</text>')
    parcalar.append(f'<text x="{G - sag}" y="{Y - alt + 24}" text-anchor="end" '
                    f'font-family="Consolas, monospace" font-size="13" '
                    f'fill="#4a4f7a">{_sayi_etiketi(x_max)}</text>')
    parcalar.append(f'<text x="{sol - 8}" y="{ust + 10}" text-anchor="end" '
                    f'font-family="Consolas, monospace" font-size="13" '
                    f'fill="#4a4f7a">{_sayi_etiketi(y_max)}</text>')
    parcalar.append(f'<text x="{sol - 8}" y="{Y - alt}" text-anchor="end" '
                    f'font-family="Consolas, monospace" font-size="13" '
                    f'fill="#4a4f7a">{_sayi_etiketi(y_min)}</text>')
    parcalar.append("</svg>")

    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(parcalar) + "\n")
    return yol


# =========================================================================
# v0.5 — Histogram + 3B tel kafes yüzey + 3B serpme (SVG)
# =========================================================================

def histogram_ekran(veri, bolme=6, baslik=None):
    """Veriye ait ASCII histogram — ekrana çubuklar."""
    veri = sorted(float(v) for v in veri)
    if len(veri) < 2:
        raise ValueError("histogram için en az 2 veri noktası gerekli")
    bolme = max(1, min(int(bolme), 20))
    a, b = veri[0], veri[-1]
    if a == b:
        a, b = a - 0.5, b + 0.5
    aralik = (b - a) / bolme
    sayim = [0] * bolme
    for v in veri:
        i = min(int((v - a) / aralik), bolme - 1)
        sayim[i] += 1
    en_cok = max(sayim) or 1
    satirlar = []
    if baslik:
        satirlar.append(baslik)
    for i in range(bolme - 1, -1, -1):
        uzunluk = int(sayim[i] / en_cok * 40)
        alt = a + i * aralik
        ust = alt + aralik
        satirlar.append(f"{_sayi_etiketi(alt):>10} | {'#' * uzunluk}")
    satirlar.append(" " * 11 + "+" + "-" * 42)
    satirlar.append(f"{'':>10} 0{'':>8}{_sayi_etiketi(en_cok):>10}  (frekans)")
    return "\n".join(satirlar)


def histogram_svg(veri, bolme=6, yol="histogram.svg", baslik=None):
    """Histogram SVG — matplotlib hist() benzeri."""
    veri = sorted(float(v) for v in veri)
    if len(veri) < 2:
        raise ValueError("histogram için en az 2 veri noktası gerekli")
    bolme = max(1, min(int(bolme), 60))
    a, b = veri[0], veri[-1]
    if a == b:
        a, b = a - 0.5, b + 0.5
    aralik = (b - a) / bolme
    sayim = [0] * bolme
    for v in veri:
        i = min(int((v - a) / aralik), bolme - 1)
        sayim[i] += 1
    en_cok = max(sayim) or 1
    G, Y = 640, 400
    sol, sag, ust, alt = 70, 30, 50, 50
    parcalar = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{G}" height="{Y}" '
        f'viewBox="0 0 {G} {Y}">',
        f'<rect width="{G}" height="{Y}" fill="#f7f8ff"/>',
    ]
    if baslik:
        parcalar.append(f'<text x="{G / 2:.0f}" y="30" text-anchor="middle" '
                        f'font-family="Segoe UI, sans-serif" font-size="18" '
                        f'fill="#232664">{baslik}</text>')
    genislik = (G - sol - sag) / bolme
    for i, s in enumerate(sayim):
        h = (s / en_cok) * (Y - ust - alt)
        x = sol + i * genislik
        y = Y - alt - h
        parcalar.append(
            f'<rect x="{x + 1:.1f}" y="{y:.1f}" width="{genislik - 2:.1f}" '
            f'height="{h:.1f}" fill="#4a5fd4" stroke="#232664"/>')
    parcalar.append(f'<line x1="{sol}" y1="{Y - alt}" x2="{G - sag}" '
                    f'y2="{Y - alt}" stroke="#9aa0c3" stroke-width="2"/>')
    parcalar.append(f'<line x1="{sol}" y1="{ust}" x2="{sol}" y2="{Y - alt}" '
                    f'stroke="#9aa0c3" stroke-width="2"/>')
    parcalar.append("</svg>")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(parcalar) + "\n")
    return yol


def _izdusum(x, y, z, aci=32.0, egim=26.0):
    """İzometrik projeksiyon: (x, y, z) → (ekran x, ekran y, derinlik)."""
    ca, sa = math.cos(math.radians(aci)), math.sin(math.radians(aci))
    xr = x * ca - y * sa
    yr = x * sa + y * ca
    ce, se = math.cos(math.radians(egim)), math.sin(math.radians(egim))
    return xr, yr * se - z * ce, yr * ce + z * se


def _olcek_hazirla(noktalar, G, Y, sol, sag, ust, alt):
    xs = [p[0] for p in noktalar]
    ys = [p[1] for p in noktalar]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)
    if x_min == x_max:
        x_min, x_max = x_min - 1, x_max + 1
    if y_min == y_max:
        y_min, y_max = y_min - 1, y_max + 1
    olcek = min((G - sol - sag) / (x_max - x_min),
                (Y - ust - alt) / (y_max - y_min))

    def sx(x):
        return sol + (x - x_min) * olcek + (G - sol - sag
                                            - (x_max - x_min) * olcek) / 2

    def sy(y):
        return Y - alt - ((y - y_min) * olcek) - (Y - ust - alt
                                                  - (y_max - y_min) * olcek) / 2

    return sx, sy


def yuzey_svg(z_satirlar, xs, ys, yol="yuzey.svg", baslik=None):
    """3B tel kafes yüzey (plot_surface benzeri) → SVG.

    z_satirlar[i][j] = f(xs[j], ys[i]) — satırlar y'ye, sütunlar x'e göre.
    """
    if len(ys) != len(z_satirlar) or not z_satirlar:
        raise ValueError("yuzey: z satırları y listesiyle eşleşmeli")
    G, Y = 720, 520
    sol, sag, ust, alt = 40, 40, 55, 40
    noktalar = []
    for i, yv in enumerate(ys):
        for j, xv in enumerate(xs):
            z = float(z_satirlar[i][j])
            if z == z and abs(z) != float("inf"):
                noktalar.append(_izdusum(float(xv), float(yv), z))
    if not noktalar:
        raise ValueError("yuzey: çizilecek geçerli nokta yok")
    sx, sy = _olcek_hazirla(noktalar, G, Y, sol, sag, ust, alt)

    cizgiler = []   # (derinlik, [(x, y), ...])
    for i, yv in enumerate(ys):
        satir = []
        for j, xv in enumerate(xs):
            z = float(z_satirlar[i][j])
            if z == z and abs(z) != float("inf"):
                px, py, dz = _izdusum(float(xv), float(yv), z)
                satir.append((sx(px), sy(py), dz))
        if len(satir) > 1:
            cizgiler.append((sum(p[2] for p in satir) / len(satir), satir))
    for j, xv in enumerate(xs):
        sutun = []
        for i, yv in enumerate(ys):
            z = float(z_satirlar[i][j])
            if z == z and abs(z) != float("inf"):
                px, py, dz = _izdusum(float(xv), float(yv), z)
                sutun.append((sx(px), sy(py), dz))
        if len(sutun) > 1:
            cizgiler.append((sum(p[2] for p in sutun) / len(sutun), sutun))
    cizgiler.sort(key=lambda c: -c[0])      # uzaktan yakına (boya sırası)

    parcalar = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{G}" height="{Y}" '
        f'viewBox="0 0 {G} {Y}">',
        f'<rect width="{G}" height="{Y}" fill="#f7f8ff"/>',
    ]
    if baslik:
        parcalar.append(f'<text x="{G / 2:.0f}" y="34" text-anchor="middle" '
                        f'font-family="Segoe UI, sans-serif" font-size="18" '
                        f'fill="#232664">{baslik}</text>')
    for _, satir in cizgiler:
        nokta_str = " ".join(f"{px:.1f},{py:.1f}" for px, py, _ in satir)
        parcalar.append(f'<polyline points="{nokta_str}" fill="none" '
                        f'stroke="#4a5fd4" stroke-width="1.4" '
                        f'stroke-opacity="0.75"/>')
    parcalar.append("</svg>")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(parcalar) + "\n")
    return yol


def nokta3d_svg(xs, ys, zs, yol="nokta3d.svg", baslik=None):
    """3B serpme grafiği (scatter3D benzeri) → SVG; derinlik sıralı."""
    if not (len(xs) == len(ys) == len(zs)) or not xs:
        raise ValueError("nokta3d: x, y, z listeleri eşit uzunlukta olmalı")
    G, Y = 720, 520
    sol, sag, ust, alt = 40, 40, 55, 40
    noktalar = [_izdusum(float(a), float(b), float(c))
                for a, b, c in zip(xs, ys, zs)]
    sx, sy = _olcek_hazirla(noktalar, G, Y, sol, sag, ust, alt)
    parcalar = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{G}" height="{Y}" '
        f'viewBox="0 0 {G} {Y}">',
        f'<rect width="{G}" height="{Y}" fill="#f7f8ff"/>',
    ]
    if baslik:
        parcalar.append(f'<text x="{G / 2:.0f}" y="34" text-anchor="middle" '
                        f'font-family="Segoe UI, sans-serif" font-size="18" '
                        f'fill="#232664">{baslik}</text>')
    sirali = sorted(noktalar, key=lambda p: -p[2])   # uzaktan yakına
    for px, py, _ in sirali:
        parcalar.append(f'<circle cx="{sx(px):.1f}" cy="{sy(py):.1f}" r="5" '
                        f'fill="#4a5fd4" fill-opacity="0.8" '
                        f'stroke="#232664"/>')
    parcalar.append("</svg>")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(parcalar) + "\n")
    return yol
