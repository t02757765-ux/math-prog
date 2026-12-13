# Koşullar: eger ... degilse eger ... degilse ... son

sayi = -7

eger sayi > 0
    yaz sayi, "pozitiftir"
degilse eger sayi == 0
    yaz "sayı sıfırdır"
degilse
    yaz sayi, "negatiftir"
son

# Mantık operatörleri: ve, veya, degil
x = 12
eger x % 3 == 0 ve x % 4 == 0
    yaz x, "hem 3'e hem 4'e tam bölünür"
son

eger x < 0 veya x > 10
    yaz x, "0 ile 10 arasında değil"
son

eger degil (x == 12)
    yaz "bu satır çalışmaz"
degilse
    yaz "x gerçekten 12"
son

# Karşılaştırmalar zincirlenmez; 've' ile birleştirin.
#   0 < x < 20   YANLIŞ yazım  ->  (0 < x) ve (x < 20)  DOĞRU
eger (0 < x) ve (x < 20)
    yaz x, "0 ile 20 arasında"
son
