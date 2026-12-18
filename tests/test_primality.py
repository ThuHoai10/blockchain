"""Kiểm thử đơn vị cho modules/primality_test.py và API /api/primality."""

import ast
import json
import math
from pathlib import Path
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from modules.primality_test import (
    choose_random_base,
    decompose_n_minus_1,
    is_probable_prime,
    miller_rabin_detailed,
    miller_rabin_single_round,
)
from server import RsaDemoHandler


def trial_division_is_prime(n):
    """Kiểm tra tính nguyên tố xác định bằng thử chia tuần tự (chỉ dùng đối chiếu trong test)."""
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False
    limit = math.isqrt(n)
    divisor = 3
    while divisor <= limit:
        if n % divisor == 0:
            return False
        divisor += 2
    return True


class PrimalityTestUnitTests(unittest.TestCase):
    def test_edge_cases_and_invalid_inputs(self):
        for value in (-100, -7, -1, 0, 1):
            with self.subTest(n=value):
                self.assertFalse(is_probable_prime(value))
                detail = miller_rabin_detailed(value, k=10)
                self.assertFalse(detail["is_probable_prime"])
                self.assertEqual(detail["rounds_run"], 0)

        for value in (2, 3):
            with self.subTest(n=value):
                self.assertTrue(is_probable_prime(value))
                detail = miller_rabin_detailed(value, k=10)
                self.assertTrue(detail["is_probable_prime"])
                self.assertEqual(detail["result"], "có khả năng là số nguyên tố")

        for bad_k in (0, -1, -40, 1.5, True, "10"):
            with self.subTest(k=bad_k), self.assertRaises(ValueError):
                is_probable_prime(61, k=bad_k)

        for bad_n in (3.14, "61", True, False, None):
            with self.subTest(n=bad_n), self.assertRaises(ValueError):
                is_probable_prime(bad_n)

    def test_decompose_n_minus_1(self):
        self.assertEqual(decompose_n_minus_1(61), (2, 15))     # 60 = 2^2 * 15
        self.assertEqual(decompose_n_minus_1(53), (2, 13))     # 52 = 2^2 * 13
        self.assertEqual(decompose_n_minus_1(561), (4, 35))    # 560 = 2^4 * 35
        self.assertEqual(decompose_n_minus_1(2047), (1, 1023)) # 2046 = 2^1 * 1023
        for bad in (0, 1, 2, 4, 100, -5):
            with self.subTest(n=bad), self.assertRaises(ValueError):
                decompose_n_minus_1(bad)

    def test_choose_random_base_range(self):
        for n in (5, 61, 561, (1 << 127) - 1):
            for _ in range(30):
                base = choose_random_base(n)
                self.assertTrue(2 <= base <= n - 2)
        for bad in (0, 1, 2, 3, -10):
            with self.subTest(n=bad), self.assertRaises(ValueError):
                choose_random_base(bad)

    def test_small_and_large_known_primes(self):
        small_primes = [2, 3, 5, 7, 11, 53, 61, 97, 101, 1009, 7919, 65537]
        for p in small_primes:
            with self.subTest(p=p):
                self.assertTrue(is_probable_prime(p, k=40))

        # Các số nguyên tố Mersenne lớn đã được chứng minh toán học: 2^127-1, 2^521-1, 2^1279-1.
        large_primes = [
            (1 << 127) - 1,
            (1 << 521) - 1,
            (1 << 1279) - 1,
        ]
        for p in large_primes:
            with self.subTest(bits=p.bit_length()):
                self.assertTrue(is_probable_prime(p, k=20))

    def test_composites_carmichael_and_strong_pseudoprimes(self):
        composites = [4, 6, 9, 15, 25, 49, 100, 3233, 10403, 1000001]
        carmichael_numbers = [561, 1105, 1729, 2465, 6601]
        strong_pseudoprimes_base_2 = [2047, 3277, 4033]

        # Kiểm chứng với cả hai chế độ: có sàng nhỏ và không sàng nhỏ (buộc chạy Miller-Rabin trực tiếp).
        for n in composites + carmichael_numbers + strong_pseudoprimes_base_2:
            with self.subTest(n=n):
                self.assertFalse(is_probable_prime(n, k=40, use_small_primes=True))
                self.assertFalse(is_probable_prime(n, k=40, use_small_primes=False))

        # Xác nhận tính chất toán học của số giả nguyên tố mạnh cơ sở 2: 2047 = 23 * 89.
        s, d = decompose_n_minus_1(2047)
        self.assertTrue(miller_rabin_single_round(2047, 2, s, d))   # Vượt qua với cơ sở 2
        self.assertFalse(miller_rabin_single_round(2047, 3, s, d))  # Bị phát hiện bởi cơ sở 3

    def test_cross_check_trial_division_below_20000(self):
        for n in range(20000):
            expected = trial_division_is_prime(n)
            actual = is_probable_prime(n, k=20, use_small_primes=True)
            self.assertEqual(actual, expected, msg=f"Sai lệch tại n = {n}")

        # Đối chiếu thêm lõi Miller-Rabin thuần (không sàng số nguyên tố nhỏ) trên n < 3000.
        for n in range(3000):
            expected = trial_division_is_prime(n)
            actual = is_probable_prime(n, k=20, use_small_primes=False)
            self.assertEqual(actual, expected, msg=f"Sai lệch (không sàng) tại n = {n}")

    def test_miller_rabin_detailed_structure(self):
        # 1. Số nguyên tố lớn hơn 97: phải chạy đủ k vòng.
        prime_detail = miller_rabin_detailed(1009, k=15)
        self.assertTrue(prime_detail["is_probable_prime"])
        self.assertEqual(prime_detail["result"], "có khả năng là số nguyên tố")
        self.assertEqual(prime_detail["s"], 4)
        self.assertEqual(prime_detail["d"], 63)
        self.assertEqual(prime_detail["rounds_run"], 15)
        self.assertEqual(len(prime_detail["rounds"]), 15)
        self.assertIsNone(prime_detail["witness"])
        self.assertGreaterEqual(prime_detail["elapsed_ms"], 0.0)

        # 2. Số Carmichael 561 khi tắt sàng nhỏ: phải phát hiện cơ sở làm chứng hợp số.
        carmichael_detail = miller_rabin_detailed(561, k=40, use_small_primes=False)
        self.assertFalse(carmichael_detail["is_probable_prime"])
        self.assertEqual(carmichael_detail["result"], "hợp số")
        self.assertEqual(carmichael_detail["s"], 4)
        self.assertEqual(carmichael_detail["d"], 35)
        self.assertIsNotNone(carmichael_detail["witness"])
        self.assertGreaterEqual(carmichael_detail["rounds_run"], 1)
        self.assertLessEqual(carmichael_detail["rounds_run"], 40)
        self.assertFalse(carmichael_detail["rounds"][-1]["passed"])

        # 3. Số Carmichael 561 khi bật sàng nhỏ: dừng ngay ở ước nhỏ 3.
        filtered_detail = miller_rabin_detailed(561, k=40, use_small_primes=True)
        self.assertFalse(filtered_detail["is_probable_prime"])
        self.assertEqual(filtered_detail["small_divisor"], 3)
        self.assertEqual(filtered_detail["rounds_run"], 0)

    def test_no_forbidden_pow_or_libraries_in_source(self):
        source = (Path(__file__).resolve().parents[1] / "modules" / "primality_test.py").read_text(encoding="utf-8")
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertNotIn(alias.name, {"math", "sympy", "gmpy2", "Crypto", "cryptography"})
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                self.assertNotEqual(node.func.id, "pow")


