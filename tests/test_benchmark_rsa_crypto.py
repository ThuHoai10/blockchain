"""Kiểm tra phương pháp đo và xuất kết quả, không kiểm tra tốc độ máy."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from benchmarks.benchmark_rsa_crypto import exact_byte_message, export_results, measure_case, statistics_ms


class CryptoBenchmarkTests(unittest.TestCase):
    def test_exact_utf8_lengths(self):
        for length in (16, 32, 64, 128, 256):
            self.assertEqual(len(exact_byte_message(length).encode("utf-8")), length)

    def test_statistics(self):
        result = statistics_ms([1, 2, 3])
        self.assertEqual(result, {"mean_ms": 2, "min_ms": 1, "max_ms": 3, "median_ms": 2, "stdev_ms": 1})

    def test_measurement_and_exports(self):
        keys = {"public_key": {"n": "3233", "e": "17"}, "private_key": {"n": "3233", "d": "2753"}}
        row = measure_case("Mẫu", "Việt 😀", keys, 2)
        self.assertEqual(len(row["samples"]), 2)
        self.assertTrue(row["matches"])
        self.assertGreaterEqual(row["encryption"]["min_ms"], 0)
        self.assertEqual(row["ciphertext_count"], len("Việt 😀".encode("utf-8")))
        result = {"environment": {}, "created_at": "test", "config": {"runs": 2, "mode": "test"},
                  "key_size": [row], "message_length": [row], "text_type": [row]}
        with tempfile.TemporaryDirectory() as folder:
            export_results(result, Path(folder))
            self.assertEqual(len(list(Path(folder).iterdir())), 5)
            saved = json.loads((Path(folder) / "benchmark_results.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["key_size"][0]["message"], "Việt 😀")
        with patch("benchmarks.benchmark_rsa_crypto.decrypt_text", return_value="Sai"):
            with self.assertRaises(RuntimeError):
                measure_case("Mẫu", "Việt 😀", keys, 2)
