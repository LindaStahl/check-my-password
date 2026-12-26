"""Simple tests for check-password.py."""

import contextlib
import importlib.util
import io
import os
import tempfile
import unittest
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

    def test_wordlist_directory_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                with self.assertRaises(SystemExit) as raised:
                    check_password.check_environment(override_path=directory)

        self.assertEqual(raised.exception.code, 1)
        self.assertIn("not a file", out.getvalue())

    def test_wordlist_flag_overrides_environment_path(self):
        with tempfile.TemporaryDirectory() as directory:
            flag_path = os.path.join(directory, "flag.txt")
            env_path = os.path.join(directory, "env.txt")
            for path in (flag_path, env_path):
                with open(path, "w", encoding="utf-8") as f:
                    f.write("x\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                with mock.patch.dict(os.environ, {"WORDLIST_PATH": env_path}):
                    resolved = check_password.check_environment(override_path=flag_path)

        self.assertEqual(resolved, flag_path)

    def test_empty_wordlist_override_fails_instead_of_falling_back(self):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as f:
            f.write("x\n")
            env_path = f.name
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                with mock.patch.dict(os.environ, {"WORDLIST_PATH": env_path}):
                    with self.assertRaises(SystemExit) as raised:
                        check_password.check_environment(override_path="")
        finally:
            os.remove(env_path)

        self.assertEqual(raised.exception.code, 1)
        self.assertIn("not found", out.getvalue())

    def test_wordlist_path_expands_user_home(self):
        with tempfile.TemporaryDirectory() as directory:
            with open(os.path.join(directory, "list.txt"), "w", encoding="utf-8") as f:
                f.write("x\n")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                with mock.patch.dict(
                    os.environ, {"HOME": directory, "USERPROFILE": directory}
                ):
                    resolved = check_password.check_environment(
                        override_path=os.path.join("~", "list.txt")
                    )

        self.assertEqual(
            resolved, os.path.join(directory, "list.txt")
        )

    def test_leaked_password_matches_bom_crlf_and_spaces(self):
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8-sig", newline="", delete=False
        ) as f:
            f.write(" first-line \r\nsecond line\n")
            path = f.name
        try:
            self.assertTrue(check_password.is_password_leaked(" first-line ", path))
            self.assertTrue(check_password.is_password_leaked("second line", path))
            self.assertFalse(check_password.is_password_leaked("first-line", path))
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


if __name__ == "__main__":
    unittest.main()
