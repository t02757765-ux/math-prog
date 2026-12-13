# Fonksiyon tanımları: iki biçim de desteklenir.

# 1) Tek satırık gövde:  fonk AD(parametreler) = ifade
fonk kare(x) = x ^ 2
fonk topla(a, b) = a + b

# 2) Blok gövde:  fonk AD(parametreler) ... son  (dondur ile çıkış)
fonk faktoriyel(n)
    eger n <= 1
        dondur 1
    son
    dondur n * faktoriyel(n - 1)   # özyineleme (recursion)
son

yaz "kare(5) =", kare(5)
yaz "topla(3, 4) =", topla(3, 4)
yaz "5! =", faktoriyel(5)
yaz "10! =", faktoriyel(10)

# Fonksiyonlar değer döndürmeyebilir; o zaman 'bos' döner.
fonk selamla(ad)
    yaz "Merhaba,", ad
son
selamla("MathProg")
