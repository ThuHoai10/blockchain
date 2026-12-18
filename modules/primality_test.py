"""Kiểm tra tính nguyên tố xác suất Miller-Rabin (Phần TV2 - Đặng Huy Hoán).

Sử dụng hàm lũy thừa modulo mod_pow tự cài đặt trong modules/modular_arithmetic.py,
không dùng pow(a, b, n) hay thư viện toán/mật mã bên ngoài.
Hỗ trợ kiểm tra số nguyên lớn đến 2048 bit trở lên.
"""

import secrets
import time

from .modular_arithmetic import mod_pow

# Danh sách các số nguyên tố lẻ nhỏ đến 97 (đồng bộ với bộ lọc của TV1).
# Giúp loại nhanh phần lớn hợp số trước khi chạy Miller-Rabin.
SMALL_PRIMES = (
    3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41,
    43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
)


def _validate_inputs(n, k):
    """Kiểm tra tính hợp lệ của số nguyên n và số vòng kiểm tra k."""
    if type(n) is not int:
        raise ValueError("Giá trị n cần kiểm tra phải là số nguyên.")
    if type(k) is not int or k <= 0:
        raise ValueError("Số vòng kiểm tra k phải là số nguyên dương.")


def decompose_n_minus_1(n):
    """Phân tích n - 1 = (2^s) * d với d là số nguyên dương lẻ.

    Tham số:
        n (int): Số nguyên lẻ lớn hơn hoặc bằng 3.

    Trả về:
        tuple[int, int]: Cặp (s, d) thỏa n - 1 == (2^s) * d và d % 2 == 1.
    """
    if type(n) is not int or n < 3 or n % 2 == 0:
        raise ValueError("Chỉ phân tích n - 1 = 2^s * d cho số nguyên lẻ n >= 3.")

    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    return s, d


def choose_random_base(n):
    """Chọn ngẫu nhiên một cơ sở a trong đoạn [2, n - 2] bằng nguồn ngẫu nhiên an toàn.

    Tham số:
        n (int): Số nguyên lớn hơn hoặc bằng 4.

    Trả về:
        int: Cơ sở ngẫu nhiên a thỏa 2 <= a <= n - 2.
    """
    if type(n) is not int or n < 4:
        raise ValueError("Cần n >= 4 để chọn cơ sở ngẫu nhiên a trong đoạn [2, n - 2].")
    return secrets.randbelow(n - 3) + 2


def _evaluate_round(n, a, s, d, pow_function=mod_pow):
    """Chạy một vòng Miller-Rabin và trả về cặp (passed, initial_mod = a^d mod n)."""
    x = pow_function(a, d, n)
    initial_mod = x
    if x == 1 or x == n - 1:
        return True, initial_mod

    for _ in range(s - 1):
        x = (x * x) % n
        if x == n - 1:
            return True, initial_mod
        if x == 1:
            # Phát hiện căn bậc hai không tầm thường của 1 mod n => chắc chắn hợp số.
            return False, initial_mod

    return False, initial_mod


def miller_rabin_single_round(n, a, s, d, pow_function=mod_pow):
    """Thực hiện một vòng kiểm tra Miller-Rabin cho số lẻ n >= 5 với cơ sở a.

    Điều kiện vượt qua vòng:
        1. a^d mod n == 1, hoặc
        2. Tồn tại r trong {0, 1, ..., s - 1} sao cho a^(2^r * d) mod n == n - 1.

    Tham số:
        n (int): Số nguyên lẻ cần kiểm tra (n >= 5).
        a (int): Cơ sở kiểm tra trong đoạn [2, n - 2].
        s (int): Số mũ của 2 trong phân tích n - 1 = 2^s * d.
        d (int): Phần lẻ trong phân tích n - 1 = 2^s * d.
        pow_function (callable): Hàm lũy thừa modulo (mặc định là mod_pow của nhóm).

    Trả về:
        bool: True nếu n vượt qua vòng kiểm tra với cơ sở a;
              False nếu a là cơ sở làm chứng khẳng định n là hợp số.
    """
    passed, _ = _evaluate_round(n, a, s, d, pow_function=pow_function)
    return passed


def is_probable_prime(n, k=40, use_small_primes=True, pow_function=mod_pow):
    """Kiểm tra n có khả năng là số nguyên tố bằng thuật toán Miller-Rabin k vòng.

    Tham số:
        n (int): Số nguyên cần kiểm tra.
        k (int): Số vòng kiểm tra Miller-Rabin (mặc định 40, xác suất sai tối đa 4^-40).
        use_small_primes (bool): Có lọc trước bằng danh sách số nguyên tố nhỏ <= 97 hay không.
        pow_function (callable): Hàm lũy thừa modulo dùng chung (mặc định mod_pow).

    Trả về:
        bool: True nếu n có khả năng là số nguyên tố, False nếu n < 2 hoặc là hợp số.
    """
    _validate_inputs(n, k)

    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0:
        return False

    if use_small_primes:
        for prime in SMALL_PRIMES:
            if n == prime:
                return True
            if n % prime == 0:
                return False

    s, d = decompose_n_minus_1(n)
    for _ in range(k):
        a = choose_random_base(n)
        if not miller_rabin_single_round(n, a, s, d, pow_function=pow_function):
            return False
    return True


