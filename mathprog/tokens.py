"""
Token türleri ve anahtar kelime tablosu.

Bir 'token', kaynak kodun anlamlı en küçük parçasıdır: sayı, metin,
tanımlayıcı (değişken/fonksiyon adı), operatör veya anahtar kelime.
Lexer her tokeni TokenType ile etiketler; parser bu etiketlere bakarak
sözdizimi ağacını kurar.
"""

from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    """Token türleri. (İç yapı İngilizce, dil Türkçe ağırlıklıdır.)"""

    # Sabitler (literal)
    NUMBER = auto()   # 42, 3.14
    STRING = auto()   # "merhaba"
    IDENT = auto()    # değişken / fonksiyon adı

    # Anahtar kelimeler
    PRINT = auto()      # yaz / print
    ACIKLA = auto()     # acikla / explain (adım adım anlatım)
    INPUT = auto()      # oku / input
    FUNC = auto()       # fonk / fn
    IF = auto()         # eger / if
    ELSE = auto()       # degilse / else
    WHILE = auto()      # dongu / while
    REPEAT = auto()     # tekrar / repeat
    RETURN = auto()     # dondur / return
    BREAK = auto()      # cik / break
    CONTINUE = auto()   # devam / continue
    END = auto()        # son / end
    AND = auto()        # ve / and
    OR = auto()         # veya / or
    NOT = auto()        # degil / not
    TRUE = auto()       # dogru / true
    FALSE = auto()      # yanlis / false

    # Operatörler
    PLUS = auto()       # +
    MINUS = auto()      # -
    STAR = auto()       # *
    SLASH = auto()      # /
    PERCENT = auto()    # %
    CARET = auto()      # ^  (üs alma)
    EQ = auto()         # =  (atama)
    EQEQ = auto()       # ==
    NEQ = auto()        # !=
    LT = auto()         # <
    LE = auto()         # <=
    GT = auto()         # >
    GE = auto()         # >=
    LPAREN = auto()     # (
    RPAREN = auto()     # )
    COMMA = auto()      # ,
    SEMI = auto()       # ;  (matris satır ayracı: matris(1, 2; 3, 4))
    COLON = auto()      # :  (MATLAB kolonu: 1:5, 1:2:9)

    # Eleman bazlı operatörler (MATLAB .operatör ailesi, v0.4)
    DOTSTAR = auto()    # .*  eleman bazlı çarpım
    DOTSLASH = auto()   # ./  eleman bazlı bölme
    DOTCARET = auto()   # .^  eleman bazlı üs

    # Yapısal
    NEWLINE = auto()
    EOF = auto()        # dosya/kod sonu


@dataclass
class Token:
    """Bir tokenin değeri, türü ve kaynak koddaki konumu."""

    type: TokenType
    value: object
    line: int
    col: int

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, satır {self.line})"


# Hem Türkçe hem İngilizce anahtar kelimeler aynı token türüne bağlanır.
# Böylece `yaz 2+2` ve `print 2+2` aynı anlama gelir.
KEYWORDS = {
    # Türkçe
    "yaz": TokenType.PRINT,
    "acikla": TokenType.ACIKLA,
    "oku": TokenType.INPUT,
    "fonk": TokenType.FUNC,
    "eger": TokenType.IF,
    "degilse": TokenType.ELSE,
    "dongu": TokenType.WHILE,
    "tekrar": TokenType.REPEAT,
    "dondur": TokenType.RETURN,
    "cik": TokenType.BREAK,
    "devam": TokenType.CONTINUE,
    "son": TokenType.END,
    "ve": TokenType.AND,
    "veya": TokenType.OR,
    "degil": TokenType.NOT,
    "dogru": TokenType.TRUE,
    "yanlis": TokenType.FALSE,
    # İngilizce eşanlamlılar
    "print": TokenType.PRINT,
    "explain": TokenType.ACIKLA,
    "input": TokenType.INPUT,
    "fn": TokenType.FUNC,
    "if": TokenType.IF,
    "else": TokenType.ELSE,
    "while": TokenType.WHILE,
    "repeat": TokenType.REPEAT,
    "return": TokenType.RETURN,
    "break": TokenType.BREAK,
    "continue": TokenType.CONTINUE,
    "end": TokenType.END,
    "and": TokenType.AND,
    "or": TokenType.OR,
    "not": TokenType.NOT,
    "true": TokenType.TRUE,
    "false": TokenType.FALSE,
}
