import unittest
from unittest.mock import patch

from lab1.functions import (
    check_number,
    create_name,
    count_symbols,
    divide,
    count_vowels,
    ask_age,
)


class TestCheckNumber(unittest.TestCase):
    def test_correct_number(self):
        self.assertEqual(42, check_number("42"))
        self.assertEqual(1, check_number("1"))
        self.assertEqual(100, check_number("100"))

    def test_wrong_number(self):
        for value in ["0", "101", "-5", "abc", "", "3.5"]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    check_number(value)


class TestCreateName(unittest.TestCase):
    def test_name(self):
        self.assertEqual("Лілія", create_name("Лілія"))

    def test_empty_name(self):
        with self.assertRaises(ValueError):
            create_name("")


class TestCountSymbols(unittest.TestCase):
    def test_count_symbols(self):
        self.assertEqual(3, count_symbols("abc"))
        self.assertEqual(0, count_symbols(""))
        self.assertEqual(1, count_symbols(" "))


class TestDivide(unittest.TestCase):
    def test_divide(self):
        self.assertEqual(5, divide(10, 2))
        self.assertAlmostEqual(0.333, divide(1, 3), places=3)

    def test_divide_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            divide(5, 0)


class TestCountVowels(unittest.TestCase):
    def test_english(self):
        self.assertEqual(2, count_vowels("hello"))

    def test_upper_case(self):
        self.assertEqual(2, count_vowels("HELLO"))

    def test_no_vowels(self):
        self.assertEqual(0, count_vowels("rhythm"))

    def test_empty(self):
        self.assertEqual(0, count_vowels(""))

    def test_digits(self):
        self.assertEqual(0, count_vowels("12345"))
        self.assertEqual(1, count_vowels("a1b2c3"))

    def test_ukrainian(self):
        self.assertEqual(3, count_vowels("Лілія"))
        self.assertEqual(5, count_vowels("їжак і єнот"))


class TestAskAge(unittest.TestCase):
    @patch("builtins.input", return_value="19")
    def test_correct_age(self, mock_input):
        self.assertEqual(19, ask_age())
        mock_input.assert_called_once()

    @patch("builtins.input", return_value="дев'ятнадцять")
    def test_wrong_age(self, mock_input):
        self.assertEqual(-1, ask_age())


if __name__ == "__main__":
    unittest.main(verbosity=2)
