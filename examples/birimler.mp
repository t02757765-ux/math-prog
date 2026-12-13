# birimler.mp — Birim cebri ve boyut analizi (v0.5)

# --- MATLAB/Wolfram tarzı bitişik yazım ---
yol = 120 km
zaman = 1.5 sa
yaz "hiz =", yol / zaman            # 80 km/sa

# --- Birim dönüşümü ---
yaz "m/s olarak:", donustur(yol / zaman, "m/s")
yaz "km/saat:", donustur(yol / zaman, "km/saat")

# --- Uyumlu birimler toplanır ---
yaz 5 kg + 500 gram
yaz 1 km + 1 metre

# --- Çarpım ve bölme birimleri birleştirir ---
alan = 2 metre * 3 metre
yaz "alan =", alan
yaz "hacim =", alan * 2 metre

# --- Kıyaslama ---
yaz 100 km / 2 sa < 60 km/sa

# --- Kullanılabilir birimler ---
yaz birimListesi()
