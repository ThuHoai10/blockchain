"""Module sinh cặp khóa RSA và đánh giá hiệu năng tạo khóa (Phần TV3 - Hoa)."""

import time


# Kiểm tra tính hợp lệ toán học của cặp khóa RSA.
def validate_rsa_keypair(p, q, n, phi, e, d):
    """Kiểm tra các điều kiện toán học hợp lệ của cặp khóa RSA."""
    if p == q:
        return False
    if p * q != n:
        return False
    if (p - 1) * (q - 1) != phi:
        return False
    if not (1 < e < phi):
        return False
    if (e * d) % phi != 1:
        return False
    return True


# Sinh cặp khóa công khai và khóa bí mật RSA.
def generate_rsa_keypair(key_bits=512, prime_generator=None, gcd_func=None, mod_inv_func=None):
    """
    Sinh cặp khóa RSA với độ dài key_bits (512, 768, 1024, 2048).
    Trả về dictionary tương thích API /api/keygen và bổ sung thời gian thực thi.
    """
    # Tải các hàm mặc định nếu chưa được truyền vào.
    if prime_generator is None or gcd_func is None or mod_inv_func is None:
        from modules.modular_arithmetic import gcd as default_gcd
        from modules.modular_arithmetic import modular_inverse as default_mod_inv
        from modules.prime_generation import generate_prime as default_gen_prime

        prime_generator = prime_generator or default_gen_prime
        gcd_func = gcd_func or default_gcd
        mod_inv_func = mod_inv_func or default_mod_inv

    # Chỉ cho phép các độ dài khóa đã được hỗ trợ.
    if key_bits not in (512, 768, 1024, 2048):
        raise ValueError("Chọn độ dài khóa 512, 768, 1024 hoặc 2048 bit.")

    # Bắt đầu tính thời gian tạo khóa.
    start_time = time.perf_counter()
    e = 65537
    half_bits = key_bits // 2

    # Sinh đến khi nhận được hai số nguyên tố khác nhau và hợp lệ.
    while True:
        p = prime_generator(half_bits)
        q = prime_generator(key_bits - half_bits)
        if p == q:
            continue
        n = p * q
        if n.bit_length() != key_bits:
            continue
        phi = (p - 1) * (q - 1)
        if gcd_func(e, phi) == 1:
            break

    # Tính khóa bí mật d là nghịch đảo của e theo modulo phi.
    d = mod_inv_func(e, phi)

    # Kiểm tra lại các điều kiện toán học của cặp khóa.
    if not validate_rsa_keypair(p, q, n, phi, e, d):
        raise RuntimeError("Cặp khóa RSA sinh ra không thỏa mãn điều kiện kiểm định.")

    # Tính thời gian tạo khóa theo mili giây.
    elapsed_ms = round((time.perf_counter() - start_time) * 1000, 3)

    # Trả về khóa công khai, khóa bí mật và thông tin chi tiết.
    return {
        "public_key": {"e": str(e), "n": str(n)},
        "private_key": {"d": str(d), "n": str(n)},
        "details": {
            "p": str(p),
            "q": str(q),
            "phi": str(phi),
            "bits": key_bits,
            "generation_time_ms": elapsed_ms,
            "is_valid": True,
        },
    }


# Đo thời gian tạo khóa trung bình ở nhiều độ dài khóa.
def benchmark_keygen(bit_sizes=(512, 768, 1024, 2048), trials=3):
    """Đo thời gian tạo khóa trung bình qua nhiều kích thước khóa (Giai đoạn 2)."""
    # Danh sách lưu kết quả benchmark cho từng độ dài khóa.
    results = []

    # Lặp qua từng kích thước khóa cần đo.
    for bits in bit_sizes:
        # Danh sách thời gian chạy của các lượt thử.
        times = []
        sample_n_digits = 0

        # Tạo khóa nhiều lần để lấy kết quả trung bình.
        for _ in range(trials):
            res = generate_rsa_keypair(bits)
            times.append(res["details"]["generation_time_ms"])
            sample_n_digits = len(res["public_key"]["n"])

        # Tính thời gian trung bình của các lượt thử.
        avg_ms = round(sum(times) / len(times), 3)

        # Lưu kết quả benchmark của độ dài khóa hiện tại.
        results.append({
            "key_bits": bits,
            "n_digits": sample_n_digits,
            "trials": trials,
            "avg_time_ms": avg_ms,
            "min_time_ms": min(times),
            "max_time_ms": max(times),
        })

    # Trả về danh sách kết quả của tất cả độ dài khóa.
    return results


if __name__ == "__main__":
    print("=== BENCHMARK TẠO CẶP KHÓA RSA (TV3) ===")
    for row in benchmark_keygen():
        print(
            f"Khóa {row['key_bits']}-bit | n dài {row['n_digits']} chữ số | "
            f"Trung bình: {row['avg_time_ms']} ms (Min: {row['min_time_ms']} ms, Max: {row['max_time_ms']} ms)"
        )