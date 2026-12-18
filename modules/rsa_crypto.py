"""RSA textbook theo byte UTF-8, chỉ dùng minh họa học tập, không có padding."""

from .modular_arithmetic import mod_pow


def _integer(value, label):
    """Nhận số nguyên hoặc chuỗi thập phân, không âm thầm làm tròn số thực."""
    if type(value) is int:
        return value
    if isinstance(value, str) and value and value.isascii() and value.isdecimal():
        return int(value)
    raise ValueError(f"{label} phải là số nguyên hoặc chuỗi số thập phân.")


def _read_key(key, exponent_name):
    """Kiểm tra cấu trúc và miền số; không chứng minh khóa thuộc một cặp RSA."""
    if not isinstance(key, dict) or "n" not in key or exponent_name not in key:
        raise ValueError(f"Khóa phải chứa n và {exponent_name}.")
    n = _integer(key["n"], "Modulus n")
    exponent = _integer(key[exponent_name], "Số mũ của khóa")
    if n <= 255:
        raise ValueError("Modulus n quá nhỏ để mã hóa byte.")
    if exponent <= 0:
        raise ValueError("Số mũ của khóa phải dương.")
    return n, exponent


def encrypt_text(message, public_key):
    """Chuyển UTF-8 thành byte; trả về danh sách chuỗi số như API hiện có."""
    if not isinstance(message, str):
        raise ValueError("Thông điệp phải là văn bản.")
    if not message:
        raise ValueError("Thông điệp không được để trống.")
    n, e = _read_key(public_key, "e")
    # Mỗi byte m được mã hóa thành c = m^e mod n.
    try:
        message_bytes = message.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError("Thông điệp chứa ký tự không thể mã hóa UTF-8.") from error
    return [str(mod_pow(byte, e, n)) for byte in message_bytes]


def decrypt_text(ciphertext, private_key):
    """Giải mã từng số, kiểm tra miền byte rồi khôi phục văn bản UTF-8."""
    if not isinstance(ciphertext, list):
        raise ValueError("Bản mã phải là danh sách số nguyên hoặc chuỗi số thập phân.")
    if not ciphertext:
        raise ValueError("Bản mã không được để trống.")
    n, d = _read_key(private_key, "d")
    decoded = bytearray()
    for item in ciphertext:
        cipher_value = _integer(item, "Phần tử bản mã")
        if not 0 <= cipher_value < n:
            raise ValueError("Giá trị bản mã phải nằm trong miền 0 <= c < n.")
        # Khôi phục byte m = c^d mod n; sai khóa có thể cho số ngoài miền byte.
        value = mod_pow(cipher_value, d, n)
        if value > 255:
            raise ValueError("Bản mã không hợp lệ cho định dạng byte của demo.")
        decoded.append(value)
    try:
        return decoded.decode("utf-8")
    except UnicodeDecodeError as error:
        raise ValueError("Bản mã không giải mã thành UTF-8 hợp lệ.") from error