class _QuietHandler(RsaDemoHandler):
    def log_message(self, format, *args):
        pass


class PrimalityApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), _QuietHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def _post(self, payload):
        req = Request(
            f"http://127.0.0.1:{self.port}/api/primality",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(req, timeout=15) as resp:
            return resp.status, json.load(resp)

    def test_primality_html_served(self):
        with urlopen(f"http://127.0.0.1:{self.port}/primality.html", timeout=5) as resp:
            html = resp.read().decode("utf-8")
        self.assertIn('id="number-input"', html)
        self.assertIn('id="rounds-table"', html)

    def test_api_primality_prime_and_composite(self):
        mersenne_127 = str((1 << 127) - 1)
        status, data = self._post({"number": mersenne_127, "k": 20})
        self.assertEqual(status, 200)
        self.assertTrue(data["is_probable_prime"])
        self.assertEqual(data["n"], mersenne_127)
        self.assertEqual(data["rounds_run"], 20)
        self.assertEqual(data["s"], 1)
        self.assertIsInstance(data["d"], str)

        status, data = self._post({"number": "561", "k": 20, "use_small_primes": False})
        self.assertEqual(status, 200)
        self.assertFalse(data["is_probable_prime"])
        self.assertEqual(data["result"], "hợp số")
        self.assertIsNotNone(data["witness"])

    def test_api_primality_rejects_invalid_inputs(self):
        bad_payloads = [
            {},
            {"number": ""},
            {"number": "abc"},
            {"number": "12.34"},
            {"number": "61", "k": 0},
            {"number": "61", "k": -5},
            {"number": "61", "k": 999},
            {"number": "61", "use_small_primes": "yes"},
        ]
        for payload in bad_payloads:
            with self.subTest(payload=payload):
                with self.assertRaises(HTTPError) as raised:
                    self._post(payload)
                self.assertEqual(raised.exception.code, 400)
                with raised.exception as resp:
                    self.assertIn("error", json.load(resp))


if __name__ == "__main__":
    unittest.main()
