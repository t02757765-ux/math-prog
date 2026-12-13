# Etkileşimli örnek: 'oku' ile kullanıcıdan girdi alınır.
# Çalıştırma:  python -m mathprog examples/etkilesimli.mp

oku "Adınız nedir? ", isim
yaz "Merhaba, " + isim + "!"

oku "Bir sayı girin: ", sayi
yaz yazi(sayi) + " sayısının karesi: " + yazi(sayi ^ 2)
yaz yazi(sayi) + " sayısının karekökü: " + yazi(yuvarla(karekok(sayi), 4))
