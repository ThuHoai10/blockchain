"""Sinh ứng viên số nguyên và dùng mô-đun kiểm tra nguyên tố dùng chung."""

import secrets

from .primality_test import is_probable_prime


def generate_prime_optimized_with_stats(bit_length, rounds=32):
    # Hàm generate_prime_optimized_with_stats: sinh số nguyên tố và trả thêm số ứng viên đã thử.
    if type(bit_length) is not int or bit_length < 16:
        raise ValueError("Độ dài số nguyên tố phải là số nguyên từ 16 bit trở lên.")
    if type(rounds) is not int or rounds < 1:
        raise ValueError("Số vòng Miller–Rabin phải là số nguyên dương.")

    candidate_count = 0
    while True:
        candidate = secrets.randbits(bit_length)
        # Ép bit cao nhất và bit thấp nhất để có đúng độ dài và là số lẻ.
        candidate |= (1 << (bit_length - 1)) | 1
        # Đếm mọi ứng viên đã được tạo, kể cả ứng viên bị sàng loại ngay.
        candidate_count += 1
        # Dùng chung bộ lọc số nhỏ và Miller–Rabin do mô-đun primality_test cung cấp.
        if is_probable_prime(candidate, k=rounds, use_small_primes=True):
            return candidate, candidate_count


def generate_prime_optimized(bit_length, rounds=32):
    # Hàm generate_prime_optimized: sinh số nguyên tố cho ứng dụng, chỉ trả về giá trị prime.
    prime, _ = generate_prime_optimized_with_stats(bit_length, rounds)
    return prime
