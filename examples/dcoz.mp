# dcoz.mp — Wolfram Alpha tadında sembolik + sayısal analiz (v0.4)

# --- D[f, x]: kısmi türev + türev sırası ---
yaz "d/dx (x^2 * y) =", kismiTurev(x^2 * y, x)
yaz "d^2/dx^2 (x^5) =", turev(x^5, x, 2)

# --- Gradient ---
yaz gradyan(x^2 + 2*y)

# --- FindRoot: sayısal kök ---
yaz "cos(x) = x kökü:", kokBul(cos(x) - x, 1)

# --- NIntegrate: sayısal integral ---
yaz "0..3 arası x^2 integrali:", sayisalIntegral(x^2, 0, 3)

# --- Sum / Product: seriler ---
yaz "1^2+...+10^2 =", toplam(i^2, i, 1, 10)
yaz "5! (carpim ile) =", carpim(i, i, 1, 5)

# --- DSolve: diferansiyel denklemler ---
yaz dcoz(turev(y) = x^2, y)        # y' = x^2
yaz dcoz(turev(y) = 2*x*y, y)      # y' = 2xy (ayrışabilir)
yaz dcoz(turev(y) = sin(x), y)     # y' = sin(x)