def miller_rabin_detailed(n, k=40, use_small_primes=True, pow_function=mod_pow):
    """Kiểm tra Miller-Rabin và trả về thông tin chi tiết từng vòng cho giao diện & thống kê.

    Tham số:
        n (int): Số nguyên cần kiểm tra.
        k (int): Số vòng kiểm tra Miller-Rabin (mặc định 40).
        use_small_primes (bool): Có lọc nhanh bằng các số nguyên tố nhỏ <= 97 hay không.
        pow_function (callable): Hàm lũy thừa modulo (mặc định mod_pow).

    Trả về:
        dict: Gồm các trường:
            - n (int): Số được kiểm tra.
            - bit_length (int): Số bit của n (0 nếu n <= 0).
            - k_requested (int): Số vòng k được yêu cầu.
            - is_probable_prime (bool): Kết luận dạng boolean.
            - result (str): "có khả năng là số nguyên tố" hoặc "hợp số".
            - reason (str): Giải thích ngắn gọn kết luận.
            - s (int | None), d (int | None): Tham số phân tích n - 1 = 2^s * d.
            - rounds (list[dict]): Danh sách từng vòng gồm round, base, initial_mod, passed, status.
            - rounds_run (int): Số vòng Miller-Rabin thực tế đã chạy.
            - witness (int | None): Cơ sở làm chứng hợp số (nếu dừng ở Miller-Rabin).
            - small_divisor (int | None): Ước nguyên tố nhỏ (nếu dừng ở bước lọc nhanh).
            - elapsed_ms (float): Thời gian thực thi tính bằng mili-giây.
    """
    _validate_inputs(n, k)
    started_ns = time.perf_counter_ns()

    def _build_response(
        is_prime_flag,
        result_label,
        reason,
        s_val=None,
        d_val=None,
        rounds_log=None,
        witness=None,
        small_divisor=None,
    ):
        elapsed_ms = (time.perf_counter_ns() - started_ns) / 1_000_000
        log = rounds_log if rounds_log is not None else []
        return {
            "n": n,
            "bit_length": n.bit_length() if n > 0 else 0,
            "k_requested": k,
            "is_probable_prime": is_prime_flag,
            "result": result_label,
            "reason": reason,
            "s": s_val,
            "d": d_val,
            "rounds": log,
            "rounds_run": len(log),
            "witness": witness,
            "small_divisor": small_divisor,
            "elapsed_ms": elapsed_ms,
        }

    # Trường hợp đặc biệt: n < 2 không phải số nguyên tố.
    if n < 2:
        return _build_response(
            False,
            "không phải số nguyên tố",
            "Số nguyên nhỏ hơn 2 không phải là số nguyên tố.",
        )

    if n in (2, 3):
        return _build_response(
            True,
            "có khả năng là số nguyên tố",
            f"n = {n} là số nguyên tố nhỏ cơ bản.",
        )

    if n % 2 == 0:
        return _build_response(
            False,
            "hợp số",
            "Số chẵn lớn hơn 2 luôn chia hết cho 2.",
            small_divisor=2,
        )

    if use_small_primes:
        for prime in SMALL_PRIMES:
            if n == prime:
                return _build_response(
                    True,
                    "có khả năng là số nguyên tố",
                    f"n = {n} thuộc danh sách số nguyên tố nhỏ đã biết.",
                )
            if n % prime == 0:
                return _build_response(
                    False,
                    "hợp số",
                    f"n chia hết cho số nguyên tố nhỏ {prime}.",
                    small_divisor=prime,
                )

    s, d = decompose_n_minus_1(n)
    rounds_log = []

    for round_index in range(1, k + 1):
        a = choose_random_base(n)
        passed, initial_mod = _evaluate_round(n, a, s, d, pow_function=pow_function)

        rounds_log.append({
            "round": round_index,
            "base": a,
            "initial_mod": initial_mod,
            "passed": passed,
            "status": "vượt qua" if passed else "hợp số (cơ sở làm chứng)",
        })

        if not passed:
            return _build_response(
                False,
                "hợp số",
                f"Phát hiện cơ sở làm chứng hợp số a = {a} tại vòng {round_index}.",
                s_val=s,
                d_val=d,
                rounds_log=rounds_log,
                witness=a,
            )

    return _build_response(
        True,
        "có khả năng là số nguyên tố",
        f"Vượt qua toàn bộ {k} vòng Miller-Rabin (xác suất sai lý thuyết <= 4^(-{k})).",
        s_val=s,
        d_val=d,
        rounds_log=rounds_log,
    )
