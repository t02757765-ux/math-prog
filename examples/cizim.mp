# cizim.mp — MathProg ile grafik (v0.3)
# Matplotlib tadı: ciz / cizNokta / cubuk / cizKaydet

# Ekran çizimi: y = x^2 parabolü
ciz(x^2, -3, 3, "y = x^2")

# Fonksiyon da çizilebilir
fonk kare(x) = x ^ 2
ciz(kare, -2, 2)

# Kesintili eğri: sin(x)/x — x=0'da tanımsız, program durmaz
ciz(sin(x)/x, -10, 10, "sinc")

# Serpme grafiği (scatter)
cizNokta(matris(1, 2, 3, 4, 5), matris(1, 4, 2, 8, 5), "serpme")

# Sütun grafiği (bar)
cubuk(matris(3, 7, 5, 9, 4), "notlar")

# Kalıcı çıktı: SVG dosyasına kaydet (savefig gibi)
yaz cizKaydet(kare, -3, 3, "grafik.svg", "y = x^2")
