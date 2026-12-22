"""Simple tests for check-password.py."""

import contextlib
import importlib.util
import io
import os
import tempfile
import unittest

PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "check-password.py",
)
spec = importlib.util.spec_from_file_location("check_password", PATH)
check_password = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_password)


class PasswordTests(unittest.TestCase):
    def test_strong_password(self):
        self.assertTrue(check_password.is_password_strong("Example!Passphrase123"))

    def test_weak_passwords(self):
        self.assertFalse(check_password.is_password_strong(""))
        self.assertFalse(check_password.is_password_strong("Ab1!short"))
        self.assertFalse(check_password.is_password_strong("abcdefghijklmnop"))

    def test_leaked_password(self):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as f:
            f.write("password123\nhunter2\n")
            path = f.name
        try:
            self.assertTrue(check_password.is_password_leaked("hunter2", path))
            self.assertFalse(check_password.is_password_leaked("notlisted", path))
        finally:
            os.remove(path)

    def test_result_box(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            check_password.print_result_summary("SAFE", "No leaks found.")
        lines = out.getvalue().splitlines()

        self.assertEqual(len(lines), 4)
        self.assertEqual(lines[0], lines[3])
        self.assertEqual(len(lines[1]), len(lines[2]))
        self.assertTrue(lines[0].startswith("+"))
        self.assertIn("Result: SAFE", lines[1])
        self.assertIn("No leaks found.", lines[2])


if __name__ == "__main__":
    unittest.main()
