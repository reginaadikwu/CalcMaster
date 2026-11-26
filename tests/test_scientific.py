"""Automated tests for CalcMaster's scientific calculation engine."""

import math
import unittest

from core.scientific import (
    power,
    square_root,
    logarithm,
    natural_log,
    sine,
    cosine,
    tangent,
    factorial,
    get_constant,
)
from core.errors import CalculationError, ValidationError


class TestPower(unittest.TestCase):

    def test_power(self):
        self.assertEqual(power(2, 3), 8.0)

    def test_zero_exponent(self):
        self.assertEqual(power(5, 0), 1.0)

    def test_negative_exponent(self):
        self.assertAlmostEqual(power(2, -2), 0.25)

    def test_fractional_exponent(self):
        self.assertAlmostEqual(power(9, 0.5), 3.0)

    def test_invalid_power(self):
        with self.assertRaises(CalculationError):
            power(-2, 0.5)


class TestSquareRoot(unittest.TestCase):

    def test_square_root(self):
        self.assertEqual(square_root(25), 5.0)

    def test_square_root_zero(self):
        self.assertEqual(square_root(0), 0.0)

    def test_square_root_decimal(self):
        self.assertAlmostEqual(square_root(2), math.sqrt(2))

    def test_negative_square_root(self):
        with self.assertRaises(CalculationError):
            square_root(-9)


class TestLogarithms(unittest.TestCase):

    def test_log_base_10(self):
        self.assertAlmostEqual(logarithm(1000), 3.0)

    def test_custom_log_base(self):
        self.assertAlmostEqual(logarithm(8, 2), 3.0)

    def test_log_base_2(self):
        self.assertAlmostEqual(logarithm(16, 2), 4.0)

    def test_log_zero(self):
        with self.assertRaises(CalculationError):
            logarithm(0)

    def test_log_negative_value(self):
        with self.assertRaises(CalculationError):
            logarithm(-10)

    def test_invalid_log_base_one(self):
        with self.assertRaises(CalculationError):
            logarithm(10, 1)

    def test_negative_log_base(self):
        with self.assertRaises(CalculationError):
            logarithm(10, -2)

    def test_natural_log(self):
        self.assertAlmostEqual(natural_log(math.e), 1.0)

    def test_natural_log_zero(self):
        with self.assertRaises(CalculationError):
            natural_log(0)


class TestTrigonometry(unittest.TestCase):

    def test_sine_30_degrees(self):
        self.assertAlmostEqual(sine(30), 0.5)

    def test_sine_90_degrees(self):
        self.assertAlmostEqual(sine(90), 1.0)

    def test_cosine_60_degrees(self):
        self.assertAlmostEqual(cosine(60), 0.5)

    def test_cosine_90_degrees(self):
        self.assertAlmostEqual(cosine(90), 0.0, places=10)

    def test_tangent_45_degrees(self):
        self.assertAlmostEqual(tangent(45), 1.0)

    def test_tangent_90_degrees(self):
        with self.assertRaises(CalculationError):
            tangent(90)

    def test_sine_radians(self):
        self.assertAlmostEqual(sine(math.pi / 2, "radians"), 1.0)

    def test_cosine_radians(self):
        self.assertAlmostEqual(cosine(math.pi, "radians"), -1.0)

    def test_invalid_angle_mode(self):
        with self.assertRaises(ValidationError):
            sine(30, "gradians")


class TestFactorial(unittest.TestCase):

    def test_factorial(self):
        self.assertEqual(factorial(5), 120)

    def test_factorial_zero(self):
        self.assertEqual(factorial(0), 1)

    def test_factorial_one(self):
        self.assertEqual(factorial(1), 1)

    def test_factorial_decimal(self):
        with self.assertRaises(CalculationError):
            factorial(3.5)

    def test_factorial_negative(self):
        with self.assertRaises(CalculationError):
            factorial(-5)

    def test_factorial_limit(self):
        with self.assertRaises(CalculationError):
            factorial(171)


class TestConstants(unittest.TestCase):

    def test_pi(self):
        self.assertEqual(get_constant("pi"), math.pi)

    def test_e(self):
        self.assertEqual(get_constant("e"), math.e)

    def test_constant_case_insensitivity(self):
        self.assertEqual(get_constant("PI"), math.pi)

    def test_unsupported_constant(self):
        with self.assertRaises(ValidationError):
            get_constant("phi")

    def test_non_string_constant(self):
        with self.assertRaises(ValidationError):
            get_constant(123)


if __name__ == "__main__":
    unittest.main()
