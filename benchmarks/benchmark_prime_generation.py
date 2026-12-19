"""So sánh ngắn gọn thời gian sinh số nguyên tố của hai phiên bản."""

import argparse
import statistics
import time

from modules.prime_generation import generate_prime_optimized_with_stats
from tests.reference_prime import generate_prime_reference_with_stats


def benchmark_generator(generator, bit_length, runs):
    # Hàm benchmark_generator: đo thời gian sinh số và số ứng viên trung bình.
    times = []
    candidate_counts = []

    for _ in range(runs):
        started = time.perf_counter()
        _, candidate_count = generator(bit_length)
        times.append(time.perf_counter() - started)
        candidate_counts.append(candidate_count)

    return statistics.mean(times), statistics.mean(candidate_counts)


def main():
    # Hàm main: nhận cấu hình, đo hai phiên bản và in bảng kết quả ngắn.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bits", type=int, default=256, help="Độ dài bit (mặc định: 256).")
    parser.add_argument("--runs", type=int, default=5, help="Số lần đo (mặc định: 5).")
    args = parser.parse_args()

    if args.bits < 16:
        parser.error("--bits phải từ 16 trở lên.")
    if args.runs < 1:
        parser.error("--runs phải lớn hơn 0.")

    basic_time, basic_candidates = benchmark_generator(
        generate_prime_reference_with_stats, args.bits, args.runs
    )
    optimized_time, optimized_candidates = benchmark_generator(
        generate_prime_optimized_with_stats, args.bits, args.runs
    )
    speedup = basic_time / optimized_time if optimized_time else 0

    print(f"Độ dài số: {args.bits} bit | Số lần đo: {args.runs}")
    print("Phiên bản     Thời gian trung bình (giây)     Ứng viên trung bình")
    print(f"Cơ bản        {basic_time:>10.6f}                       {basic_candidates:.1f}")
    print(f"Tối ưu        {optimized_time:>10.6f}                       {optimized_candidates:.1f}")
    print(f"Bản tối ưu nhanh hơn khoảng {speedup:.2f} lần.")
    print("Kết quả phụ thuộc vào máy tính và các lần sinh ngẫu nhiên.")


if __name__ == "__main__":
    main()
