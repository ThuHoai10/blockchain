"""Vẽ biểu đồ PNG từ kết quả benchmark Miller-Rabin (chỉ phục vụ báo cáo Word)."""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
BENCH_DIR = ROOT / "docs" / "benchmarks"


def configure_style():
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#444444"
    plt.rcParams["axes.linewidth"] = 0.8
    plt.rcParams["grid.alpha"] = 0.35


def plot_exp1(exp1):
    labels = [
        "Số nguyên tố\n256-bit",
        "Hợp số lẻ\nngẫu nhiên",
        "Số Carmichael\n(561..6601)",
        "Giả NT mạnh\ncơ sở 2",
    ]
    means = [r["mean_rounds"] for r in exp1]
    medians = [r["median_rounds"] for r in exp1]

    x = range(len(labels))
    width = 0.36
    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=200)
    b1 = ax.bar([i - width / 2 for i in x], medians, width, label="Trung vị số vòng", color="#1f6f8b")
    b2 = ax.bar([i + width / 2 for i in x], means, width, label="Trung bình số vòng", color="#e07a5f")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(
                f"{h:.2f}",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )

    ax.set_ylabel("Số vòng Miller-Rabin thực tế (k yêu cầu = 40)")
    ax.set_title("Thống kê số vòng Miller-Rabin thực tế theo loại số nguyên")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, 46)
    ax.grid(axis="y", linestyle="--")
    ax.legend()
    fig.tight_layout()
    fig.savefig(BENCH_DIR / "chart_exp1_rounds.png")
    plt.close(fig)


def plot_exp2(exp2):
    bits = [r["bits"] for r in exp2]
    x_pos = list(range(len(bits)))
    prime_ms = [r["prime_median_ms"] for r in exp2]
    comp_ms = [r["semiprime_median_ms"] for r in exp2]

    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=200)
    ax.plot(x_pos, prime_ms, marker="o", linewidth=2.2, color="#1f6f8b", label="Số nguyên tố (chạy đủ 40 vòng)")
    ax.plot(x_pos, comp_ms, marker="s", linewidth=2.0, linestyle="--", color="#e07a5f", label="Hợp số bán nguyên tố p·q (dừng sớm)")

    for idx, (y_p, y_c) in enumerate(zip(prime_ms, comp_ms)):
        ax.annotate(f"{y_p:.2f} ms", (idx, y_p), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8, color="#1f6f8b")
        ax.annotate(f"{y_c:.2f} ms", (idx, y_c), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=7.8, color="#c8553d")

    ax.set_xlabel("Kích thước số nguyên (bit)")
    ax.set_ylabel("Thời gian trung vị (ms) — thang log")
    ax.set_title("Thời gian kiểm tra Miller-Rabin (k = 40, trung vị 31 lượt) theo số bit")
    ax.set_yscale("log")
    ax.set_ylim(min(comp_ms) * 0.35, max(prime_ms) * 2.8)
    ax.set_xticks(x_pos)
    ax.set_xticklabels([f"{b} bit" for b in bits])
    ax.grid(True, which="both", linestyle="--")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(BENCH_DIR / "chart_exp2_bit_sizes.png")
    plt.close(fig)


def plot_exp3(exp3):
    rows_512 = [r for r in exp3 if r["bits"] == 512]
    rows_1024 = [r for r in exp3 if r["bits"] == 1024]
    ks = [r["k"] for r in rows_512]
    t512 = [r["median_ms"] for r in rows_512]
    t1024 = [r["median_ms"] for r in rows_1024]

    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=200)
    ax.plot(ks, t512, marker="o", linewidth=2.2, color="#2a9d8f", label="Số nguyên tố 512-bit")
    ax.plot(ks, t1024, marker="^", linewidth=2.2, color="#264653", label="Số nguyên tố 1024-bit")

    for k_val, y1, y2 in zip(ks, t512, t1024):
        ax.annotate(f"{y1:.2f}", (k_val, y1), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=8, color="#2a9d8f")
        ax.annotate(f"{y2:.2f}", (k_val, y2), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8, color="#264653")

    ax.set_xlabel("Số vòng kiểm tra Miller-Rabin (k)")
    ax.set_ylabel("Thời gian trung vị (ms)")
    ax.set_title("Ảnh hưởng của số vòng k đến thời gian kiểm tra Miller-Rabin (31 lượt)")
    ax.set_xticks(ks)
    ax.grid(True, linestyle="--")
    ax.legend()
    fig.tight_layout()
    fig.savefig(BENCH_DIR / "chart_exp3_rounds_k.png")
    plt.close(fig)


def plot_exp4(exp4):
    labels = [f"{r['bits']} bit" for r in exp4]
    no_sieve = [r["no_sieve_median_ms"] for r in exp4]
    with_sieve = [r["with_sieve_median_ms"] for r in exp4]
    speedups = [r["speedup_x"] for r in exp4]

    x = range(len(labels))
    width = 0.35
    fig, ax = plt.subplots(figsize=(7.6, 4.4), dpi=200)
    b1 = ax.bar([i - width / 2 for i in x], no_sieve, width, label="Không sàng số nguyên tố nhỏ", color="#c8553d")
    b2 = ax.bar([i + width / 2 for i in x], with_sieve, width, label="Có sàng số nguyên tố nhỏ (≤ 97)", color="#2a9d8f")

    for idx, (bar1, bar2) in enumerate(zip(b1, b2)):
        h1, h2 = bar1.get_height(), bar2.get_height()
        ax.annotate(f"{h1:.1f} ms", (bar1.get_x() + bar1.get_width() / 2, h1), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)
        ax.annotate(f"{h2:.1f} ms\n({speedups[idx]}x)", (bar2.get_x() + bar2.get_width() / 2, h2), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8, fontweight="bold")

    ax.set_ylabel("Thời gian trung vị cho 100 ứng viên lẻ (ms)")
    ax.set_title("So sánh hiệu năng kiểm tra có / không có sàng số nguyên tố nhỏ (≤ 97)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9.5)
    ax.set_ylim(0, max(no_sieve) * 1.22)
    ax.grid(axis="y", linestyle="--")
    ax.legend()
    fig.tight_layout()
    fig.savefig(BENCH_DIR / "chart_exp4_small_prime_sieve.png")
    plt.close(fig)


def main():
    data = json.loads((BENCH_DIR / "benchmark_results.json").read_text(encoding="utf-8"))
    configure_style()
    plot_exp1(data["exp1_rounds_stats"])
    plot_exp2(data["exp2_bit_sizes"])
    plot_exp3(data["exp3_rounds_k"])
    plot_exp4(data["exp4_small_prime_sieve"])
    print("Đã vẽ 4 biểu đồ PNG vào docs/benchmarks/.")


if __name__ == "__main__":
    main()
