"""Sinh và kiểm tra số nguyên tố bằng các bước lọc tối ưu cho RSA demo."""

import secrets

from .modular_arithmetic import mod_pow

# Lọc các hợp số nhỏ trước khi chạy Miller–Rabin tốn nhiều phép lũy thừa modulo.
SMALL_PRIMES = (
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41,
    43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
)


def is_probable_prime_optimized(number, rounds=32, pow_function=mod_pow):
    """Tên hàm: is_probable_prime_optimized.

    Ý nghĩa: sàng các ước nhỏ trước, rồi dùng Miller–Rabin kiểm tra xác suất.
    Đây là hàm kiểm tra được bộ sinh tối ưu gọi cho từng ứng viên.
    """
    if type(rounds) is not int or rounds < 1:
        raise ValueError("Số vòng Miller–Rabin phải là số nguyên dương.")
    if type(number) is not int or number < 2:
        return False
    if number == 2:
        return True
    if number % 2 == 0:
        return False
    for prime in SMALL_PRIMES:
        if number == prime:
            return True
        if number % prime == 0:
            return False

    return _miller_rabin(number, rounds, pow_function)


def _miller_rabin(number, rounds, pow_function):
    """Tên hàm: _miller_rabin.

    Ý nghĩa: thực hiện các vòng Miller–Rabin trên ứng viên đã qua sàng chia nhỏ;
    trả False ngay khi tìm thấy cơ sở chứng minh ứng viên là hợp số.
    """
    # Phân tích n - 1 = d * 2^s với d lẻ để chạy các vòng Miller–Rabin.
    d = number - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    for _ in range(rounds):
        # Chọn cơ sở ngẫu nhiên a trong [2, n - 2] cho vòng Miller–Rabin này.
        witness = secrets.randbelow(number - 3) + 2
        # Tính a^d mod n bằng phép lũy thừa modulo tự cài đặt.
        value = pow_function(witness, d, number)
        if value == 1 or value == number - 1:
            continue
        for _ in range(s - 1):
            value = (value * value) % number
            if value == number - 1:
                break
        else:
            return False
    return True


def generate_prime_optimized_with_stats(bit_length, rounds=32):
    """Tên hàm: generate_prime_optimized_with_stats.

    Ý nghĩa: sinh ứng viên đúng độ dài bit, lọc và kiểm tra đến khi tìm thấy
    số nguyên tố; trả về cả số nguyên tố lẫn số ứng viên đã thử để benchmark.
    """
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
        if is_probable_prime_optimized(candidate, rounds):
            return candidate, candidate_count


def generate_prime_optimized(bit_length, rounds=32):
    """Tên hàm: generate_prime_optimized.

    Ý nghĩa: giao diện sinh số nguyên tố dùng trong ứng dụng; gọi hàm có thống kê
    nhưng chỉ trả lại số nguyên tố, không đưa bộ đếm benchmark vào luồng website.
    """
    prime, _ = generate_prime_optimized_with_stats(bit_length, rounds)
    return prime
