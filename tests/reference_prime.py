"""Bản sinh số nguyên tố cơ bản, chỉ dùng làm đối chứng benchmark/kiểm thử."""

import secrets

from modules.modular_arithmetic import mod_pow


def is_probable_prime_reference(number, rounds=32):
    """Nhiệm vụ đối chứng: giữ bộ lọc nhỏ và Miller–Rabin của bản cơ bản ban đầu."""
    if number < 2:
        return False
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for prime in small_primes:
        if number == prime:
            return True
        if number % prime == 0:
            return False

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


def generate_prime_reference_with_stats(bit_length, rounds=32):
    """Nhiệm vụ đối chứng: sinh số nguyên tố cơ bản và đếm ứng viên đã kiểm tra."""
    if type(bit_length) is not int or bit_length < 16:
        raise ValueError("Độ dài số nguyên tố phải là số nguyên từ 16 bit trở lên.")
    candidate_count = 0
    while True:
        candidate = secrets.randbits(bit_length)
        candidate |= (1 << (bit_length - 1)) | 1
        candidate_count += 1
        if is_probable_prime_reference(candidate, rounds):
            return candidate, candidate_count
