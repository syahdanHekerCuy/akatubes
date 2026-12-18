import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from algorithms import fibonacci_iterative, fibonacci_recursive


class FibonacciTests(unittest.TestCase):
    def test_known_values(self):
        expected = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]
        for n, value in enumerate(expected):
            self.assertEqual(fibonacci_iterative(n), value)
            self.assertEqual(fibonacci_recursive(n), value)

    def test_both_implementations_match(self):
        for n in range(16):
            self.assertEqual(fibonacci_iterative(n), fibonacci_recursive(n))

    def test_negative_input_is_rejected(self):
        with self.assertRaises(ValueError):
            fibonacci_iterative(-1)
        with self.assertRaises(ValueError):
            fibonacci_recursive(-1)

    def test_non_integer_input_is_rejected(self):
        with self.assertRaises(TypeError):
            fibonacci_iterative(2.5)
        with self.assertRaises(TypeError):
            fibonacci_recursive("5")


if __name__ == "__main__":
    unittest.main()
