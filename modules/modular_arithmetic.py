"""Lũy thừa modulo dùng chung cho Miller–Rabin và RSA."""


def mod_pow(base, exponent, modulus):
    """Tính base^exponent mod modulus bằng bình phương và nhân."""
    if any(type(value) is not int for value in (base, exponent, modulus)):
        raise ValueError("Cơ số, số mũ và modulus phải là số nguyên.")
    if exponent < 0:
        raise ValueError("Số mũ phải không âm.")
    if modulus <= 0:
        raise ValueError("Modulus phải là số nguyên dương.")
    result = 1 % modulus
    base %= modulus
    while exponent > 0:
        # Bit cuối bằng 1: nhân thêm lũy thừa đang xét.
        if exponent & 1:
            result = (result * base) % modulus
        exponent >>= 1
        # Bình phương để chuyển sang bit tiếp theo, luôn giảm modulo.
        base = (base * base) % modulus
    return result
