"""Sinh ứng viên số nguyên và dùng mô-đun kiểm tra nguyên tố dùng chung."""

import secrets

from .primality_test import is_probable_prime


def is_probable_prime_optimized(number, rounds=32):
    # Hàm is_probable_prime_optimized: cấu hình bộ kiểm tra của Hoán để sàng số nhỏ và chạy Miller–Rabin.
    # Đây chỉ là hàm chuyển tiếp, không chứa một bản cài đặt Miller–Rabin riêng.
    return is_probable_prime(number, k=rounds, use_small_primes=True)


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
        # Dùng hàm chuyển tiếp để gọi bộ kiểm tra dùng chung của Hoán.
        if is_probable_prime_optimized(candidate, rounds):
            return candidate, candidate_count


def generate_prime_optimized(bit_length, rounds=32):
    # Hàm generate_prime_optimized: sinh số nguyên tố cho ứng dụng, chỉ trả về giá trị prime.
    prime, _ = generate_prime_optimized_with_stats(bit_length, rounds)
    return prime
