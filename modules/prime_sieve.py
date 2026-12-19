"""Bộ lọc số nguyên tố nhỏ dùng chung cho sinh số và kiểm tra Miller–Rabin."""

# Danh sách số nguyên tố lẻ dùng để sàng nhanh các ứng viên hợp số.
SMALL_PRIMES = (
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41,
    43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
)


def find_small_prime_divisor(number):
    # Hàm find_small_prime_divisor: trả về ước nguyên tố nhỏ nếu number là hợp số, ngược lại trả None.
    if type(number) is not int:
        raise ValueError("Số cần sàng phải là số nguyên.")
    for prime in SMALL_PRIMES:
        # Không xem chính số nguyên tố đó là ước làm nó thành hợp số.
        if number != prime and number % prime == 0:
            return prime
    return None
