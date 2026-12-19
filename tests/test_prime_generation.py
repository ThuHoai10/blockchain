"""Kiểm thử tự động cho bộ sinh số nguyên tố tối ưu của TV1."""

import unittest
from unittest.mock import patch

from modules.prime_generation import generate_prime_optimized_with_stats
from modules.primality_test import is_probable_prime


class OptimizedPrimeGenerationTests(unittest.TestCase):
    # Hàm test_generates_prime_and_counts_candidates: kiểm tra lọc ứng viên hợp số và trả đúng số đếm.
    @patch("modules.prime_generation.secrets.randbits", side_effect=[32768, 65521])
    def test_generates_prime_and_counts_candidates(self, mocked_randbits):
        # 32768 được ép thành 32769 và bị loại vì chia hết cho 3; 65521 là số nguyên tố 16 bit.
        prime, candidate_count = generate_prime_optimized_with_stats(16, rounds=32)

        self.assertEqual(prime, 65521)
        self.assertEqual(candidate_count, 2)
        self.assertEqual(prime.bit_length(), 16)
        self.assertTrue(is_probable_prime(prime, k=32))
        self.assertEqual(mocked_randbits.call_count, 2)

    # Hàm test_rejects_bit_lengths_below_minimum: kiểm tra các độ dài bit nhỏ hơn 16 bị từ chối.
    def test_rejects_bit_lengths_below_minimum(self):
        for bit_length in (8, 12, 15):
            with self.subTest(bit_length=bit_length):
                with self.assertRaises(ValueError):
                    generate_prime_optimized_with_stats(bit_length, rounds=32)

    # Hàm test_rejects_invalid_rounds: kiểm tra số vòng Miller-Rabin không hợp lệ bị từ chối.
    def test_rejects_invalid_rounds(self):
        for rounds in (0, -1, 1.5, True):
            with self.subTest(rounds=rounds):
                with self.assertRaises(ValueError):
                    generate_prime_optimized_with_stats(16, rounds=rounds)

    # Hàm test_rejects_invalid_bit_length_types_and_text: kiểm tra chữ, chuỗi rỗng và kiểu sai.
    def test_rejects_invalid_bit_length_types_and_text(self):
        for bit_length in (True, 16.5, "16", "abc", "", "   ", None):
            with self.subTest(bit_length=bit_length):
                with self.assertRaises(ValueError):
                    generate_prime_optimized_with_stats(bit_length, rounds=32)

    # Hàm test_rejects_missing_bit_length_argument: kiểm tra thiếu tham số bắt buộc bị Python từ chối.
    def test_rejects_missing_bit_length_argument(self):
        with self.assertRaises(TypeError):
            generate_prime_optimized_with_stats()


if __name__ == "__main__":
    unittest.main()
