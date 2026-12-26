"""Simple tests for check-password.py."""

import contextlib
import hashlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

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

    def test_progress_indicator(self):
        class FakeTTY(io.StringIO):
            def isatty(self):
                return True

        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as f:
            f.write("one\ntwo\nthree\n")
            path = f.name
        out = FakeTTY()
        original_interval = check_password.PROGRESS_INTERVAL
        check_password.PROGRESS_INTERVAL = 2
        try:
            with contextlib.redirect_stdout(out):
                found = check_password.is_password_leaked("missing", path)
        finally:
            check_password.PROGRESS_INTERVAL = original_interval
            os.remove(path)

        self.assertFalse(found)
        self.assertIn("2 lines checked", out.getvalue())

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
        self.assertNotIn("\033[", out.getvalue())

    def test_result_box_colors(self):
        expected = {
            "SAFE": "\033[32m",
            "WEAK": "\033[33m",
            "LEAKED": "\033[31m",
        }
        for status, code in expected.items():
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                check_password.print_result_summary(status, "Message.", use_color=True)
            value = out.getvalue()
            self.assertIn(code, value)
            self.assertNotIn(code, value.splitlines()[0])
            self.assertNotIn(code, value.splitlines()[3])
            for line in value.splitlines()[1:3]:
                self.assertIn(code, line)
                plain = line.replace(code, "").replace("\033[0m", "")
                self.assertTrue(plain.startswith("| ") and plain.endswith(" |"))
            border_plain = value.splitlines()[0]
            inner_plain = value.splitlines()[1].replace(code, "").replace("\033[0m", "")
            self.assertEqual(len(border_plain), len(inner_plain))

    def test_banner(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            check_password.print_banner()
        lines = out.getvalue().splitlines()

        self.assertEqual(len(lines), 4)
        self.assertEqual(lines[0], check_password.SEPARATOR)
        self.assertEqual(lines[3], check_password.SEPARATOR)
        self.assertIn(check_password.VERSION, lines[1])
        self.assertIn("check-password.py", lines[1])
        self.assertTrue(lines[2])

    def test_version_flag_prints_single_line(self):
        result = subprocess.run(
            [sys.executable, PATH, "--version"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(
            result.stdout.splitlines(),
            [f"check-password.py {check_password.VERSION}"],
        )
        self.assertEqual(result.stderr, "")

    def test_verdict_output_is_safe_and_within_80_columns(self):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as f:
            f.write("leaked-secret-dummy\n")
            path = f.name
        cases = [
            ("leaked-secret-dummy", "Result: LEAKED"),
            ("Short1!", "Result: WEAK"),
            ("Example!Passphrase123", "Result: SAFE"),
        ]
        try:
            for password, expected_result in cases:
                with self.subTest(expected_result=expected_result):
                    out = io.StringIO()
                    with mock.patch.object(
                        check_password,
                        "parse_arguments",
                        return_value=SimpleNamespace(wordlist=path),
                    ), mock.patch.object(
                        check_password, "get_password", return_value=password
                    ), contextlib.redirect_stdout(out):
                        check_password.main()
                    output = out.getvalue()

                    for line in output.splitlines():
                        self.assertLessEqual(len(line), 80)
                    self.assertIn(expected_result, output)
                    self.assertEqual(output.count("check-password.py 1.0.0"), 1)
                    self.assertNotIn(password, output)
                    encoded = password.encode("utf-8")
                    for algorithm in ("md5", "sha1", "sha256"):
                        digest = hashlib.new(algorithm, encoded).hexdigest()
                        self.assertNotIn(digest, output)
        finally:
            os.remove(path)

    def test_empty_password_error_has_footer_and_exit_code(self):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as f:
            f.write("one\n")
            path = f.name
        out = io.StringIO()
        try:
            with mock.patch.object(
                check_password,
                "parse_arguments",
                return_value=SimpleNamespace(wordlist=path),
            ), mock.patch.object(
                check_password, "get_password", return_value=""
            ), contextlib.redirect_stdout(out):
                with self.assertRaises(SystemExit) as raised:
                    check_password.main()
        finally:
            os.remove(path)

        self.assertEqual(raised.exception.code, 1)
        lines = out.getvalue().splitlines()
        self.assertIn("[ERROR] No password was entered.", lines)
        self.assertEqual(lines[-1], check_password.SEPARATOR)


if __name__ == "__main__":
    unittest.main()
