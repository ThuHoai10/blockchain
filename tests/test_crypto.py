import unittest
from unittest.mock import patch

import rsa_core
from modules.modular_arithmetic import mod_pow
from modules.rsa_crypto import decrypt_text, encrypt_text


PUBLIC = {"n": "3233", "e": "17"}
PRIVATE = {"n": "3233", "d": "2753"}


class ModularArithmeticTests(unittest.TestCase):
    def test_known_example(self):
        self.assertEqual(mod_pow(4, 13, 497), 445)

    def test_edges(self):
        for args in ((5, 0, 7), (0, 5, 7), (0, 0, 7), (-4, 13, 497),
                     (4, 0, 1), (0, 0, 1), (4, 13, 1)):
            with self.subTest(args=args):
                self.assertEqual(mod_pow(*args), pow(*args))

    def test_large_integers(self):
        args = (-(2**2048 + 123), 2**512 + 17, 2**1024 - 109)
        self.assertEqual(mod_pow(*args), pow(*args))

    def test_invalid_inputs(self):
        for args in ((2, -1, 7), (2, 3, 0), (2, 3, -7), (2.5, 3, 7), (2, True, 7)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                mod_pow(*args)

    def test_shared_implementation(self):
        self.assertIs(rsa_core.mod_pow, mod_pow)
        self.assertIs(rsa_core.encrypt_text, encrypt_text)
        self.assertIs(rsa_core.decrypt_text, decrypt_text)
        with patch("rsa_core.mod_pow", wraps=mod_pow) as shared:
            self.assertTrue(rsa_core.is_probable_prime(101))
            self.assertTrue(shared.called)


class CryptoTests(unittest.TestCase):
    def test_sample_key(self):
        self.assertEqual(mod_pow(65, 17, 3233), 2790)
        self.assertEqual(mod_pow(2790, 2753, 3233), 65)
        self.assertEqual(encrypt_text("A", PUBLIC), ["2790"])
        self.assertEqual(decrypt_text(["2790"], PRIVATE), "A")

    def test_vietnamese(self):
        message = "Xin chào Hưng!"
        self.assertEqual(decrypt_text(encrypt_text(message, PUBLIC), PRIVATE), message)

    def test_empty_rejected(self):
        with self.assertRaisesRegex(ValueError, "để trống"):
            encrypt_text("", PUBLIC)
        with self.assertRaisesRegex(ValueError, "để trống"):
            decrypt_text([], PRIVATE)

    def test_invalid_ciphertext(self):
        for cipher in ("2790", {}, None, ["abc"], [1.5], [True], [None],
                       [-1], [3233], ["3234"], ["1.0"], [[1]]):
            with self.subTest(cipher=cipher), self.assertRaises(ValueError):
                decrypt_text(cipher, PRIVATE)

    def test_invalid_decoded_byte(self):
        with self.assertRaisesRegex(ValueError, "định dạng byte"):
            decrypt_text([str(pow(256, 17, 3233))], PRIVATE)

    def test_invalid_utf8(self):
        with self.assertRaisesRegex(ValueError, "UTF-8"):
            decrypt_text([str(pow(255, 17, 3233))], PRIVATE)

    def test_invalid_keys_and_message(self):
        for key in ({}, None, {"n": "255", "e": "17"},
                    {"n": "3233", "e": 0}, {"n": 3233.5, "e": 17}):
            with self.subTest(key=key), self.assertRaises(ValueError):
                encrypt_text("A", key)
        with self.assertRaises(ValueError):
            encrypt_text(123, PUBLIC)

    def test_generated_key_roundtrip(self):
        keys = rsa_core.generate_rsa_keypair(512)
        message = "Xin chào Hưng!"
        self.assertEqual(int(keys["public_key"]["n"]).bit_length(), 512)
        cipher = encrypt_text(message, keys["public_key"])
        self.assertEqual(decrypt_text(cipher, keys["private_key"]), message)


if __name__ == "__main__":
    unittest.main()
