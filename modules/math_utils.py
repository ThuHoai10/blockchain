"""Các thuật toán toán học nền tảng hỗ trợ sinh khóa RSA (Phần TV2 - Đặng Huy Hoán).

Bao gồm:
- gcd(a, b): Thuật toán Euclid tìm ước chung lớn nhất.
- extended_gcd(a, b): Thuật toán Euclid mở rộng dạng lặp tìm (g, x, y) thỏa a*x + b*y = g.
- mod_inverse(a, m): Tìm nghịch đảo modulo a^(-1) mod m phục vụ tính khóa bí mật d.

Không sử dụng math.gcd hay pow(a, b, m) trong mã sản phẩm; hỗ trợ số nguyên rất lớn (>= 2048 bit).
"""


def _require_int(value, name):
    """Kiểm tra chặt chẽ giá trị đầu vào phải là số nguyên (loại trừ bool)."""
    if type(value) is not int:
        raise ValueError(f"Tham số {name} phải là số nguyên.")


def gcd(a, b):
    """Tính ước chung lớn nhất của hai số nguyên a và b bằng thuật toán Euclid dạng lặp.

    Tham số:
        a (int): Số nguyên thứ nhất.
        b (int): Số nguyên thứ hai.

    Trả về:
        int: Ước chung lớn nhất không âm gcd(a, b). Quy ước gcd(0, 0) = 0.
    """
    _require_int(a, "a")
    _require_int(b, "b")

    a = abs(a)
    b = abs(b)
    while b != 0:
        a, b = b, a % b
    return a


def extended_gcd(a, b):
    """Thuật toán Euclid mở rộng dạng lặp tìm (g, x, y) thỏa đẳng thức Bézout a*x + b*y = g.

    Cài đặt bằng vòng lặp (không đệ quy) để tránh tràn ngăn xếp (RecursionError)
    khi xử lý các số nguyên lớn tới 2048 bit trong RSA.

    Tham số:
        a (int): Số nguyên thứ nhất.
        b (int): Số nguyên thứ hai.

    Trả về:
        tuple[int, int, int]: Bộ ba (g, x, y) với g = gcd(a, b) >= 0 và a*x + b*y = g.
    """
    _require_int(a, "a")
    _require_int(b, "b")

    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1

    while r != 0:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
        old_t, t = t, old_t - quotient * t

    # Chuẩn hóa để ước chung lớn nhất g luôn không âm mà vẫn giữ nguyên a*x + b*y = g.
    if old_r < 0:
        old_r, old_s, old_t = -old_r, -old_s, -old_t

    return old_r, old_s, old_t


def mod_inverse(a, m):
    """Tìm nghịch đảo modulo x = a^(-1) mod m thỏa (a * x) % m == 1 và 0 < x < m.

    Tham số:
        a (int): Số nguyên cần tìm nghịch đảo modulo.
        m (int): Modulus nguyên lớn hơn 1.

    Trả về:
        int: Nghịch đảo modulo của a theo modulo m trong đoạn [1, m - 1].

    Ngoại lệ:
        ValueError: Khi đầu vào không phải số nguyên, m <= 1 hoặc gcd(a, m) != 1.
    """
    _require_int(a, "a")
    _require_int(m, "m")

    if m <= 1:
        raise ValueError("Modulus m phải là số nguyên lớn hơn 1.")

    g, x, _ = extended_gcd(a, m)
    if g != 1:
        raise ValueError(
            f"Không tồn tại nghịch đảo modulo của {a} theo modulo {m} vì gcd({a}, {m}) = {g} != 1."
        )
    return x % m


# Giữ tên bí danh tương thích với rsa_core.py và module sinh khóa RSA của TV3.
modular_inverse = mod_inverse
