import json
import shutil
import subprocess
import unittest

from password_hash_generator import generate_hash, verify_hash


class PasswordHashTests(unittest.TestCase):
    def test_format_and_verification(self):
        password = "Example-password-123!"
        password_hash = generate_hash(password)
        self.assertRegex(password_hash, r"^\$wp\$2y\$10\$[./A-Za-z0-9]{53}$")
        self.assertEqual(len(password_hash), 63)
        self.assertTrue(verify_hash(password, password_hash))
        self.assertFalse(verify_hash("incorrect", password_hash))

    def test_random_salt(self):
        self.assertNotEqual(generate_hash("example"), generate_hash("example"))

    def test_unicode_and_long_passwords(self):
        for password in ("Contraseña-安全-🔑", "x" * 72 + "A", "é" * 2048):
            with self.subTest(length=len(password)):
                password_hash = generate_hash(password)
                self.assertTrue(verify_hash(password, password_hash))
                self.assertFalse(verify_hash(password + "B", password_hash))

    def test_invalid_passwords(self):
        for password in ("", " ", " leading", "trailing\t", "\x00secret", "é" * 2049):
            with self.subTest(length=len(password)):
                with self.assertRaises(ValueError):
                    generate_hash(password)

    def test_malformed_hashes(self):
        for password_hash in ("", "$P$legacy", "$wp$2y$10$short", "$wp$2y$99$" + "A" * 53):
            with self.subTest(password_hash=password_hash):
                self.assertFalse(verify_hash("example", password_hash))

    @unittest.skipUnless(shutil.which("php"), "PHP CLI is not installed")
    def test_php_interoperability(self):
        password = "Example-安全-" + "x" * 80
        password_hash = generate_hash(password)
        php_code = (
            '$data = json_decode(stream_get_contents(STDIN), true);'
            '$prehash = base64_encode(hash_hmac("sha384", $data["password"], "wp-sha384", true));'
            'if (!password_verify($prehash, substr($data["hash"], 3))) { exit(1); }'
            'echo "$" . "wp" . password_hash($prehash, PASSWORD_BCRYPT, ["cost" => 10]);'
        )
        result = subprocess.run(
            ["php", "-r", php_code],
            input=json.dumps({"password": password, "hash": password_hash}),
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertTrue(verify_hash(password, result.stdout))


if __name__ == "__main__":
    unittest.main()
