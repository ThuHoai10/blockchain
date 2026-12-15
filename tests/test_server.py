"""Chạy đúng entry point README trên cổng 8000; cần cổng đang trống."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import unittest
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 8000))
        cls.process = subprocess.Popen(
            [sys.executable, "server.py"], cwd=Path(__file__).resolve().parents[1],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        cls.addClassCleanup(cls.stop_server)
        for _ in range(100):
            if cls.process.poll() is not None:
                raise RuntimeError("server.py không khởi động được.")
            try:
                with urlopen("http://127.0.0.1:8000", timeout=1) as response:
                    cls.html = response.read().decode("utf-8")
                return
            except URLError:
                time.sleep(0.1)
        raise RuntimeError("Hết thời gian chờ server.py.")

    @classmethod
    def stop_server(cls):
        cls.process.terminate()
        cls.process.wait(timeout=5)

    def post(self, route, payload):
        request = Request("http://127.0.0.1:8000/api/" + route,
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
