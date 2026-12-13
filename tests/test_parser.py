"""Parser (çözümleyici) testleri — AST yapısını doğrular."""

import unittest

from mathprog import ast_nodes as ast
from mathprog.errors import ParseError
from mathprog.lexer import Lexer
from mathprog.parser import Parser


def parse(kaynak):
    return Parser(Lexer(kaynak).tokenize()).parse()


def ifade(kaynak):
    """Tek ifadelik programın AST'sini döndürür."""
    program = parse("yaz " + kaynak)
    return program.statements[0].items[0]


class TestOncelik(unittest.TestCase):
    def test_carpma_toplamdan_once(self):
        # 2 + 3 * 4  ->  2 + (3 * 4)
        e = ifade("2 + 3 * 4")
        self.assertIsInstance(e, ast.Binary)
        self.assertEqual(e.op, "+")
        self.assertEqual(e.right.op, "*")

    def test_us_saga_baglidir(self):
        # 2 ^ 3 ^ 2  ->  2 ^ (3 ^ 2)
        e = ifade("2 ^ 3 ^ 2")
        self.assertEqual(e.op, "^")
        self.assertIsInstance(e.right, ast.Binary)
        self.assertEqual(e.right.op, "^")

    def test_tekli_eki_us_dusuk(self):
        # -2 ^ 2  ->  -(2 ^ 2)
        e = ifade("-2 ^ 2")
        self.assertIsInstance(e, ast.Unary)
        self.assertEqual(e.operand.op, "^")

    def test_parantez(self):
        e = ifade("(2 + 3) * 4")
        self.assertEqual(e.op, "*")
        self.assertEqual(e.left.op, "+")

    def test_us_unsuz_eksi_alir(self):
        e = ifade("2 ^ -1")
        self.assertEqual(e.op, "^")
        self.assertIsInstance(e.right, ast.Unary)


class TestDurumlar(unittest.TestCase):
    def test_atama(self):
        p = parse("x = 5 + 1")
        s = p.statements[0]
        self.assertIsInstance(s, ast.Assign)
        self.assertEqual(s.name, "x")

    def test_fonk_tek_satir(self):
        p = parse("fonk kare(x) = x ^ 2")
        s = p.statements[0]
        self.assertIsInstance(s, ast.FuncDef)
        self.assertEqual(s.params, ["x"])
        self.assertIsInstance(s.body[0], ast.Return)

    def test_fonk_blok(self):
        p = parse("fonk f(a, b)\n dondur a + b\n son")
        s = p.statements[0]
        self.assertEqual(s.params, ["a", "b"])
        self.assertIsInstance(s.body[0], ast.Return)

    def test_kosul_zinciri(self):
        p = parse("eger x > 0\n yaz 1\ndegilse eger x == 0\n yaz 2\ndegilse\n yaz 3\nson")
        s = p.statements[0]
        self.assertIsInstance(s, ast.If)
        self.assertEqual(len(s.body), 1)
        # degilse eger -> iç içe If
        alt = s.else_body[0]
        self.assertIsInstance(alt, ast.If)
        self.assertIsInstance(alt.else_body[0], ast.Print)

    def test_dongu_ve_tekrar(self):
        p = parse("dongu x < 3\n x = x + 1\nson\ntekrar 5\n yaz x\nson")
        self.assertIsInstance(p.statements[0], ast.While)
        self.assertIsInstance(p.statements[1], ast.Repeat)

    def test_yaz_cok_arguman(self):
        p = parse('yaz "a", 1, dogru')
        self.assertEqual(len(p.statements[0].items), 3)


class TestParserHatalar(unittest.TestCase):
    def test_kapanmayan_blok(self):
        with self.assertRaises(ParseError):
            parse("eger dogru\n yaz 1")

    def test_zincirleme_karsilastirma(self):
        with self.assertRaises(ParseError):
            parse("yaz 1 < 2 < 3")

    def test_eksik_parantez(self):
        with self.assertRaises(ParseError):
            parse("yaz (1 + 2")

    def test_beklenmeyen_token(self):
        with self.assertRaises(ParseError):
            parse("son")

    def test_atama_eksik_ifade(self):
        with self.assertRaises(ParseError):
            parse("x = ")


if __name__ == "__main__":
    unittest.main()
