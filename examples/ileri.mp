# ileri.mp — MATLAB ve Wolfram esintili ileri matematik (v0.4)

# --- MATLAB: kolon operatörü ---
yaz "1:5 =", 1:5
yaz "1:2:9 =", 1:2:9

# --- MATLAB: eleman bazlı operatörler (.* ./ .^) ---
A = matris(1, 2; 3, 4)
yaz "A .* A =", A .* A
yaz "A .^ 2 =", A .^ 2
yaz "2 ./ A =", 2 ./ A

# --- MATLAB: istatistik ---
v = matris(3, 1, 4, 1, 5)
yaz "toplam:", toplam(v), " ortalama:", ortalama(v), " ortanca:", ortanca(v)
yaz "sirala:", sirala(v)
yaz "en kucuk:", min(v), " en buyuk:", max(v)
yaz "norm(3,4 vektoru):", norm(matris(3, 4))
yaz "ic carpim:", icCarpim(matris(1, 2), matris(3, 4))

# --- Wolfram: sayı kuramı ---
yaz "ebob(12, 18) =", ebob(12, 18), " ekok(4, 6) =", ekok(4, 6)
yaz "asalMi(97) =", asalMi(97)
yaz asalCarpanlar(360)
yaz "C(10, 3) =", binom(10, 3), " 5! =", faktoriyel(5)

# --- Wolfram: özdeğerler ---
yaz "ozdeger:", ozdeger(matris(3, 1; 1, 3))
