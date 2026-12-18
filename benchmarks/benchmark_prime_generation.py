"""So sánh thời gian và số ứng viên của bộ sinh cơ bản với bộ sinh tối ưu."""

import argparse
import statistics
import time

from modules.prime_generation import generate_prime_optimized_with_stats
from tests.reference_prime import generate_prime_reference_with_stats


def measure(generator, bit_length, runs):
    """Tên hàm: measure.

    Ý nghĩa: chạy bộ sinh được truyền vào, đo thời gian từng lượt và thu số ứng
    viên; trả về thời gian trung bình, trung vị và số ứng viên trung bình.
    """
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


def main():
    """Tên hàm: main.

    Ý nghĩa: đọc độ dài bit/số lượt từ dòng lệnh, đo bản cơ bản và bản tối ưu,
    sau đó in bảng so sánh cùng hệ số tăng tốc dùng làm số liệu Chương 5.
    """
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
