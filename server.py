"""Máy chủ HTTP cục bộ cho giao diện trình diễn sinh khóa RSA."""

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from rsa_core import decrypt_text, encrypt_text, generate_rsa_keypair

HOST = "127.0.0.1"
PORT = 8000
ROOT = Path(__file__).resolve().parent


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
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) or b"{}")
            if route == "/api/keygen":
                result = generate_rsa_keypair(int(data.get("bits", 512)))
            elif route == "/api/encrypt":
                result = {"ciphertext": encrypt_text(data.get("message", ""), data["public_key"])}
            elif route == "/api/decrypt":
                result = {"message": decrypt_text(data.get("ciphertext", []), data["private_key"])}
            else:
                self._send_json(404, {"error": "Không tìm thấy API."})
                return
            self._send_json(200, result)
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
            self._send_json(400, {"error": str(error)})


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
