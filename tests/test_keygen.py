import unittest
from modules.rsa_keygen import benchmark_keygen, generate_rsa_keypair, validate_rsa_keypair


class TestRsaKeygen(unittest.TestCase):
    def test_validate_small_example(self):
        # Ví dụ chuẩn p=61, q=53, n=3233, phi=3120, e=17, d=2753
        self.assertTrue(validate_rsa_keypair(61, 53, 3233, 3120, 17, 2753))
        self.assertFalse(validate_rsa_keypair(61, 61, 3721, 3600, 17, 2753))

    def test_generate_keypair_512_and_1024(self):
        for bits in (512, 1024):
            res = generate_rsa_keypair(bits)
            e = int(res["public_key"]["e"])
            d = int(res["private_key"]["d"])
            n = int(res["public_key"]["n"])
            p = int(res["details"]["p"])
            q = int(res["details"]["q"])
            phi = int(res["details"]["phi"])

            self.assertEqual(n.bit_length(), bits)
            self.assertTrue(validate_rsa_keypair(p, q, n, phi, e, d))
            self.assertGreater(res["details"]["generation_time_ms"], 0)

    def test_invalid_key_bits(self):
        with self.assertRaises(ValueError):
            generate_rsa_keypair(256)

    def test_benchmark_output(self):
        data = benchmark_keygen(bit_sizes=(512,), trials=2)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["key_bits"], 512)


if __name__ == "__main__":
    unittest.main()