"""Các thuật toán số học và RSA tự cài đặt phục vụ mục đích học tập."""

import secrets


def mod_pow(base, exponent, modulus):
    """Tính base^exponent mod modulus bằng thuật toán bình phương và nhân."""
    result = 1
    base %= modulus
    while exponent > 0:
        if exponent & 1:
            result = (result * base) % modulus
        exponent >>= 1
        base = (base * base) % modulus
    return result


def gcd(a, b):
    """Tính ước chung lớn nhất bằng thuật toán Euclid."""
    while b:
        a, b = b, a % b
    return abs(a)


def extended_gcd(a, b):
    """Trả về (g, x, y) sao cho ax + by = g = gcd(a, b)."""
    if b == 0:
        return a, 1, 0
    g, x1, y1 = extended_gcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def modular_inverse(a, modulus):
    """Tìm nghịch đảo modulo của a; báo lỗi nếu nghịch đảo không tồn tại."""
    g, x, _ = extended_gcd(a, modulus)
    if g != 1:
        raise ValueError("Không tồn tại nghịch đảo modulo.")
    return x % modulus


def is_probable_prime(number, rounds=32):
    """Kiểm tra nguyên tố xác suất bằng sàng chia nhỏ và Miller–Rabin."""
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
    """Sinh số nguyên tố xác suất có đúng số bit được chỉ định."""
    if bit_length < 16:
        raise ValueError("Độ dài số nguyên tố phải từ 16 bit trở lên.")
    while True:
        candidate = secrets.randbits(bit_length)
        candidate |= (1 << (bit_length - 1)) | 1
        if is_probable_prime(candidate):
            return candidate


def generate_rsa_keypair(key_bits=512):
    """Sinh cặp khóa RSA; trả về khóa công khai, khóa riêng và thông tin học tập."""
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


def encrypt_text(message, public_key):
    """Mã hóa UTF-8 theo từng byte bằng phép RSA cơ bản (không padding)."""
    if not message:
        raise ValueError("Thông điệp không được để trống.")
    n, e = int(public_key["n"]), int(public_key["e"])
    if n <= 255:
        raise ValueError("Modulus n quá nhỏ để mã hóa byte.")
    return [str(mod_pow(byte, e, n)) for byte in message.encode("utf-8")]


def decrypt_text(ciphertext, private_key):
    """Giải mã danh sách số RSA thành chuỗi UTF-8."""
    if not ciphertext:
        raise ValueError("Bản mã không được để trống.")
    n, d = int(private_key["n"]), int(private_key["d"])
    decoded = bytearray()
    for item in ciphertext:
        value = mod_pow(int(item), d, n)
        if value > 255:
            raise ValueError("Bản mã không hợp lệ cho định dạng byte của demo.")
        decoded.append(value)
    try:
        return decoded.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("Bản mã không giải mã thành UTF-8 hợp lệ.") from error
