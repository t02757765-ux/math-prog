# Döngüler: dongu (koşullu) ve tekrar (sayaçlı)

# 1'den 100'e toplam
toplam = 0
i = 1
dongu i <= 100
    toplam = toplam + i
    i = i + 1
son
yaz "1..100 toplamı =", toplam

# tekrar: bloğu N kez çalıştırır
tekrar 3
    yildiz = "*" * 3
    yaz yildiz
son

# cik (break) ve devam (continue)
n = 0
dongu dogru
    n = n + 1
    eger n % 2 == 1
        devam        # tek sayıları atla
    son
    eger n > 10
        cik          # 10'u geçince dur
    son
    yaz n, "çift"
son

# İç içe döngüler: çarpım tablosu (ilk 5 satır)
a = 1
dongu a <= 5
    satir = ""
    b = 1
    dongu b <= 5
        satir = satir + yazi(a * b) + "\t"
        b = b + 1
    son
    yaz satir
    a = a + 1
son
