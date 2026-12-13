# Denklem çözme — coz()
# Hem sonucu görün hem de acikla ile adım adım çözümü izleyin.

yaz "2x + 3 = 7  ->", coz(2x + 3 = 7)
yaz "x^2 = 4     ->", coz(x^2 = 4)
yaz "x^2 - 5x + 6 = 0  ->", coz(x^2 - 5x + 6 = 0)

yaz ""
yaz "=== Adım adım çözüm ==="
acikla 2x + 3 = 7

yaz ""
acikla x^2 - 5x + 6 = 0

# Çözüm kümesini programda kullanın
c = coz(3x - 9 = 0)
yaz "çözüm:", c
