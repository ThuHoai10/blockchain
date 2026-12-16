"""Module sinh cặp khóa RSA và đánh giá hiệu năng tạo khóa (Phần TV3 - Hoa)."""

import time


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


def generate_rsa_keypair(key_bits=512, prime_generator=None, gcd_func=None, mod_inv_func=None):
    """
    Sinh cặp khóa RSA với độ dài key_bits (512, 768, 1024, 2048).
    Trả về dictionary tương thích API /api/keygen và bổ sung thời gian thực thi.
    """
    # Import mặc định từ rsa_core nếu chưa truyền hàm vào (để dùng độc lập hoặc khi TV1/TV2 tách module)
    if prime_generator is None or gcd_func is None or mod_inv_func is None:
        from rsa_core import gcd as default_gcd
        from rsa_core import generate_prime as default_gen_prime
        from rsa_core import modular_inverse as default_mod_inv

        prime_generator = prime_generator or default_gen_prime
        gcd_func = gcd_func or default_gcd
        mod_inv_func = mod_inv_func or default_mod_inv

    if key_bits not in (512, 768, 1024, 2048):
        raise ValueError("Chọn độ dài khóa 512, 768, 1024 hoặc 2048 bit.")

    start_time = time.perf_counter()
    e = 65537
    half_bits = key_bits // 2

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

    d = mod_inv_func(e, phi)

    if not validate_rsa_keypair(p, q, n, phi, e, d):
        raise RuntimeError("Cặp khóa RSA sinh ra không thỏa mãn điều kiện kiểm định.")

    elapsed_ms = round((time.perf_counter() - start_time) * 1000, 3)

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


def benchmark_keygen(bit_sizes=(512, 768, 1024, 2048), trials=3):
    """Đo thời gian tạo khóa trung bình qua nhiều kích thước khóa (Giai đoạn 2)."""
    results = []
    for bits in bit_sizes:
        times = []
        sample_n_digits = 0
        for _ in range(trials):
            res = generate_rsa_keypair(bits)
            times.append(res["details"]["generation_time_ms"])
            sample_n_digits = len(res["public_key"]["n"])
        avg_ms = round(sum(times) / len(times), 3)
        results.append({
            "key_bits": bits,
            "n_digits": sample_n_digits,
            "trials": trials,
            "avg_time_ms": avg_ms,
            "min_time_ms": min(times),
            "max_time_ms": max(times),
        })
    return results


if __name__ == "__main__":
    print("=== BENCHMARK TẠO CẶP KHÓA RSA (TV3) ===")
    for row in benchmark_keygen():
        print(
            f"Khóa {row['key_bits']}-bit | n dài {row['n_digits']} chữ số | "
            f"Trung bình: {row['avg_time_ms']} ms (Min: {row['min_time_ms']} ms, Max: {row['max_time_ms']} ms)"
        )