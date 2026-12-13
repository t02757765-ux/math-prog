# ileri2.mp — limit, taylor, laplace, 3. derece, 2. mertebe Dİ (v0.5)

# --- Maxima 'limit': tek taraflı + sonsuz ---
yaz "limit sin(x)/x:", limit(sin(x)/x, x, 0)
yaz "1/x, x → 0 sağdan:", limit(1/x, x, 0, "sag")
yaz "lider katsayı:", limit((2*x^2 + 1)/(x^2 - 1), x, sonsuz)

# --- Taylor/Maclaurin açılımı ---
yaz "sin(x) →", taylor(sin(x), x, 0, 5)
yaz "cos(x) →", taylor(cos(x), x, 0, 4)

# --- Laplace dönüşümü ---
yaz "L{t^2} =", laplace(t^2, t, s)
yaz "L{sin(3t)} =", laplace(sin(3*t), t, s)
yaz "L{e^2t} =", laplace(exp(2*t), t, s)

# --- 3. derece denklem (Cardano) ---
yaz coz(x^3 - 6*x^2 + 11*x - 6 = 0)

# --- 2. mertebe diferansiyel denklemler ---
yaz dcoz(turev(turev(y)) + y = 0, y)          # salınım
yaz dcoz(turev(turev(y)) - 3*turev(y) + 2*y = 0, y)

# --- Özel fonksiyonlar ---
yaz "gamma(5) =", gamma(5), " lambertW(1) =", lambertW(1)
yaz "asallar:", asallar(30)

# --- 3B grafik (SVG kaydeder) ---
yaz yuzeyKaydet(sin(x)*cos(y), -3, 3, -3, 3, "yuzey.svg", "z = sin(x)cos(y)")
