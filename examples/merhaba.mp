# MathProg'e hoş geldiniz!
# Bu dosya dilin temel özelliklerini tanıtır.

isim = "Dünya"
yaz "Merhaba, " + isim + "!"

# Aritmetik operatörler: + - * / % ^
a = 6
b = 7
yaz a, "x", b, "=", a * b
yaz "10'un karekökü:", karekok(10)
yaz "2'nin 10. kuvveti:", 2 ^ 10
yaz "17'nin 5'e bölümünden kalan:", 17 % 5

# Metinler de birleşir ve çoğaltılır
yaz "a" + "b" + "c"
yaz "ha" * 3

# Sabitler
yaz "pi sayısı:", pi
yaz "e sayısı:", e

# Fonksiyon çağrıları ve yuvarlama
yaz "sin(pi/6) =", yuvarla(sin(pi / 6), 3)
yaz "min(3, 1, 2) =", min(3, 1, 2)
