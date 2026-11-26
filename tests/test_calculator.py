"""Automated tests for CalcMaster's arithmetic engine."""

import unittest

from core.calculator import add, subtract, multiply, divide, calculate
from core.errors import CalculationError, ValidationError


class TestArithmeticOperations(unittest.TestCase):

    def test_addition(self):
        self.assertEqual(add(5, 3), 8.0)

    def test_addition_with_negative_numbers(self):
        self.assertEqual(add(-5, 3), -2.0)

    def test_addition_with_decimals(self):
        self.assertAlmostEqual(add(2.5, 3.2), 5.7)

    def test_subtraction(self):
        self.assertEqual(subtract(10, 4), 6.0)

    def test_subtraction_with_negative_result(self):
        self.assertEqual(subtract(4, 10), -6.0)

    def test_multiplication(self):
        self.assertEqual(multiply(6, 7), 42.0)

    def test_multiplication_with_zero(self):
        self.assertEqual(multiply(100, 0), 0.0)

    def test_division(self):
        self.assertEqual(divide(20, 5), 4.0)

    def test_division_with_decimal_result(self):
        self.assertAlmostEqual(divide(10, 3), 3.3333333333333335)

    def test_division_by_zero(self):
        with self.assertRaises(CalculationError):
            divide(10, 0)


class TestCalculateDispatcher(unittest.TestCase):

    def test_dispatch_addition(self):
        self.assertEqual(calculate("add", 2, 3), 5.0)

    def test_dispatch_subtraction(self):
        self.assertEqual(calculate("subtract", 10, 3), 7.0)

    def test_dispatch_multiplication(self):
        self.assertEqual(calculate("multiply", 4, 5), 20.0)

    def test_dispatch_division(self):
        self.assertEqual(calculate("divide", 20, 4), 5.0)

    def test_operation_case_insensitivity(self):
        self.assertEqual(calculate("ADD", 2, 3), 5.0)

    def test_operation_whitespace(self):
        self.assertEqual(calculate(" add ", 2, 3), 5.0)

    def test_unsupported_operation(self):
        with self.assertRaises(ValidationError):
            calculate("power", 2, 3)

    def test_non_string_operation(self):
        with self.assertRaises(ValidationError):
            calculate(123, 2, 3)


class TestInputValidation(unittest.TestCase):

    def test_numeric_strings(self):
        self.assertEqual(add("5", "3"), 8.0)

    def test_decimal_strings(self):
        self.assertAlmostEqual(add("2.5", "3.5"), 6.0)

    def test_invalid_text(self):
        with self.assertRaises(ValidationError):
            add("hello", 5)

    def test_empty_input(self):
        with self.assertRaises(ValidationError):
            add("", 5)

    def test_none_input(self):
        with self.assertRaises(ValidationError):
            add(None, 5)

    def test_boolean_input(self):
        with self.assertRaises(ValidationError):
            add(True, 5)


class TestNumericSafety(unittest.TestCase):

    def test_nan_input(self):
        with self.assertRaises(ValidationError):
            add(float("nan"), 5)

    def test_infinity_input(self):
        with self.assertRaises(ValidationError):
            add(float("inf"), 5)

    def test_overflow_result(self):
        with self.assertRaises(CalculationError):
            multiply(1e308, 1e308)


if __name__ == "__main__":
    unittest.main()
