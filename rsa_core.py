"""Lõi RSA và các hàm tương thích cho ứng dụng demo."""

# Giữ tương thích các đường import cũ, chỉ có một bản cài đặt.
from modules.modular_arithmetic import mod_pow
from modules.prime_generation import (
    generate_prime_optimized,
    is_probable_prime_optimized,
)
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
    """Nhiệm vụ: giữ API cũ và dùng bộ kiểm tra Miller–Rabin tối ưu."""
    return is_probable_prime_optimized(number, rounds, pow_function=mod_pow)


def generate_prime(bit_length):
    """Nhiệm vụ chính: dùng duy nhất bộ sinh số nguyên tố tối ưu cho ứng dụng."""
    return generate_prime_optimized(bit_length)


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
