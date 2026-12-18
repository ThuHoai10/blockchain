"""Máy chủ HTTP cục bộ cho giao diện trình diễn sinh khóa RSA."""

import json
import logging
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from rsa_core import decrypt_text, encrypt_text, generate_rsa_keypair, miller_rabin_detailed

HOST = "127.0.0.1"
PORT = 8000
ROOT = Path(__file__).resolve().parent
MAX_PRIMALITY_DIGITS = 1500
MAX_PRIMALITY_ROUNDS = 200


def _parse_key_bits(value):
    """Không làm tròn số thực hoặc coi boolean là số bit."""
    if isinstance(value, str) and value.isascii() and value.isdecimal():
        value = int(value)
    if type(value) is not int or value not in (512, 768, 1024, 2048):
        raise ValueError("Độ dài khóa phải là số nguyên 512, 768, 1024 hoặc 2048 bit.")
    return value


def _require_fields(data, *fields):
    for field in fields:
        if field not in data:
            raise ValueError(f"Thiếu trường '{field}'.")


def _parse_primality_request(data):
    """Kiểm tra dữ liệu đầu vào cho API /api/primality và trả về (n, k, use_small_primes)."""
    if not isinstance(data, dict) or "number" not in data:
        raise ValueError("Thiếu trường 'number' cần kiểm tra.")

    raw_number = data["number"]
    if type(raw_number) is int:
        n = raw_number
    elif isinstance(raw_number, str):
        cleaned = raw_number.strip().replace("_", "").replace(" ", "")
        if not cleaned:
            raise ValueError("Vui lòng nhập một số nguyên.")
        sign = ""
        digits = cleaned
        if cleaned[0] in ("+", "-"):
            sign = cleaned[0]
            digits = cleaned[1:]
        if not digits or not digits.isascii() or not digits.isdecimal():
            raise ValueError("Giá trị nhập vào phải là số nguyên hợp lệ (chỉ gồm chữ số 0-9 và dấu tùy chọn).")
        if len(digits) > MAX_PRIMALITY_DIGITS:
            raise ValueError(f"Số nguyên vượt quá giới hạn {MAX_PRIMALITY_DIGITS} chữ số cho giao diện web.")
        n = int(sign + digits)
    else:
        raise ValueError("Giá trị 'number' phải là chuỗi số nguyên hoặc số nguyên.")

    raw_k = data.get("k", 40)
    if type(raw_k) is bool:
        raise ValueError("Số vòng k phải là số nguyên dương.")
    if isinstance(raw_k, str):
        raw_k_clean = raw_k.strip()
        if not raw_k_clean or not raw_k_clean.isascii() or not raw_k_clean.isdecimal():
            raise ValueError("Số vòng k phải là số nguyên dương.")
        k = int(raw_k_clean)
    elif type(raw_k) is int:
        k = raw_k
    else:
        raise ValueError("Số vòng k phải là số nguyên dương.")

    if k <= 0 or k > MAX_PRIMALITY_ROUNDS:
        raise ValueError(f"Số vòng k phải nằm trong khoảng từ 1 đến {MAX_PRIMALITY_ROUNDS}.")

    use_small_primes = data.get("use_small_primes", True)
    if type(use_small_primes) is not bool:
        raise ValueError("Tham số 'use_small_primes' phải là giá trị boolean.")

    return n, k, use_small_primes


def _serialize_primality_result(detail):
    """Chuyển các số nguyên lớn sang chuỗi thập phân để trình duyệt không mất độ chính xác."""
    return {
        "n": str(detail["n"]),
        "bit_length": detail["bit_length"],
        "k_requested": detail["k_requested"],
        "is_probable_prime": detail["is_probable_prime"],
        "result": detail["result"],
        "reason": detail["reason"],
        "s": detail["s"],
        "d": str(detail["d"]) if detail["d"] is not None else None,
        "rounds": [
            {
                "round": item["round"],
                "base": str(item["base"]),
                "initial_mod": str(item["initial_mod"]),
                "passed": item["passed"],
                "status": item["status"],
            }
            for item in detail["rounds"]
        ],
        "rounds_run": detail["rounds_run"],
        "witness": str(detail["witness"]) if detail["witness"] is not None else None,
        "small_divisor": detail["small_divisor"],
        "elapsed_ms": round(detail["elapsed_ms"], 4),
    }


