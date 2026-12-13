"""
MathProg — matematik odaklı, Türkçe anahtar kelimeli programlama dili.

Modüller:
    lexer.py        kaynak kodu tokenlere böler
    parser.py       tokenleri AST'ye dönüştürür
    interpreter.py  AST'yi çalıştırır
    cli.py          komut satırı arayüzü ve REPL
"""

__version__ = "0.1.0"

from .errors import EvalError, LexError, MathProgError, ParseError  # noqa: F401
from .interpreter import Interpreter  # noqa: F401
from .lexer import Lexer  # noqa: F401
from .parser import Parser  # noqa: F401
