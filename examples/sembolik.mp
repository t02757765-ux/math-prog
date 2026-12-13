# Sembolik matematik — MathProg v0.2
# Türev, integral ve denklem çözümü; sonuçlar sembolik kalır.

# Türev: x serbest değişkendir, değerini bilmeniz gerekmez
f = turev(x^3 - 2x)
yaz "f(x) = x^3 - 2x"
yaz "f'(x) =", f
yaz "f'(2) =", f(2)              # sembolik ifade çağrılabilir!

# Fonksiyonları doğrudan türevleyin
fonk kare(x) = x^2 + 3x
yaz "kare'(x) =", turev(kare)
yaz "kare'(5) =", turev(kare)(5)

# İntegral (belirsiz; + C'yi siz eklersiniz)
yaz "∫(x^3 - 2x) dx =", integral(x^3 - 2x)
yaz "∫sin(x) dx =", integral(sin(x))
yaz "∫1/x dx =", integral(1/x)

# İfadeleri sadeleştirin, genişletin, çarpanlara ayırın
yaz "sadelestir:", sadelestir((x^2 - 1)/(x - 1))
yaz "genislet:  ", genislet((x + 1)^2)
yaz "carpanla:  ", carpanla(x^2 - 1)

# Limit ve Taylor serisi
yaz "limit:", limit(sin(x)/x, x, 0)
yaz "seri: ", seri(exp(x), x, 0, 3)

# Kesin kesirler — 1/3 + 1/6 tam olarak 1/2'dir!
yaz "kesir:", kesir(1,3) + kesir(1,6)

# Yayına hazır LaTeX çıktısı (ödev/rapora yapıştırın)
yaz "latex:", latex(turev(x^3 - 2x))

# 2D güzel gösterim
yaz "guzel gosterim:"
guzel((x^2 + 1)/(x - 1))
