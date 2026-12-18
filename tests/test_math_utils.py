"""Kiểm thử đơn vị cho modules/math_utils.py (GCD, Euclid mở rộng, nghịch đảo modulo)."""

import ast
import math
from pathlib import Path
import random
import unittest

import rsa_core
from modules.math_utils import extended_gcd, gcd, mod_inverse, modular_inverse


class MathUtilsTests(unittest.TestCase):
    def test_gcd_matches_stdlib_small_and_edges(self):
        cases = [
            (0, 0), (0, 1), (1, 0), (0, 17), (17, 0),
            (1, 1), (12, 18), (18, 12), (17, 3120), (48, 180),
            (-12, 18), (12, -18), (-12, -18), (-1071, 462),
            (1071, 462), (99991, 99989),
        ]
        for a, b in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(gcd(a, b), math.gcd(a, b))

    def test_gcd_large_2048_bit_integers(self):
        rng = random.Random(2026)
        for _ in range(15):
            common = rng.getrandbits(128) | 1
            a = (rng.getrandbits(1920) | 1) * common
            b = (rng.getrandbits(1920) | 1) * common
            self.assertEqual(gcd(a, b), math.gcd(a, b))

    def test_extended_gcd_bezout_identity(self):
        cases = [
            (0, 0), (0, 7), (7, 0), (0, -7), (-7, 0),
            (17, 3120), (65537, 3120), (240, 46),
            (-240, 46), (240, -46), (-240, -46),
            (123456789, 987654321),
        ]
        for a, b in cases:
            with self.subTest(a=a, b=b):
                g, x, y = extended_gcd(a, b)
                self.assertEqual(g, math.gcd(a, b))
                self.assertGreaterEqual(g, 0)
                self.assertEqual(a * x + b * y, g)

    def test_extended_gcd_large_2048_bit_no_recursion_error(self):
        # Dãy Fibonacci lớn là trường hợp xấu nhất cho thuật toán Euclid (nhiều bước chia nhất).
        f_prev, f_curr = 1, 1
        while f_curr.bit_length() < 2048:
            f_prev, f_curr = f_curr, f_prev + f_curr
        g, x, y = extended_gcd(f_curr, f_prev)
        self.assertEqual(g, 1)
        self.assertEqual(f_curr * x + f_prev * y, g)

    def test_mod_inverse_sample_and_properties(self):
        # Giá trị mẫu thống nhất của báo cáo nhóm: p=61, q=53, phi=3120, e=17, d=2753.
        self.assertEqual(mod_inverse(17, 3120), 2753)
        self.assertEqual((17 * 2753) % 3120, 1)

        cases = [
            (3, 11), (7, 26), (17, 3120), (65537, (61 - 1) * (53 - 1)),
            (-17, 3120), (3137, 3120),
        ]
        for a, m in cases:
            with self.subTest(a=a, m=m):
                inv = mod_inverse(a, m)
                self.assertTrue(1 <= inv < m)
                self.assertEqual((a * inv) % m, 1)

    def test_mod_inverse_large_2048_bit(self):
        rng = random.Random(65)
        e = 65537
        for _ in range(10):
            m = (rng.getrandbits(2048) | (1 << 2047))
            while math.gcd(e, m) != 1:
                m += 1
            d = mod_inverse(e, m)
            self.assertTrue(1 <= d < m)
            self.assertEqual((e * d) % m, 1)

    def test_mod_inverse_raises_when_not_invertible_or_invalid(self):
        for a, m in ((6, 9), (0, 7), (4, 8), (12, 18), (3, 1), (3, 0), (3, -7)):
            with self.subTest(a=a, m=m), self.assertRaises(ValueError):
                mod_inverse(a, m)

    def test_invalid_types_rejected(self):
        for bad in (1.5, "17", True, False, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    gcd(bad, 5)
                with self.assertRaises(ValueError):
                    extended_gcd(5, bad)
                with self.assertRaises(ValueError):
                    mod_inverse(bad, 11)

    def test_aliases_and_rsa_core_integration(self):
        self.assertIs(modular_inverse, mod_inverse)
        self.assertIs(rsa_core.gcd, gcd)
        self.assertIs(rsa_core.extended_gcd, extended_gcd)
        self.assertIs(rsa_core.modular_inverse, mod_inverse)
        self.assertIs(rsa_core.mod_inverse, mod_inverse)

    def test_no_forbidden_builtins_or_math_gcd_in_source(self):
        source = (Path(__file__).resolve().parents[1] / "modules" / "math_utils.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotIn(alias.name, {"math", "sympy", "gmpy2", "Crypto", "cryptography"})
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                self.assertNotEqual(node.func.id, "pow")


if __name__ == "__main__":
    unittest.main()
