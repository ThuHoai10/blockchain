"""Benchmark thực nghiệm cho thuật toán kiểm tra tính nguyên tố Miller-Rabin (Giai đoạn 2 - TV2).

Phương pháp đo đồng nhất với mục 4.1.3 báo cáo nhóm:
- Mỗi cấu hình đo 31 lần bằng time.perf_counter_ns(), lấy trung vị và quy đổi sang mili-giây (ms).
- Chỉ dùng thư viện chuẩn Python; xuất kết quả ra CSV, JSON và bảng Markdown trong docs/benchmarks/.
"""

import csv
import json
import os
from pathlib import Path
import platform
import random
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.primality_test import (
    SMALL_PRIMES,
    is_probable_prime,
    miller_rabin_detailed,
)
from modules.prime_generation import generate_prime_optimized

OUT_DIR = ROOT / "docs" / "benchmarks"
RUNS = 31


def _measure_ns(func, runs=RUNS):
    """Đo một hàm `runs` lần bằng perf_counter_ns() và trả về thống kê theo ms."""
    samples_ns = []
    for _ in range(runs):
        t0 = time.perf_counter_ns()
        func()
        samples_ns.append(time.perf_counter_ns() - t0)
    samples_ms = [ns / 1_000_000 for ns in samples_ns]
    return {
        "runs": runs,
        "median_ms": round(statistics.median(samples_ms), 4),
        "mean_ms": round(statistics.mean(samples_ms), 4),
        "min_ms": round(min(samples_ms), 4),
        "max_ms": round(max(samples_ms), 4),
    }


def _make_fixed_prime(bit_length):
    """Sinh một số nguyên tố chắc chắn có đúng `bit_length` bit."""
    return generate_prime_optimized(bit_length, rounds=40)


def _make_odd_random_candidates(bit_length, count, seed):
    """Sinh tập cố định các ứng viên lẻ đúng `bit_length` bit để so sánh công bằng."""
    rng = random.Random(seed)
    candidates = []
    high_bit = 1 << (bit_length - 1)
    for _ in range(count):
        c = rng.getrandbits(bit_length) | high_bit | 1
        candidates.append(c)
    return candidates


def run_exp1_rounds_statistics():
    """Thí nghiệm 1: Thống kê số vòng Miller-Rabin thực tế (k = 40)."""
    k = 40
    rows = []

    # 1. Nhóm 31 số nguyên tố 256-bit (kỳ vọng luôn chạy đủ 40 vòng).
    primes_256 = [_make_fixed_prime(256) for _ in range(RUNS)]
    prime_rounds = [miller_rabin_detailed(p, k=k, use_small_primes=True)["rounds_run"] for p in primes_256]
    rows.append({
        "group": "Số nguyên tố 256-bit (có sàng ≤ 97)",
        "samples": len(prime_rounds),
        "k_requested": k,
        "median_rounds": round(statistics.median(prime_rounds), 2),
        "mean_rounds": round(statistics.mean(prime_rounds), 2),
        "min_rounds": min(prime_rounds),
        "max_rounds": max(prime_rounds),
        "stop_round1_pct": round(100.0 * sum(1 for r in prime_rounds if r == 1) / len(prime_rounds), 2),
    })

    # 2. Nhóm 200 hợp số lẻ ngẫu nhiên 256-bit (tắt sàng để đo trực tiếp Miller-Rabin).
    rng = random.Random(202601)
    composites_256 = []
    while len(composites_256) < 200:
        cand = rng.getrandbits(256) | (1 << 255) | 1
        if not is_probable_prime(cand, k=10, use_small_primes=True):
            composites_256.append(cand)
    comp_rounds = [miller_rabin_detailed(c, k=k, use_small_primes=False)["rounds_run"] for c in composites_256]
    rows.append({
        "group": "Hợp số lẻ ngẫu nhiên 256-bit (không sàng)",
        "samples": len(comp_rounds),
        "k_requested": k,
        "median_rounds": round(statistics.median(comp_rounds), 2),
        "mean_rounds": round(statistics.mean(comp_rounds), 2),
        "min_rounds": min(comp_rounds),
        "max_rounds": max(comp_rounds),
        "stop_round1_pct": round(100.0 * sum(1 for r in comp_rounds if r == 1) / len(comp_rounds), 2),
    })

    # 3. Nhóm số Carmichael (561, 1105, 1729, 2465, 6601) - mỗi số chạy 31 lần, tắt sàng.
    carmichael = [561, 1105, 1729, 2465, 6601]
    carm_rounds = [
        miller_rabin_detailed(n, k=k, use_small_primes=False)["rounds_run"]
        for n in carmichael
        for _ in range(RUNS)
    ]
    rows.append({
        "group": "Số Carmichael (561..6601, không sàng)",
        "samples": len(carm_rounds),
        "k_requested": k,
        "median_rounds": round(statistics.median(carm_rounds), 2),
        "mean_rounds": round(statistics.mean(carm_rounds), 2),
        "min_rounds": min(carm_rounds),
        "max_rounds": max(carm_rounds),
        "stop_round1_pct": round(100.0 * sum(1 for r in carm_rounds if r == 1) / len(carm_rounds), 2),
    })

    # 4. Nhóm giả nguyên tố mạnh cơ sở 2 (2047, 3277, 4033) - mỗi số chạy 31 lần, tắt sàng.
    strong_psp2 = [2047, 3277, 4033]
    spsp_rounds = [
        miller_rabin_detailed(n, k=k, use_small_primes=False)["rounds_run"]
        for n in strong_psp2
        for _ in range(RUNS)
    ]
    rows.append({
        "group": "Giả nguyên tố mạnh cơ sở 2 (2047, 3277, 4033, không sàng)",
        "samples": len(spsp_rounds),
        "k_requested": k,
        "median_rounds": round(statistics.median(spsp_rounds), 2),
        "mean_rounds": round(statistics.mean(spsp_rounds), 2),
        "min_rounds": min(spsp_rounds),
        "max_rounds": max(spsp_rounds),
        "stop_round1_pct": round(100.0 * sum(1 for r in spsp_rounds if r == 1) / len(spsp_rounds), 2),
    })

    return rows


