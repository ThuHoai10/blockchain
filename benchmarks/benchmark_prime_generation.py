"""So sánh thời gian và số ứng viên của bộ sinh cơ bản với bộ sinh tối ưu."""

import argparse
import random
import statistics
import time

from modules.prime_generation import generate_prime_optimized_with_stats
from modules.prime_sieve import find_small_prime_divisor
from modules.primality_test import is_probable_prime
from tests.reference_prime import generate_prime_reference_with_stats


def measure(generator, bit_length, runs):
    # Hàm measure: chạy bộ sinh nhiều lượt, đo thời gian và thống kê số ứng viên.
    durations = []
    candidate_counts = []
    for _ in range(runs):
        started = time.perf_counter()
        _, count = generator(bit_length)
        durations.append(time.perf_counter() - started)
        candidate_counts.append(count)
    return {
        "mean_seconds": statistics.mean(durations),
        "median_seconds": statistics.median(durations),
        "mean_candidates": statistics.mean(candidate_counts),
    }


def _measure_ns(func, runs=31):
    # Hàm _measure_ns: đo hàm bằng đồng hồ độ phân giải cao và trả thống kê mili-giây.
    samples_ms = []
    for _ in range(runs):
        started_ns = time.perf_counter_ns()
        func()
        samples_ms.append((time.perf_counter_ns() - started_ns) / 1_000_000)
    return {
        "runs": runs,
        "median_ms": round(statistics.median(samples_ms), 4),
        "mean_ms": round(statistics.mean(samples_ms), 4),
        "min_ms": round(min(samples_ms), 4),
        "max_ms": round(max(samples_ms), 4),
    }


def _make_odd_random_candidates(bit_length, count, seed):
    # Hàm _make_odd_random_candidates: tạo tập ứng viên lẻ có seed cố định để so sánh công bằng.
    rng = random.Random(seed)
    high_bit = 1 << (bit_length - 1)
    return [rng.getrandbits(bit_length) | high_bit | 1 for _ in range(count)]


def run_exp4_small_prime_sieve():
    # Hàm run_exp4_small_prime_sieve: so sánh thời gian kiểm tra cùng tập ứng viên khi bật/tắt sàng <= 97.
    rows = []
    batch_size = 100
    runs = 31
    for bits in (256, 512, 1024):
        print(f"  [Exp4] Đang so sánh có/không sàng ở {bits} bit ({batch_size} ứng viên x {runs} lần)...", flush=True)
        candidates = _make_odd_random_candidates(bits, batch_size, seed=5000 + bits)

        filtered_count = sum(
            1 for candidate in candidates if find_small_prime_divisor(candidate) is not None
        )
        filtered_pct = round(100.0 * filtered_count / batch_size, 2)

        def _check_batch(use_sieve):
            # Kiểm tra đúng cùng một lô ứng viên để phép so sánh chỉ khác bước sàng.
            for candidate in candidates:
                is_probable_prime(candidate, k=40, use_small_primes=use_sieve)

        no_sieve = _measure_ns(lambda: _check_batch(False), runs=runs)
        with_sieve = _measure_ns(lambda: _check_batch(True), runs=runs)
        speedup = round(no_sieve["median_ms"] / with_sieve["median_ms"], 2) if with_sieve["median_ms"] > 0 else 0.0
        rows.append({
            "bits": bits,
            "candidates": batch_size,
            "runs": runs,
            "filtered_by_sieve": filtered_count,
            "filtered_pct": filtered_pct,
            "no_sieve_median_ms": no_sieve["median_ms"],
            "with_sieve_median_ms": with_sieve["median_ms"],
            "speedup_x": speedup,
        })
    return rows


def main():
    # Hàm main: đọc cấu hình, so sánh benchmark hai phiên bản và in số liệu Chương 5.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bits", type=int, default=256, help="Số bit mỗi số nguyên tố (mặc định 256).")
    parser.add_argument("--runs", type=int, default=20, help="Số lần lặp cho mỗi phiên bản (mặc định 20).")
    args = parser.parse_args()
    if args.bits < 16:
        parser.error("--bits phải từ 16 trở lên.")
    if args.runs < 1:
        parser.error("--runs phải từ 1 trở lên.")

    # Đổi thứ tự chạy luân phiên để giảm ảnh hưởng do một phiên bản luôn chạy trước.
    results = {"basic": [], "optimized": []}
    generators = {
        "basic": generate_prime_reference_with_stats,
        "optimized": generate_prime_optimized_with_stats,
    }
    for run_index in range(args.runs):
        order = ("basic", "optimized") if run_index % 2 == 0 else ("optimized", "basic")
        for name in order:
            results[name].append(measure(generators[name], args.bits, 1))

    summary = {}
    # Tổng hợp các lượt đo thành trung bình, trung vị và số ứng viên trung bình.
    for name, samples in results.items():
        times = [sample["mean_seconds"] for sample in samples]
        candidates = [sample["mean_candidates"] for sample in samples]
        summary[name] = {
            "mean_seconds": statistics.mean(times),
            "median_seconds": statistics.median(times),
            "mean_candidates": statistics.mean(candidates),
        }

    basic = summary["basic"]
    optimized = summary["optimized"]
    # Hệ số lớn hơn 1 nghĩa là bản tối ưu nhanh hơn trong cấu hình vừa đo.
    speedup = basic["mean_seconds"] / optimized["mean_seconds"]
    print(f"Độ dài mỗi số nguyên tố: {args.bits} bit | Số lượt: {args.runs} | Miller–Rabin: 32 vòng")
    print("Phiên bản   TB thời gian (s)   Trung vị (s)   TB ứng viên")
    for name, label in (("basic", "Cơ bản"), ("optimized", "Tối ưu")):
        row = summary[name]
        print(f"{label:<11} {row['mean_seconds']:>15.6f} {row['median_seconds']:>14.6f} {row['mean_candidates']:>13.2f}")
    print(f"Tốc độ trung bình: {speedup:.2f}x (cơ bản / tối ưu)")
    print("Lưu ý: số liệu phụ thuộc máy chạy và nguồn ngẫu nhiên; nên báo cáo nhiều lượt cùng cấu hình.")


if __name__ == "__main__":
    main()
