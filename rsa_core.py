"""Lõi RSA và các hàm tương thích cho ứng dụng demo."""

# Giữ tương thích các đường import cũ, chỉ có một bản cài đặt.
from modules.math_utils import extended_gcd, gcd, mod_inverse, modular_inverse
from modules.modular_arithmetic import mod_pow
from modules.primality_test import (
    is_probable_prime as _is_probable_prime,
    miller_rabin_detailed,
)
from modules.prime_generation import generate_prime_optimized
from modules.rsa_crypto import encrypt_text, decrypt_text
from modules.rsa_keygen import benchmark_keygen, generate_rsa_keypair, validate_rsa_keypair


def is_probable_prime(number, rounds=32):
    """Nhiệm vụ: giữ API cũ (rounds=32) và dùng bộ kiểm tra Miller–Rabin của TV2."""
    return _is_probable_prime(number, k=rounds, pow_function=mod_pow)


def generate_prime(bit_length):
    # Hàm generate_prime: điểm gọi tương thích, chuyển việc sinh số sang bản tối ưu.
    return generate_prime_optimized(bit_length)
