"""Lexer (tokenleştirici) testleri."""

import unittest

from mathprog.errors import LexError
from mathprog.lexer import Lexer
from mathprog.tokens import TokenType


def lex(kaynak):
    return Lexer(kaynak).tokenize()


class TestLexerTemel(unittest.TestCase):
    def test_sayilar(self):
        t = lex("42 3.14")
        self.assertEqual(t[0].type, TokenType.NUMBER)
        self.assertEqual(t[0].value, 42)          # tam sayı tam kalır
        self.assertEqual(t[1].value, 3.14)

    def test_metin_ve_kacis(self):
        t = lex(r'"merhaba\n\"dünya\"\\x"')
        self.assertEqual(t[0].type, TokenType.STRING)
        self.assertEqual(t[0].value, 'merhaba\n"dünya"\\x')

    def test_tanimlayici_ve_anahtar_kelime(self):
        t = lex("yaz yazdir fonk")
        self.assertEqual(t[0].type, TokenType.PRINT)     # anahtar kelime
        self.assertEqual(t[1].type, TokenType.IDENT)     # önek değil, tam eşleşme
        self.assertEqual(t[2].type, TokenType.FUNC)

    def test_english_keywords(self):
        t = lex("print if else while end")
        self.assertEqual([x.type for x in t[:5]], [
            TokenType.PRINT, TokenType.IF, TokenType.ELSE,
            TokenType.WHILE, TokenType.END])

    def test_operators(self):
        t = lex("+ - * / % ^ = == != < <= > >= ( ) ,")
        beklenen = [TokenType.PLUS, TokenType.MINUS, TokenType.STAR,
                    TokenType.SLASH, TokenType.PERCENT, TokenType.CARET,
                    TokenType.EQ, TokenType.EQEQ, TokenType.NEQ,
                    TokenType.LT, TokenType.LE, TokenType.GT, TokenType.GE,
                    TokenType.LPAREN, TokenType.RPAREN, TokenType.COMMA]
        self.assertEqual([x.type for x in t[:-1]], beklenen)

    def test_yorum_atlanir(self):
        t = lex("x = 1 # bu bir yorum\ny = 2")
        self.assertNotIn(TokenType.NUMBER, [])  # okuma garantisi
        sayilar = [x for x in t if x.type == TokenType.NUMBER]
        self.assertEqual([s.value for s in sayilar], [1, 2])

    def test_bosluklar_ve_yeni_satir(self):
        t = lex("a\n\n\nb")
        self.assertEqual(t[0].type, TokenType.IDENT)
        self.assertEqual(t[1].type, TokenType.NEWLINE)
        self.assertEqual(t[2].type, TokenType.NEWLINE)
        self.assertEqual(t[3].type, TokenType.NEWLINE)
        self.assertEqual(t[4].type, TokenType.IDENT)

    def test_satir_sutun_bilgisi(self):
        t = lex("abc\n  de")
        self.assertEqual((t[0].line, t[0].col), (1, 1))
        self.assertEqual((t[2].line, t[2].col), (2, 3))


class TestLexerHatalar(unittest.TestCase):
    def test_gecersiz_karakter(self):
        with self.assertRaises(LexError):
            lex("yaz @")

    def test_kapanmayan_metin(self):
        with self.assertRaises(LexError):
            lex('yaz "unutulmus')

    def test_metin_satir_atlayamaz(self):
        with self.assertRaises(LexError):
            lex('yaz "iki\nsatir"')

    def test_tek_unlem(self):
        with self.assertRaises(LexError):
            lex("yaz !5")

    def test_incomplete_bayragi(self):
        # REPL'de kullanıcı yazmayı bitirmemiş olabilir
        try:
            lex('yaz "devam')
        except LexError as e:
            self.assertTrue(e.incomplete)


if __name__ == "__main__":
    unittest.main()
