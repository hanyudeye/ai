import unittest

from chat import responses
from chat.memory import Memory
from chat.skills import arithmetic


class TestArithmeticEvaluate(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(arithmetic.evaluate("3+5"), 8)

    def test_precedence_and_parentheses(self):
        self.assertEqual(arithmetic.evaluate("2*(3+4)"), 14)

    def test_decimal(self):
        self.assertEqual(arithmetic.evaluate("10/4"), 2.5)

    def test_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            arithmetic.evaluate("1/0")

    def test_invalid_expression(self):
        with self.assertRaises(arithmetic.ArithmeticError):
            arithmetic.evaluate("abc")

    def test_unary_on_rhs(self):
        self.assertEqual(arithmetic.evaluate("2*-3"), -6)

    def test_unary_on_parentheses(self):
        self.assertEqual(arithmetic.evaluate("-(3+4)"), -7)

    def test_whitespace(self):
        self.assertEqual(arithmetic.evaluate("3 + 5"), 8)

    def test_missing_closing_paren(self):
        with self.assertRaises(arithmetic.ArithmeticError):
            arithmetic.evaluate("(3+4")

    def test_unexpected_closing_paren(self):
        with self.assertRaises(arithmetic.ArithmeticError):
            arithmetic.evaluate("3+4)")

    def test_multiple_numbers_without_operator(self):
        with self.assertRaises(arithmetic.ArithmeticError):
            arithmetic.evaluate("2 3")


class TestArithmeticFormatNumber(unittest.TestCase):
    def test_large_decimal_not_scientific(self):
        self.assertEqual(arithmetic.format_number(1000000.5), "1000000.5")

    def test_small_decimal_not_scientific(self):
        self.assertEqual(arithmetic.format_number(0.00001), "0.00001")


class TestArithmeticHandle(unittest.TestCase):
    def test_simple_expression(self):
        memory = Memory()
        self.assertEqual(arithmetic.handle("3+5", memory), "3 + 5 = 8")
        self.assertEqual(memory.last_number, 8)

    def test_result_shown_as_integer(self):
        memory = Memory()
        self.assertEqual(arithmetic.handle("4/2", memory), "4 / 2 = 2")

    def test_continuation_add(self):
        memory = Memory()
        arithmetic.handle("3+5", memory)
        self.assertEqual(arithmetic.handle("再加2", memory), "8 + 2 = 10")
        self.assertEqual(memory.last_number, 10)

    def test_continuation_multiply(self):
        memory = Memory()
        arithmetic.handle("2+2", memory)
        self.assertEqual(arithmetic.handle("再乘以3", memory), "4 * 3 = 12")

    def test_continuation_without_previous(self):
        memory = Memory()
        result = arithmetic.handle("再加2", memory)
        self.assertIn(result, responses.RESPONSES["arithmetic_hint"])

    def test_division_by_zero_in_handle(self):
        memory = Memory()
        self.assertEqual(arithmetic.handle("1/0", memory), "0 不能做除数哦")

    def test_invalid_returns_hint(self):
        memory = Memory()
        self.assertIn(arithmetic.handle("你好啊", memory), responses.RESPONSES["arithmetic_hint"])

    def test_large_decimal_handle(self):
        memory = Memory()
        self.assertEqual(
            arithmetic.handle("1000000.5+0", memory),
            "1000000.5 + 0 = 1000000.5",
        )

    def test_continuation_division_by_zero(self):
        memory = Memory()
        arithmetic.handle("2+2", memory)
        self.assertEqual(arithmetic.handle("再除以0", memory), "0 不能做除数哦")
        self.assertEqual(memory.last_number, 4)


if __name__ == "__main__":
    unittest.main()
