# matris.mp — MathProg matrisleri (v0.3)
# MATLAB tadında sözdizimi, SymPy gibi kesin sonuçlar.

A = matris(1, 2; 3, 4)
yaz "A ="
yaz A

yaz "det(A) =", det(A)

# 1 tabanlı indeksleme: A(1,1) ilk eleman
yaz "A(2, 1) =", A(2, 1)

# Eleman atama
A(1, 2) = 20
yaz "A güncellendi:"
yaz A

# Matris çarpımı ve transpoze
B = matris(2, 0; 1, 2)
yaz "A * B ="
yaz A * B
yaz "transpoze(A) ="
yaz transpoze(A)

# Kesin ters: kesirler tam kalır
yaz "ters(matris(2, 1; 1, 3)) ="
yaz ters(matris(2, 1; 1, 3))

# Ax = b sistemi — kesin çözüm
x = sistemCoz(matris(2, 1; 1, 3), matris(5; 10))
yaz "2x + y = 5, x + 3y = 10  ->  x ="
yaz x

# İngilizce anahtar kelimeler de çalışır
M = matrix(1, 2, 3)
yaz "rows(M) =", rows(M), " cols(M) =", cols(M)
