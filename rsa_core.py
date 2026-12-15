"""Các thuật toán số học và RSA tự cài đặt phục vụ mục đích học tập."""

import secrets

# Giữ tương thích các đường import cũ, chỉ có một bản cài đặt.
from modules.modular_arithmetic import mod_pow
from modules.rsa_crypto import encrypt_text, decrypt_text


def gcd(a, b):
    """Nhiệm vụ: tính ước chung lớn nhất; dùng để kiểm tra e và phi(n) nguyên tố cùng nhau."""
    while b:
        a, b = b, a % b
    return abs(a)


def extended_gcd(a, b):
    """Nhiệm vụ: tìm hệ số Bézout x, y để hỗ trợ tính nghịch đảo modulo."""
    if b == 0:
        return a, 1, 0
    g, x1, y1 = extended_gcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def modular_inverse(a, modulus):
    """Nhiệm vụ: tìm a⁻¹ mod modulus bằng Euclid mở rộng để tính số mũ bí mật d."""
    g, x, _ = extended_gcd(a, modulus)
    if g != 1:
        raise ValueError("Không tồn tại nghịch đảo modulo.")
    return x % modulus


def is_probable_prime(number, rounds=32):
    """Nhiệm vụ chính: lọc hợp số nhỏ rồi dùng Miller–Rabin kiểm tra nguyên tố xác suất."""
    if number < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for prime in small_primes:
        if number == prime:
            return True
        if number % prime == 0:
            return False
    # Viết number - 1 = d * 2^s với d lẻ.
    d = number - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        witness = secrets.randbelow(number - 3) + 2
        value = mod_pow(witness, d, number)
        if value in (1, number - 1):
            continue
        for _ in range(s - 1):
            value = (value * value) % number
            if value == number - 1:
                break
        else:
            return False
    return True


def generate_prime(bit_length):
    """Nhiệm vụ chính: sinh ứng viên đúng bit, đảm bảo số lẻ rồi kiểm tra đến khi gặp số nguyên tố."""
    if bit_length < 16:
        raise ValueError("Độ dài số nguyên tố phải từ 16 bit trở lên.")
    while True:
        candidate = secrets.randbits(bit_length)
        candidate |= (1 << (bit_length - 1)) | 1
        if is_probable_prime(candidate):
            return candidate


def generate_rsa_keypair(key_bits=512):
    """Nhiệm vụ: gọi bộ sinh p, q rồi tính n, phi(n), e, d và đóng gói hai khóa RSA."""
    if key_bits not in (512, 768, 1024, 2048):
        raise ValueError("Chọn độ dài khóa 512, 768, 1024 hoặc 2048 bit.")
    e = 65537
    half_bits = key_bits // 2
    while True:
        p = generate_prime(half_bits)
        q = generate_prime(key_bits - half_bits)
        if p == q:
            continue
        n = p * q
        if n.bit_length() != key_bits:
            continue
        phi = (p - 1) * (q - 1)
        if gcd(e, phi) == 1:
            break
    d = modular_inverse(e, phi)
    return {
        "public_key": {"e": str(e), "n": str(n)},
        "private_key": {"d": str(d), "n": str(n)},
        "details": {"p": str(p), "q": str(q), "phi": str(phi), "bits": key_bits},
    }
