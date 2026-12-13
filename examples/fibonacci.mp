# Fibonacci serisi — hem özyinelemeli hem döngüsel

# Özyinelemeli tanım
fonk fib(n)
    eger n <= 1
        dondur n
    son
    dondur fib(n - 1) + fib(n - 2)
son

yaz "İlk 15 Fibonacci sayısı (özyineleme):"
sayac = 0
dongu sayac < 15
    yaz fib(sayac)
    sayac = sayac + 1
son

# Döngüsel sürüm (daha hızlı)
yaz ""
yaz "İlk 15 Fibonacci sayısı (döngü):"
n = 0
onceki = 0
suanki = 1
dongu n < 15
    yaz onceki
    yeni = onceki + suanki
    onceki = suanki
    suanki = yeni
    n = n + 1
son
