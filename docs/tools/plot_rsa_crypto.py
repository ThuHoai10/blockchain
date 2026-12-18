"""Vẽ 5 biểu đồ TV4 từ JSON thực nghiệm; matplotlib là dependency tùy chọn."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=Path(__file__).resolve().parents[1] / "benchmarks/tv4_rsa_crypto")
    args = parser.parse_args()
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as error:
        raise SystemExit("Cài dependency tùy chọn: python -m pip install -r docs/tools/requirements_tv4.txt") from error
    result = json.loads((args.directory / "benchmark_results.json").read_text(encoding="utf-8"))
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})

    def draw(filename, rows, title, xlabel, ylabel, series, xfield):
        fig, ax = plt.subplots(figsize=(8.5, 5), dpi=240)
        x = list(range(len(rows)))
        width = 0.7 / len(series)
        for index, (label, getter, color) in enumerate(series):
            positions = [value - 0.35 + width / 2 + index * width for value in x]
            values = [getter(row) for row in rows]
            bars = ax.bar(positions, values, width, label=label, color=color)
            ax.bar_label(bars, labels=[f"{v:.3f}" if ylabel.endswith("(ms)") else f"{v:g}" for v in values], padding=3, fontsize=8)
        ax.set_xticks(x, [str(row[xfield]) for row in rows])
        ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
        ax.set_ylim(0, max(getter(row) for _, getter, _ in series for row in rows) * 1.2)
        ax.grid(axis="y", alpha=0.25)
        ax.set_axisbelow(True)
        if len(series) > 1:
            ax.legend()
        fig.text(0.5, 0.015, f"Trung bình {result['config']['runs']} lượt/cấu hình • Không gồm sinh khóa • Dữ liệu thực đo", ha="center", fontsize=8)
        fig.tight_layout(rect=(0, 0.04, 1, 1))
        fig.savefig(args.directory / filename)
        plt.close(fig)

    enc = ("Mã hóa", lambda r: r["encryption"]["mean_ms"], "#397b65")
    dec = ("Giải mã", lambda r: r["decryption"]["mean_ms"], "#487ca7")
    draw("chart_encryption_by_key_size.png", result["key_size"], "Thời gian mã hóa theo độ dài khóa RSA", "Độ dài khóa (bit)", "Thời gian trung bình (ms)", [enc], "key_bits")
    draw("chart_decryption_by_key_size.png", result["key_size"], "Thời gian giải mã theo độ dài khóa RSA", "Độ dài khóa (bit)", "Thời gian trung bình (ms)", [dec], "key_bits")
    draw("chart_encryption_decryption_comparison.png", result["key_size"], "So sánh thời gian mã hóa và giải mã RSA", "Độ dài khóa (bit)", "Thời gian trung bình (ms)", [enc, dec], "key_bits")
    draw("chart_message_length.png", result["message_length"], "Ảnh hưởng độ dài thông điệp đến thời gian RSA", "Dung lượng thông điệp UTF-8 (byte)", "Thời gian trung bình (ms)", [enc, dec], "utf8_byte_count")
    draw("chart_ciphertext_size.png", result["message_length"], "Dung lượng bản mã JSON theo dung lượng thông điệp", "Dung lượng thông điệp UTF-8 (byte)", "Dung lượng JSON bản mã (byte)", [("JSON bản mã", lambda r: r["ciphertext_json_bytes"], "#a97937")], "utf8_byte_count")
    print("Đã tạo 5 biểu đồ PNG từ benchmark_results.json.")


if __name__ == "__main__":
    main()