def run_exp2_bit_sizes():
    """Thí nghiệm 2: Thời gian kiểm tra Miller-Rabin (k = 40) theo kích thước bit 64..2048."""
    bit_sizes = [64, 128, 256, 512, 1024, 2048]
    rows = []
    primes_by_bits = {}

    for bits in bit_sizes:
        print(f"  [Exp2] Đang đo kích thước {bits} bit (31 lần, k=40)...", flush=True)
        prime_n = _make_fixed_prime(bits)
        primes_by_bits[bits] = prime_n

        # Tạo hợp số khó (tích 2 số nguyên tố lớn p*q, không chia hết cho số nguyên tố nhỏ <= 97).
        half = bits // 2
        p1 = _make_fixed_prime(half)
        p2 = _make_fixed_prime(bits - half)
        while p1 == p2:
            p2 = _make_fixed_prime(bits - half)
        semiprime_n = p1 * p2

        prime_stats = _measure_ns(lambda n=prime_n: is_probable_prime(n, k=40, use_small_primes=True), runs=RUNS)
        comp_stats = _measure_ns(lambda n=semiprime_n: is_probable_prime(n, k=40, use_small_primes=True), runs=RUNS)

        rows.append({
            "bits": bits,
            "k": 40,
            "runs": RUNS,
            "prime_median_ms": prime_stats["median_ms"],
            "prime_mean_ms": prime_stats["mean_ms"],
            "prime_min_ms": prime_stats["min_ms"],
            "prime_max_ms": prime_stats["max_ms"],
            "semiprime_median_ms": comp_stats["median_ms"],
            "semiprime_mean_ms": comp_stats["mean_ms"],
        })

    return rows, primes_by_bits


def run_exp3_rounds_k(primes_by_bits):
    """Thí nghiệm 3: Ảnh hưởng của số vòng k (1, 5, 10, 20, 40) đến thời gian và xác suất sai."""
    k_values = [1, 5, 10, 20, 40]
    rows = []
    for bits in (512, 1024):
        prime_n = primes_by_bits[bits]
        for k in k_values:
            print(f"  [Exp3] Đang đo {bits} bit với k = {k} (31 lần)...", flush=True)
            stats = _measure_ns(lambda n=prime_n, rounds=k: is_probable_prime(n, k=rounds, use_small_primes=True), runs=RUNS)
            error_bound = 4.0 ** (-k)
            rows.append({
                "bits": bits,
                "k": k,
                "runs": RUNS,
                "median_ms": stats["median_ms"],
                "mean_ms": stats["mean_ms"],
                "min_ms": stats["min_ms"],
                "max_ms": stats["max_ms"],
                "max_error_formula": f"4^(-{k})",
                "max_error_sci": f"{error_bound:.2e}",
            })
    return rows


def run_exp4_small_prime_sieve():
    """Thí nghiệm 4: So sánh có/không có sàng số nguyên tố nhỏ (<= 97) trên tập 100 ứng viên lẻ."""
    rows = []
    batch_size = 100
    for bits in (256, 512, 1024):
        print(f"  [Exp4] Đang so sánh có/không sàng ở {bits} bit ({batch_size} ứng viên x 31 lần)...", flush=True)
        candidates = _make_odd_random_candidates(bits, batch_size, seed=5000 + bits)

        filtered_count = sum(
            1 for c in candidates if any(c % p == 0 and c != p for p in SMALL_PRIMES)
        )
        filtered_pct = round(100.0 * filtered_count / batch_size, 2)

        def _check_batch(use_sieve):
            for c in candidates:
                is_probable_prime(c, k=40, use_small_primes=use_sieve)

        no_sieve = _measure_ns(lambda: _check_batch(False), runs=RUNS)
        with_sieve = _measure_ns(lambda: _check_batch(True), runs=RUNS)
        speedup = round(no_sieve["median_ms"] / with_sieve["median_ms"], 2) if with_sieve["median_ms"] > 0 else 0.0

        rows.append({
            "bits": bits,
            "candidates": batch_size,
            "runs": RUNS,
            "filtered_by_sieve": filtered_count,
            "filtered_pct": filtered_pct,
            "no_sieve_median_ms": no_sieve["median_ms"],
            "with_sieve_median_ms": with_sieve["median_ms"],
            "speedup_x": speedup,
        })
    return rows


