"""
MathProg hata türleri.

Derleme/yorumlama hattının her aşaması kendi hata türünü üretir:
  - LexError   : kaynak kodu okunurken (tokenleştirme) çıkan hatalar
  - ParseError : tokenlerin ifade/durum yapısına dönüşürken çıkan hatalar
  - EvalError  : program çalışırken çıkan hatalar

Hepsi "Hata (satır N, sütun M): mesaj" biçiminde okunur bir çıktı üretir.
Ayrıca REPL için 'incomplete' bayrağı taşır: kullanıcı yazmayı henüz
bitirmediyse (örneğin 'son' bekleniyorsa) True olur.
"""


class MathProgError(Exception):
    """Tüm MathProg hatalarının atası."""

    TUR = "Hata"

    def __init__(self, message, line=None, col=None):
        self.message = message
        self.line = line
        self.col = col
        # REPL'de satır tamamlanmamışsa True (kullanıcı yazmaya devam etmeli)
        self.incomplete = False
        super().__init__(str(self))

    def __str__(self):
        konum = ""
        if self.line is not None:
            konum = f" (satır {self.line}"
            konum += f", sütun {self.col})" if self.col is not None else ")"
        return f"{self.TUR}{konum}: {self.message}"


class LexError(MathProgError):
    """Kaynak kodu okuma (tokenleştirme) hatası."""

    TUR = "Kaynak Kod Hatası"


class ParseError(MathProgError):
    """Sözdizimi (çözümleme) hatası."""

    TUR = "Çözümleme Hatası"


class EvalError(MathProgError):
    """Çalışma zamanı hatası."""

    TUR = "Çalışma Zamanı Hatası"
