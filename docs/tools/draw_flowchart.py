"""Vẽ lưu đồ thuật toán kiểm tra tính nguyên tố Miller-Rabin dạng PNG cho báo cáo Word."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = ROOT / "docs" / "benchmarks" / "flowchart_miller_rabin.png"


def draw_box(ax, cx, cy, w, h, text, fc="#eef5f9", ec="#1f5a78", rounding=0.08, fontsize=8.5, bold=False):
    patch = FancyBboxPatch(
        (cx - w / 2, cy - h / 2), w, h,
        boxstyle=f"round,pad=0.02,rounding_size={rounding}",
        facecolor=fc, edgecolor=ec, linewidth=1.3,
    )
    ax.add_patch(patch)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fontsize,
            fontweight="bold" if bold else "normal", color="#18222c")


def draw_diamond(ax, cx, cy, w, h, text, fc="#fff7e6", ec="#b57614", fontsize=8.2):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, linewidth=1.3))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fontsize, color="#262015")


def arrow(ax, x1, y1, x2, y2, label=None, lx=0, ly=0):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color="#2c3e50", lw=1.2),
    )
    if label:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label,
                fontsize=8, fontweight="bold", color="#2c3e50", ha="center", va="center",
                bbox=dict(facecolor="white", edgecolor="none", pad=1.0))


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    fig, ax = plt.subplots(figsize=(8.0, 9.6), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 12.2)
    ax.axis("off")

    # Nodes
    draw_box(ax, 4.3, 11.6, 4.2, 0.65, "BẮT ĐẦU: Nhập số nguyên n, số vòng k", fc="#dff0d8", ec="#3c763d", rounding=0.25, bold=True)
    draw_diamond(ax, 4.3, 10.35, 4.4, 0.95, "n < 2 hoặc n chẵn (>2)\nhoặc chia hết cho p ≤ 97?")
    draw_box(ax, 8.3, 10.35, 2.7, 0.72, "Trả về HỢP SỐ\n(hoặc n < 2 / NT nhỏ)", fc="#fdecea", ec="#a94442", rounding=0.18)

    draw_box(ax, 4.3, 8.95, 4.8, 0.72, "Phân tích n − 1 = 2^s · d (d lẻ)\nKhởi tạo i = 1")
    draw_diamond(ax, 4.3, 7.65, 3.6, 0.85, "i ≤ k ?")
    draw_box(ax, 8.3, 7.65, 2.8, 0.78, "Trả về CÓ KHẢ NĂNG\nLÀ SỐ NGUYÊN TỐ\n(xác suất sai ≤ 4^(-k))", fc="#dff0d8", ec="#3c763d", rounding=0.18, bold=True)

    draw_box(ax, 4.3, 6.25, 5.2, 0.75, "Chọn ngẫu nhiên a ∈ [2, n − 2]\nTính x = mod_pow(a, d, n)")
    draw_diamond(ax, 4.3, 4.9, 4.0, 0.9, "x = 1 hoặc\nx = n − 1 ?")

    draw_box(ax, 4.3, 3.45, 5.2, 0.85, "Lặp tối đa (s − 1) lần: x = (x · x) mod n\n• Nếu x = n − 1 → vượt qua vòng\n• Nếu x = 1 → dừng sớm (hợp số)")
    draw_diamond(ax, 4.3, 2.0, 4.2, 0.9, "Có đạt x = n − 1\ntrong vòng lặp?")
    draw_box(ax, 8.3, 2.0, 2.8, 0.78, "Trả về HỢP SỐ\n(a là cơ sở làm chứng)", fc="#fdecea", ec="#a94442", rounding=0.18, bold=True)

    draw_box(ax, 0.95, 4.9, 1.55, 0.65, "Tăng i = i + 1\n(vòng kế tiếp)", fc="#eef5f9", ec="#1f5a78")

    # Arrows
    arrow(ax, 4.3, 11.27, 4.3, 10.83)
    arrow(ax, 6.5, 10.35, 6.95, 10.35, label="Đúng", ly=0.22)
    arrow(ax, 4.3, 9.87, 4.3, 9.31, label="Sai (n lẻ > 97)", lx=1.05)
    arrow(ax, 4.3, 8.59, 4.3, 8.08)
    arrow(ax, 6.1, 7.65, 6.9, 7.65, label="Sai", ly=0.22)
    arrow(ax, 4.3, 7.22, 4.3, 6.63, label="Đúng", lx=0.45)
    arrow(ax, 4.3, 5.87, 4.3, 5.35)
    arrow(ax, 2.3, 4.9, 1.73, 4.9, label="Đúng", ly=0.24)

    arrow(ax, 4.3, 4.45, 4.3, 3.88, label="Sai", lx=0.38)
    arrow(ax, 4.3, 3.02, 4.3, 2.45)
    arrow(ax, 6.4, 2.0, 6.9, 2.0, label="Sai", ly=0.22)

    # Loop back from "Có đạt x = n - 1?" (Đúng) to "Tăng i = i + 1"
    ax.plot([2.2, 0.95, 0.95], [2.0, 2.0, 4.57], color="#2c3e50", lw=1.2)
    arrow(ax, 0.95, 4.45, 0.95, 4.57)
    ax.text(1.58, 2.22, "Đúng", fontsize=8, fontweight="bold", color="#2c3e50", ha="center")

    # Loop back from "Tăng i = i + 1" up to "i <= k ?"
    ax.plot([0.95, 0.95, 2.5], [5.23, 7.65, 7.65], color="#2c3e50", lw=1.2)
    arrow(ax, 2.35, 7.65, 2.5, 7.65)

    ax.set_title("Lưu đồ thuật toán kiểm tra tính nguyên tố Miller-Rabin", fontsize=11.5, fontweight="bold", pad=8)
    fig.tight_layout()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PATH, bbox_inches="tight")
    plt.close(fig)
    print(f"Đã tạo lưu đồ: {OUT_PATH}")


if __name__ == "__main__":
    main()