def _write_csv(path, rows):
    if not rows:
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _write_markdown(path, env_info, exp1, exp2, exp3, exp4):
    lines = [
        "# Kết quả Benchmark Miller-Rabin (Giai đoạn 2 — Thành viên 2)",
        "",
        "## Môi trường đo thực tế",
        f"- Hệ điều hành: `{env_info['os']}`",
        f"- Kiến trúc / Bộ xử lý: `{env_info['processor']}` ({env_info['cpu_count']} luồng logic)",
        f"- Phiên bản Python: `{env_info['python_version']}`",
        f"- Phương pháp đo: `{RUNS}` lượt mỗi cấu hình bằng `time.perf_counter_ns()`, lấy **trung vị** (đổi sang ms).",
        "",
        "## Thí nghiệm 1: Thống kê số vòng Miller-Rabin thực tế (k = 40)",
        "",
        "| Nhóm mẫu | Số mẫu | k yêu cầu | Trung vị (vòng) | Trung bình (vòng) | Min | Max | Dừng ở vòng 1 (%) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in exp1:
        lines.append(
            f"| {r['group']} | {r['samples']} | {r['k_requested']} | {r['median_rounds']} | "
            f"{r['mean_rounds']} | {r['min_rounds']} | {r['max_rounds']} | {r['stop_round1_pct']}% |"
        )

    lines += [
        "",
        "## Thí nghiệm 2: Thời gian kiểm tra theo kích thước bit (k = 40, 31 lượt)",
        "",
        "| Kích thước (bit) | Trung vị NT (ms) | Trung bình NT (ms) | Min NT (ms) | Max NT (ms) | Trung vị hợp số p·q (ms) |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for r in exp2:
        lines.append(
            f"| {r['bits']} | {r['prime_median_ms']:.4f} | {r['prime_mean_ms']:.4f} | "
            f"{r['prime_min_ms']:.4f} | {r['prime_max_ms']:.4f} | {r['semiprime_median_ms']:.4f} |"
        )

    lines += [
        "",
        "## Thí nghiệm 3: Ảnh hưởng của số vòng k đến thời gian và xác suất sai (31 lượt)",
        "",
        "| Kích thước (bit) | Số vòng k | Trung vị (ms) | Trung bình (ms) | Cận trên xác suất sai | Giá trị khoa học |",
        "|---:|---:|---:|---:|---|---:|",
    ]
    for r in exp3:
        lines.append(
            f"| {r['bits']} | {r['k']} | {r['median_ms']:.4f} | {r['mean_ms']:.4f} | "
            f"`{r['max_error_formula']}` | `{r['max_error_sci']}` |"
        )

    lines += [
        "",
        "## Thí nghiệm 4: So sánh có / không có sàng số nguyên tố nhỏ ≤ 97 (100 ứng viên lẻ × 31 lượt)",
        "",
        "| Kích thước (bit) | Số ứng viên | Loại bởi sàng | Tỷ lệ loại (%) | Không sàng — Trung vị (ms) | Có sàng — Trung vị (ms) | Hệ số tăng tốc |",
        "|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in exp4:
        lines.append(
            f"| {r['bits']} | {r['candidates']} | {r['filtered_by_sieve']} | {r['filtered_pct']}% | "
            f"{r['no_sieve_median_ms']:.4f} | {r['with_sieve_median_ms']:.4f} | {r['speedup_x']}x |"
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    env_info = {
        "os": platform.platform(),
        "processor": platform.processor() or platform.machine(),
        "cpu_count": os.cpu_count(),
        "python_version": platform.python_version(),
        "runs_per_config": RUNS,
    }

    print("=== BẮT ĐẦU BENCHMARK MILLER-RABIN (TV2) ===", flush=True)
    exp1 = run_exp1_rounds_statistics()
    exp2, primes_by_bits = run_exp2_bit_sizes()
    exp3 = run_exp3_rounds_k(primes_by_bits)
    exp4 = run_exp4_small_prime_sieve()

    _write_csv(OUT_DIR / "exp1_rounds_stats.csv", exp1)
    _write_csv(OUT_DIR / "exp2_bit_sizes.csv", exp2)
    _write_csv(OUT_DIR / "exp3_rounds_k.csv", exp3)
    _write_csv(OUT_DIR / "exp4_small_prime_sieve.csv", exp4)

    payload = {
        "environment": env_info,
        "exp1_rounds_stats": exp1,
        "exp2_bit_sizes": exp2,
        "exp3_rounds_k": exp3,
        "exp4_small_prime_sieve": exp4,
    }
    (OUT_DIR / "benchmark_results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    _write_markdown(OUT_DIR / "benchmark_summary.md", env_info, exp1, exp2, exp3, exp4)
    print(f"=== HOÀN TẤT! Đã lưu kết quả vào {OUT_DIR} ===", flush=True)


if __name__ == "__main__":
    main()
