"""Kiểm thử HTTP thật trên cổng động để không chiếm cổng demo 8000."""
import json
import math
import threading
import unittest
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from server import RsaDemoHandler


class QuietHandler(RsaDemoHandler):
    def log_message(self, *args):
        pass


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.addClassCleanup(cls.stop_server)
        with urlopen(cls.base_url, timeout=5) as response:
            cls.html = response.read().decode("utf-8")

    @classmethod
    def stop_server(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def post(self, route, payload):
        request = Request(self.base_url + "/api/" + route,
                          data=json.dumps(payload).encode("utf-8"),
                          headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=30) as response:
            return json.load(response)

    def test_entrypoint_and_roundtrip(self):
        self.assertIn('id="match-result"', self.html)
        keys = self.post("keygen", {"bits": 512})
        message = "Xin chào Hưng!"
        cipher = self.post("encrypt", {"message": message, "public_key": keys["public_key"]})
        result = self.post("decrypt", {**cipher, "private_key": keys["private_key"]})
        self.assertEqual(result["message"], message)

    def test_invalid_cipher_returns_400(self):
        for cipher in ("2790", ["abc"], [-1], [3233], []):
            with self.subTest(cipher=cipher):
                with self.assertRaises(HTTPError) as raised:
                    self.post("decrypt", {"ciphertext": cipher,
                                          "private_key": {"n": "3233", "d": "2753"}})
                self.assertEqual(raised.exception.code, 400)
                with raised.exception as response:
                    self.assertIn("error", json.load(response))

    def assert_error(self, route, payload, status=400):
        with self.assertRaises(HTTPError) as raised:
            self.post(route, payload)
        self.assertEqual(raised.exception.code, status)
        with raised.exception as response:
            self.assertIn("application/json", response.headers["Content-Type"])
            result = json.load(response)
        self.assertIsInstance(result["error"], str)
        self.assertNotIn("Traceback", result["error"])
        return result

    def test_json_must_be_object(self):
        for route in ("keygen", "encrypt", "decrypt", "primality"):
            for value in (None, [], 123, "abc", True):
                with self.subTest(route=route, value=value):
                    result = self.assert_error(route, value)
                    self.assertIn("đối tượng JSON", result["error"])

    def test_malformed_json_and_invalid_utf8(self):
        for body in (b'{"message":', b'\xff'):
            request = Request(self.base_url + "/api/encrypt", data=body)
            with self.subTest(body=body), self.assertRaises(HTTPError) as raised:
                urlopen(request, timeout=5)
            self.assertEqual(raised.exception.code, 400)
            with raised.exception as response:
                self.assertIn("error", json.load(response))

    def test_strict_key_bits(self):
        for bits in (True, False, 512.5, 512.0, -512, 0, 256, 4096, None, [], "512.5", "-512"):
            with self.subTest(bits=bits):
                self.assert_error("keygen", {"bits": bits})
        # Giữ mặc định 512 và chuỗi số thập phân; chỉ mock bước sinh khóa ở test hợp đồng này.
        for payload in ({}, {"bits": "512"}, {"bits": 768}, {"bits": 1024}, {"bits": 2048}):
            with self.subTest(payload=payload), patch("server.generate_rsa_keypair", return_value={}) as generate:
                self.post("keygen", payload)
                generate.assert_called_once_with(int(payload.get("bits", 512)))

    def test_required_fields_and_invalid_keys(self):
        public = {"n": "3233", "e": "17"}
        private = {"n": "3233", "d": "2753"}
        for payload in ({}, {"message": "A"}, {"public_key": public},
                        {"message": "", "public_key": public},
                        {"message": 1, "public_key": public},
                        {"message": "A", "public_key": None},
                        {"message": "A", "public_key": {"n": "3233"}},
                        {"message": "A", "public_key": {"n": "255", "e": "17"}}):
            with self.subTest(payload=payload):
                self.assert_error("encrypt", payload)
        for payload in ({}, {"ciphertext": ["2790"]}, {"private_key": private},
                        {"ciphertext": ["2790"], "private_key": {}},
                        {"ciphertext": ["2790"], "private_key": {"n": "3233", "d": False}}):
            with self.subTest(payload=payload):
                self.assert_error("decrypt", payload)

    def test_metrics_and_unicode_counts(self):
        message = "A Việt 😀\n"
        public = {"n": "3233", "e": "17"}
        private = {"n": "3233", "d": "2753"}
        encrypted = self.post("encrypt", {"message": message, "public_key": public})
        decrypted = self.post("decrypt", {"ciphertext": encrypted["ciphertext"], "private_key": private})
        self.assertEqual(decrypted["message"], message)
        for result, time_field in ((encrypted, "encryption_time_ms"), (decrypted, "decryption_time_ms")):
            metrics = result["metrics"]
            self.assertEqual(metrics["character_count"], len(message))
            self.assertEqual(metrics["utf8_byte_count"], len(message.encode("utf-8")))
            self.assertEqual(metrics["ciphertext_count"], len(message.encode("utf-8")))
            self.assertEqual(metrics["key_bits"], 12)
            self.assertTrue(math.isfinite(metrics[time_field]))
            self.assertGreaterEqual(metrics[time_field], 0)

    def test_unknown_api(self):
        self.assert_error("does-not-exist", {}, 404)

    def test_unexpected_error_is_generic_json_500(self):
        with patch("server.generate_rsa_keypair", side_effect=RuntimeError("private details")):
            with self.assertLogs(level="ERROR"):
                result = self.assert_error("keygen", {"bits": 512}, 500)
        self.assertNotIn("private details", result["error"])
        self.assertEqual(self.post("encrypt", {"message": "A", "public_key": {"n": 3233, "e": 17}})["ciphertext"], ["2790"])
