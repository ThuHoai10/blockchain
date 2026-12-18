"""Benchmark RSA theo byte của TV4; không tính sinh khóa vào các phép đo."""

import argparse
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import statistics
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.rsa_crypto import decrypt_text, encrypt_text
from modules.rsa_keygen import generate_rsa_keypair

OUTPUT = ROOT / "docs/benchmarks/tv4_rsa_crypto"
TEXTS = {
    "Tiếng Anh": "Hello, RSA!",
    "Tiếng Việt": "Xin chào Hưng!",
    "Chuỗi số": "0123456789",
    "Ký tự đặc biệt": "!@#$%^&*()[]{}",
    "Emoji": "😀🔐🚀",
    "Nhiều dòng": "Dòng 1\nDòng 2\n",
}


def statistics_ms(samples):
    """Độ lệch chuẩn mẫu; một lượt đo có độ lệch chuẩn quy ước bằng 0."""
    return {
        "mean_ms": statistics.mean(samples), "min_ms": min(samples),
        "max_ms": max(samples), "median_ms": statistics.median(samples),
        "stdev_ms": statistics.stdev(samples) if len(samples) > 1 else 0.0,
    }


def exact_byte_message(length):
    """Dùng ASCII để số byte UTF-8 đúng bằng độ dài cấu hình."""
    if type(length) is not int or length <= 0:
        raise ValueError("Độ dài thông điệp phải là số nguyên dương.")
    return ("RSA demo 01234567" * ((length + 15) // 16))[:length]


def measure_case(label, message, keys, runs):
    """Warm-up một vòng, rồi đo riêng hai lời gọi module cho từng lượt."""
    if type(runs) is not int or runs < 1:
        raise ValueError("Số lượt đo phải là số nguyên dương.")
    public, private = keys["public_key"], keys["private_key"]
    cipher = encrypt_text(message, public)
    if decrypt_text(cipher, private) != message:
        raise RuntimeError("Warm-up không khôi phục đúng thông điệp.")
    encryption, decryption, totals, samples = [], [], [], []
    for _ in range(runs):
        start = time.perf_counter()
        cipher = encrypt_text(message, public)
        encryption_ms = (time.perf_counter() - start) * 1000
        start = time.perf_counter()
        restored = decrypt_text(cipher, private)
        decryption_ms = (time.perf_counter() - start) * 1000
        # Kiểm tra và tuần tự hóa nằm ngoài thời gian đo thuật toán.
        if restored != message:
            raise RuntimeError(f"Sai kết quả round-trip ở cấu hình {label}.")
        encryption.append(encryption_ms)
        decryption.append(decryption_ms)
        totals.append(encryption_ms + decryption_ms)
        samples.append({"encryption_ms": encryption_ms, "decryption_ms": decryption_ms,
                        "total_ms": encryption_ms + decryption_ms, "matches": True})
    return {
        "label": label, "key_bits": int(public["n"]).bit_length(),
        "message": message, "character_count": len(message),
        "utf8_byte_count": len(message.encode("utf-8")), "ciphertext_count": len(cipher),
        "ciphertext_json_bytes": len(json.dumps(cipher, separators=(",", ":")).encode("utf-8")),
        "runs": runs, "matches": True,
        "encryption": statistics_ms(encryption), "decryption": statistics_ms(decryption),
        "total": statistics_ms(totals), "samples": samples,
    }


def flatten(row):
    result = {k: v for k, v in row.items() if k not in ("encryption", "decryption", "total", "samples", "message")}
    for operation in ("encryption", "decryption", "total"):
        result.update({f"{operation}_{key}": value for key, value in row[operation].items()})
    return result


def export_results(result, output):
    output.mkdir(parents=True, exist_ok=True)
    (output / "benchmark_results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for group, filename in (("key_size", "key_size_results.csv"),
                            ("message_length", "message_length_results.csv"),
                            ("text_type", "text_type_results.csv")):
        rows = [flatten(row) for row in result[group]]
        with (output / filename).open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    lines = ["# Benchmark mã hóa và giải mã RSA — TV4", "",
             "## Mục tiêu và phương pháp", "",
             "Đánh giá ảnh hưởng của độ dài khóa, độ dài byte UTF-8 và loại văn bản. "
             "Tái sử dụng một cặp khóa cho mỗi cỡ khóa; warm-up một vòng trước từng cấu hình. "
             "Đo riêng lời gọi encrypt_text/decrypt_text bằng perf_counter; không tính sinh khóa, HTTP, JSON hoặc kiểm tra kết quả. "
             "Kiểm tra round-trip trong warm-up và sau mỗi lượt đo.", "",
             "CSV chứa trung bình, min, max, trung vị và độ lệch chuẩn mẫu (đơn vị ms). "
             "JSON giữ toàn bộ mẫu đo. Dung lượng bản mã là số byte JSON UTF-8 dạng mảng chuỗi, không khoảng trắng, không gồm vỏ HTTP.", "",
             "## Môi trường và cấu hình", "", "```json", json.dumps(result["environment"], ensure_ascii=False, indent=2), "```", "",
             f"Thời điểm: {result['created_at']}. Lượt đo/cấu hình: {result['config']['runs']}; chế độ: {result['config']['mode']}.", ""]
    for group, title in (("key_size", "Ảnh hưởng độ dài khóa"), ("message_length", "Ảnh hưởng độ dài thông điệp"), ("text_type", "Các loại văn bản")):
        lines += [f"## {title}", "", "| Cấu hình | Bit khóa | Ký tự | Byte UTF-8 | Phần tử mã | JSON mã (byte) | Mã hóa TB (ms) | Giải mã TB (ms) | Tổng TB (ms) | Khớp |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for row in result[group]:
            lines.append(f"| {row['label']} | {row['key_bits']} | {row['character_count']} | {row['utf8_byte_count']} | {row['ciphertext_count']} | {row['ciphertext_json_bytes']} | {row['encryption']['mean_ms']:.4f} | {row['decryption']['mean_ms']:.4f} | {row['total']['mean_ms']:.4f} | Có |")
        lines.append("")
    first, last = result["key_size"][0], result["key_size"][-1]
    lines += ["## Nhận xét từ lần chạy này", "",
              f"- Giải mã trung bình ở khóa {first['key_bits']} bit: {first['decryption']['mean_ms']:.4f} ms; ở khóa {last['key_bits']} bit: {last['decryption']['mean_ms']:.4f} ms.",
              "- Mỗi byte tạo một phần tử bản mã; tiếng Việt và emoji thường có số byte lớn hơn số code point.",
              "- Số mũ công khai 65537 nhỏ hơn nhiều so với số mũ bí mật; đối chiếu thời gian thực đo trong các bảng để đánh giá chênh lệch.",
              "- Tất cả lượt đo đã khôi phục chính xác thông điệp. Không suy rộng tốc độ từ một máy sang mọi hệ thống.", "",
              "## Hạn chế", "",
              "Chỉ một cặp khóa ngẫu nhiên cho mỗi kích thước, không đại diện mọi khóa. "
              "Nhiễu CPU, tác vụ nền, trạng thái bộ nhớ và số lượt hữu hạn ảnh hưởng thời gian. "
              "Không đặt ngưỡng hiệu năng; đây là RSA textbook theo byte không padding, không dùng bảo vệ dữ liệu thực tế. "
              "Character count là Unicode code point của Python, không phải grapheme nhìn thấy. "
              "Quick giảm số cấu hình/lượt, không dùng thay cho số liệu báo cáo đầy đủ.", ""]
    (output / "benchmark_summary.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=None)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--message-key-bits", type=int, choices=(512, 768, 1024, 2048), default=1024)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    runs = args.runs if args.runs is not None else (2 if args.quick else 5)
    if runs < 1:
        parser.error("--runs phải lớn hơn 0")
    bit_sizes = (512, 1024) if args.quick else (512, 768, 1024, 2048)
    lengths = (16, 32) if args.quick else (16, 32, 64, 128, 256)
    keys = {}
    for bits in sorted(set(bit_sizes) | {args.message_key_bits}):
        print(f"Chuẩn bị khóa {bits} bit (ngoài thời gian đo)...", flush=True)
        keys[bits] = generate_rsa_keypair(bits)
    result = {
        "created_at": datetime.now(timezone(timedelta(hours=7))).isoformat(),
        "environment": {"os": platform.platform(), "python": sys.version,
                        "cpu": platform.processor() or os.environ.get("PROCESSOR_IDENTIFIER", "Không xác định"),
                        "logical_cpu_count": os.cpu_count(), "timer": "time.perf_counter"},
        "config": {"runs": runs, "warmup_roundtrips": 1, "mode": "quick" if args.quick else "full",
                   "key_sizes": bit_sizes, "message_lengths_bytes": lengths,
                   "message_key_bits": args.message_key_bits, "keygen_included": False},
        "source_sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in
                          ("modules/rsa_crypto.py", "modules/modular_arithmetic.py", "modules/rsa_keygen.py")},
    }
    result["key_size"] = [measure_case(f"{bits} bit", TEXTS["Tiếng Việt"], keys[bits], runs) for bits in bit_sizes]
    print("Đã đo ảnh hưởng độ dài khóa.", flush=True)
    result["message_length"] = [measure_case(f"{length} byte", exact_byte_message(length), keys[args.message_key_bits], runs) for length in lengths]
    result["text_type"] = [measure_case(label, message, keys[args.message_key_bits], runs) for label, message in TEXTS.items()]
    export_results(result, args.output)
    print(f"Đã lưu kết quả thật vào {args.output}", flush=True)


if __name__ == "__main__":
    main()