class RsaDemoHandler(SimpleHTTPRequestHandler):
    """Phục vụ tệp giao diện và các API JSON cho thao tác RSA."""

    def __init__(self, *args, **kwargs):
        """Nhiệm vụ: khởi tạo handler và chọn thư mục dự án làm nơi phục vụ giao diện web."""
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def _send_json(self, status, payload):
        """Nhiệm vụ: đóng gói dữ liệu thành JSON và gửi về trình duyệt cùng HTTP status."""
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        """Nhiệm vụ: định tuyến API POST đến chức năng tạo khóa, mã hóa hoặc giải mã."""
        route = urlparse(self.path).path
        if route not in ("/api/keygen", "/api/encrypt", "/api/decrypt", "/api/primality"):
            self._send_json(404, {"error": "Không tìm thấy API."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 0:
                raise ValueError("Content-Length phải không âm.")
            data = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(data, dict):
                raise ValueError("Dữ liệu yêu cầu phải là một đối tượng JSON.")
            if route == "/api/keygen":
                result = generate_rsa_keypair(_parse_key_bits(data.get("bits", 512)))
            elif route == "/api/encrypt":
                _require_fields(data, "message", "public_key")
                # Chỉ đo lời gọi module, không gồm HTTP, JSON hay cập nhật giao diện.
                start = time.perf_counter()
                ciphertext = encrypt_text(data["message"], data["public_key"])
                elapsed_ms = (time.perf_counter() - start) * 1000
                result = {"ciphertext": ciphertext, "metrics": {
                    "encryption_time_ms": elapsed_ms,
                    "character_count": len(data["message"]),
                    "utf8_byte_count": len(data["message"].encode("utf-8")),
                    "ciphertext_count": len(ciphertext),
                    "key_bits": int(data["public_key"]["n"]).bit_length(),
                }}
            elif route == "/api/decrypt":
                _require_fields(data, "ciphertext", "private_key")
                start = time.perf_counter()
                message = decrypt_text(data["ciphertext"], data["private_key"])
                elapsed_ms = (time.perf_counter() - start) * 1000
                result = {"message": message, "metrics": {
                    "decryption_time_ms": elapsed_ms,
                    "character_count": len(message),
                    "utf8_byte_count": len(message.encode("utf-8")),
                    "ciphertext_count": len(data["ciphertext"]),
                    "key_bits": int(data["private_key"]["n"]).bit_length(),
                }}
            elif route == "/api/primality":
                n, k, use_small_primes = _parse_primality_request(data)
                result = _serialize_primality_result(
                    miller_rabin_detailed(n, k=k, use_small_primes=use_small_primes)
                )
            self._send_json(200, result)
        except (ValueError, KeyError, TypeError) as error:
            self._send_json(400, {"error": str(error)})
        except Exception:
            # Ghi traceback ở terminal; trình duyệt chỉ nhận thông báo chung.
            logging.exception("Lỗi nội bộ khi xử lý API %s", route)
            self._send_json(500, {"error": "Lỗi nội bộ máy chủ. Vui lòng thử lại."})


def run_server():
    """Nhiệm vụ: mở máy chủ HTTP cục bộ để trình duyệt dùng được giao diện và API RSA."""
    server = ThreadingHTTPServer((HOST, PORT), RsaDemoHandler)
    print(f"RSA demo đang chạy tại http://{HOST}:{PORT}")
    print("Dừng máy chủ bằng Ctrl+C.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nĐang dừng máy chủ...")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
