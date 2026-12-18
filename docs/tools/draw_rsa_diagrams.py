"""Xuất lưu đồ TV4 bằng matplotlib, đồng thời lưu nguồn Mermaid cùng nội dung."""
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "benchmarks/tv4_rsa_crypto"


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    plt.rcParams["font.family"] = "DejaVu Sans"
    OUT.mkdir(parents=True, exist_ok=True)
    diagrams = {
        "flowchart_encryption": ("Luồng mã hóa văn bản RSA", [
            "Nhận message và public_key", "Kiểm tra kiểu, chuỗi không rỗng; n > 255, e > 0",
            "Mã hóa văn bản thành byte UTF-8", "Với mỗi byte m: c = mod_pow(m, e, n)",
            "Trả danh sách chuỗi số thập phân"], {1, 2}),
        "flowchart_decryption": ("Luồng giải mã văn bản RSA", [
            "Nhận ciphertext và private_key", "Kiểm tra danh sách không rỗng; n > 255, d > 0",
            "Kiểm tra mọi phần tử nguyên: 0 ≤ c < n", "Với mỗi c: m = mod_pow(c, d, n)",
            "Kiểm tra 0 ≤ m ≤ 255; ghép byte", "Giải mã byte thành văn bản UTF-8", "Trả văn bản khôi phục"], {1, 2, 4, 5}),
        "flowchart_api_validation": ("Luồng xử lý và kiểm tra dữ liệu API", [
            "Nhận POST từ giao diện Web", "Đường dẫn thuộc API hỗ trợ?", "Đọc body; phân tích JSON object",
            "Kiểm tra trường và kiểu dữ liệu theo route", "Gọi module; đo riêng mã hóa/giải mã",
            "Trả JSON UTF-8: HTTP 200"], {2, 3}),
    }
    for name, (title, labels, checks) in diagrams.items():
        fig, ax = plt.subplots(figsize=(10, 1.25 * len(labels) + 1), dpi=220)
        ax.set(xlim=(0, 10), ylim=(-0.8, len(labels)), title=title)
        ax.axis("off")
        mmd = ["flowchart TD"]
        for i, label in enumerate(labels):
            y = len(labels) - i - 1
            ax.add_patch(FancyBboxPatch((0.4, y), 6.5, .65, boxstyle="round,pad=0.06", facecolor="#e6f2e9", edgecolor="#397b65"))
            ax.text(3.65, y + .325, label, ha="center", va="center", fontsize=10, wrap=True)
            mmd.append(f'  N{i}["{label}"]')
            if i:
                ax.annotate("", (3.65, y + .7), (3.65, y + 1), arrowprops={"arrowstyle": "->", "color": "#397b65"})
                mmd.append(f"  N{i-1} --> N{i}")
            if i in checks or (name == "flowchart_api_validation" and i == 1):
                error_label = "HTTP 404" if name == "flowchart_api_validation" and i == 1 else ("HTTP 400" if name == "flowchart_api_validation" else "ValueError")
                ax.text(8.6, y + .325, error_label, ha="center", va="center", color="#9d382b", bbox={"boxstyle": "round", "facecolor": "#fce7df", "edgecolor": "#b87560"})
                ax.annotate("", (7.8, y + .325), (7, y + .325), arrowprops={"arrowstyle": "->", "color": "#b87560"})
                ax.text(7.3, y + .47, "Lỗi", fontsize=8, color="#9d382b")
                mmd.append(f'  N{i} -->|Lỗi| E{i}["{error_label}"]')
        if name == "flowchart_api_validation":
            ax.text(5, -.55, "Lỗi ngoài dự kiến khi xử lý → HTTP 500 JSON chung; chi tiết chỉ ghi ở terminal.", ha="center", fontsize=9)
            mmd.append('  N4 -->|Lỗi ngoài dự kiến| E500["HTTP 500: thông báo chung"]')
        fig.tight_layout()
        fig.savefig(OUT / f"{name}.png")
        fig.savefig(OUT / f"{name}.svg")
        plt.close(fig)
        (OUT / f"{name}.mmd").write_text("\n".join(mmd) + "\n", encoding="utf-8")

    source = '''sequenceDiagram
    participant U as Giao diện Web
    participant A as REST API
    participant R as Module RSA
    U->>A: POST /api/keygen (bits)
    A->>R: generate_rsa_keypair(bits)
    R-->>A: public_key, private_key, details
    A-->>U: JSON khóa và thời gian sinh khóa
    U->>A: POST /api/encrypt (message, public_key)
    A->>R: encrypt_text(message, public_key)
    R-->>A: ciphertext
    A-->>U: ciphertext và metrics mã hóa
    Note over U: Lưu thông điệp tại lúc mã hóa
    U->>A: POST /api/decrypt (ciphertext, private_key)
    A->>R: decrypt_text(ciphertext, private_key)
    R-->>A: message
    A-->>U: message và metrics giải mã
    Note over U: So sánh với thông điệp đã lưu
'''
    (OUT / "sequence_web_api_rsa.mmd").write_text(source, encoding="utf-8")
    fig, ax = plt.subplots(figsize=(11, 9), dpi=220)
    ax.set(xlim=(0, 10), ylim=(-1, 15), title="Tuần tự giao diện Web – REST API – module RSA")
    ax.axis("off")
    for x, label in ((1, "Giao diện Web"), (5, "REST API"), (9, "Module RSA")):
        ax.text(x, 14, label, ha="center", bbox={"boxstyle": "round,pad=.5", "facecolor": "#e6f2e9"})
        ax.plot([x, x], [-.3, 13.6], "--", color="#a0b3ac")
    messages = [
        (1, 5, "POST /api/keygen (bits)"), (5, 9, "generate_rsa_keypair(bits)"),
        (9, 5, "Khóa và details"), (5, 1, "JSON khóa + thời gian sinh"),
        (1, 5, "POST /api/encrypt (message, public_key)"), (5, 9, "encrypt_text(...)"),
        (9, 5, "ciphertext"), (5, 1, "ciphertext + metrics mã hóa"),
        (1, 5, "POST /api/decrypt (ciphertext, private_key)"), (5, 9, "decrypt_text(...)"),
        (9, 5, "message"), (5, 1, "message + metrics giải mã"),
    ]
    for index, (start, end, text) in enumerate(messages):
        y = 13 - index
        ax.annotate("", (end, y), (start, y), arrowprops={"arrowstyle": "->", "color": "#397b65"})
        ax.text((start + end) / 2, y + .17, text, ha="center", fontsize=8)
    ax.text(1, 5.45, "Lưu thông điệp gốc", ha="center", fontsize=8, color="#9d651d")
    ax.text(1, .45, "Đối chiếu với thông điệp đã lưu", ha="center", fontsize=8, color="#9d651d")
    fig.tight_layout()
    for suffix in ("png", "svg"):
        fig.savefig(OUT / f"sequence_web_api_rsa.{suffix}")
    plt.close(fig)
    # Matplotlib để dấu cách cuối dòng trong SVG; chuẩn hóa để diff sạch.
    for path in OUT.glob("*.svg"):
        source = path.read_text(encoding="utf-8")
        path.write_text("\n".join(line.rstrip() for line in source.splitlines()) + "\n", encoding="utf-8")
    print("Đã xuất 4 sơ đồ PNG/SVG và nguồn Mermaid.")


if __name__ == "__main__":
    main()
