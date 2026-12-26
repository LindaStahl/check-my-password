#!/usr/bin/env python3
# -*- -*- -*-

"""
Password Leak & Strength Checker
Checks whether a password appears in a known leaked password list
(e.g. Crackstation) and verifies that it meets basic password strength
requirements (length, letters, digits, special characters).

The password is NEVER saved to disk or logged anywhere - it only
exists in memory while the script runs.

Flags:
    --version       Show the script's version number and exit.
    --wordlist PATH Path to the leaked-password wordlist file to use.
    -h, --help      Show usage information (built in automatically).

Author:        Linda Stahl
Last Update:   2026-12-26
"""

import argparse  # Reads command-line options like --version and --wordlist
import getpass  # Reads the password without showing it on screen
import os  # Checks file paths, permissions, and environment variables
import platform  # Detects the operating system and Python version
import string  # Provides string.punctuation for the special-character check
import sys  # Gives access to the Python version and sys.exit()
import textwrap  # Wraps long output lines so they fit in 80 columns
from typing import NoReturn, Optional, TextIO

VERSION = "1.0.0"  # Version number printed by --version
MIN_PYTHON_VERSION = (3, 8)  # Oldest Python version the script supports

SEPARATOR_WIDTH = 60  # Width of section divider lines
SEPARATOR = "-" * SEPARATOR_WIDTH  # Single divider line reused everywhere
OUTPUT_WIDTH = 80  # Maximum output width for a standard terminal
RESULT_TEXT_WIDTH = 72  # Keeps the result box within OUTPUT_WIDTH
STATUS_PREFIXES = {
    "info": "[*]",
    "ok": "[OK]",
    "warn": "[!]",
    "error": "[ERROR]",
}
EXIT_SUCCESS = 0
EXIT_ERROR = 1
BANNER_PURPOSE = (
    "Checks passwords against a local leaked-password list and strength rules."
)

PROGRESS_INTERVAL = 100000  # How many wordlist lines to check between progress updates


def print_banner() -> None:
    """Print the tool name, version, and one-line purpose."""
    print(SEPARATOR)
    print(f"check-password.py {VERSION}")
    print(BANNER_PURPOSE)
    print(SEPARATOR)


def print_header(title: str) -> None:
    """Print a section heading followed by a divider."""
    print(title)
    print(SEPARATOR)


def print_footer() -> None:
    """Print the closing divider line."""
    print(SEPARATOR)


def print_status(prefix: str, message: str) -> None:
    """Print one prefixed status message, wrapped to the output width."""
    lines = textwrap.wrap(
        message,
        width=OUTPUT_WIDTH,
        initial_indent=f"{prefix} ",
        subsequent_indent=" " * (len(prefix) + 1),
    )
    if not lines:
        lines = [f"{prefix} "]
    for line in lines:
        print(line)


def fail(message: str, exit_code: int = EXIT_ERROR) -> NoReturn:
    """Print an error message and footer, then exit with the given code."""
    print_status(STATUS_PREFIXES["error"], message)
    print_footer()
    sys.exit(exit_code)


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line flags.

    Returns:
        argparse.Namespace: the parsed arguments.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Checks whether a password has been leaked and whether it meets "
            "strength requirements."
        )
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"check-password.py {VERSION}",
        help="Show the script's version number and exit.",
    )
    parser.add_argument(
        "--wordlist",
        type=str,
        default=None,
        help="Path to the leaked-password wordlist file to check against.",
    )
    return parser.parse_args()


def check_environment(override_path: Optional[str] = None) -> str:
    """
    Verify the OS, Python version, wordlist path, and read permission.

    Args:
        override_path: wordlist path from --wordlist, if provided.

    Returns:
        str: the resolved path to the wordlist file to use.
    """
    print_header("Environment Check")

    system = platform.system()
    if system in ("Windows", "Linux", "Darwin"):
        print_status(STATUS_PREFIXES["info"], f"OS detected: {system}")
    else:
        print_status(
            STATUS_PREFIXES["warn"], f"Unknown operating system: {system}"
        )
        fail("This script has not been tested on this system. Aborting.")

    current_version = sys.version_info[:2]
    if current_version < MIN_PYTHON_VERSION:
        print_status(
            STATUS_PREFIXES["warn"],
            f"Python {MIN_PYTHON_VERSION[0]}.{MIN_PYTHON_VERSION[1]}+ is required.",
        )
        print_status(
            STATUS_PREFIXES["warn"],
            f"You are running Python {platform.python_version()}.",
        )
        print_footer()
        sys.exit(EXIT_ERROR)
    print_status(
        STATUS_PREFIXES["info"], f"Python version: {platform.python_version()}"
    )

    wordlist_path = override_path or os.environ.get(
        "WORDLIST_PATH", DEFAULT_WORDLIST_PATH
    )
    print_status(STATUS_PREFIXES["info"], f"Wordlist path: {wordlist_path}")

    if not os.path.exists(wordlist_path):
        fail(f"Wordlist file not found: {wordlist_path}")

    if not os.access(wordlist_path, os.R_OK):
        fail(f"No read permission for: {wordlist_path}")

    print_status(STATUS_PREFIXES["ok"], "Environment is correctly configured.")
    print_footer()
    return wordlist_path


def get_password() -> str:
    """
    Ask the user to type a password without echoing it.

    Returns:
        str: the password the user typed.
    """
    return getpass.getpass("Write your password: ")


def show_progress(lines_checked: int, stream: Optional[TextIO] = None) -> None:
    """Show how many wordlist lines have been checked in interactive terminals."""
    stream = sys.stdout if stream is None else stream
    if hasattr(stream, "isatty") and stream.isatty():
        progress_line = (
            f"\r{STATUS_PREFIXES['info']} Searching wordlist... "
            f"{lines_checked} lines checked"
        )
        stream.write(progress_line)
        stream.flush()


def clear_progress(stream: Optional[TextIO] = None) -> None:
    """Clear the progress line in interactive terminals."""
    stream = sys.stdout if stream is None else stream
    if hasattr(stream, "isatty") and stream.isatty():
        stream.write("\r" + " " * OUTPUT_WIDTH + "\r")
        stream.flush()


def is_password_leaked(password: str, wordlist_path: str) -> bool:
    """
    Check whether the password appears in the leaked-password wordlist.

    Args:
        password: the password to check.
        wordlist_path: path to the wordlist file.

    Returns:
        bool: True if the password is found in the wordlist.
    """
    try:
        with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
            lines_checked = 0
            for line in f:
                lines_checked += 1
                if lines_checked % PROGRESS_INTERVAL == 0:
                    show_progress(lines_checked)
                if line.strip() == password:
                    clear_progress()
                    return True
        clear_progress()
        return False
    except OSError as e:
        clear_progress()
        fail(f"Could not read wordlist file: {e}")


def is_password_strong(password: str) -> bool:
    """
    Check whether the password meets the minimum strength policy.

    Args:
        password: the password to check.

    Returns:
        bool: True if the password meets all requirements.
    """
    long_enough = len(password) >= MIN_LENGTH
    has_letter = any(c.isalpha() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in string.punctuation for c in password)
    return long_enough and has_letter and has_digit and has_special


RESULT_COLORS = {
    "SAFE": "\033[32m",
    "WEAK": "\033[33m",
    "LEAKED": "\033[31m",
}
RESET_COLOR = "\033[0m"


def supports_color(stream: Optional[TextIO] = None) -> bool:
    """Return True when ANSI colors should be used on the given stream."""
    stream = sys.stdout if stream is None else stream
    if os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    return hasattr(stream, "isatty") and stream.isatty()


def print_result_summary(
    status: str, message: str, use_color: Optional[bool] = None
) -> None:
    """
    Print the final result in a simple box, colored by status when supported.

    Args:
        status: result label such as "SAFE", "WEAK", or "LEAKED".
        message: explanation for the user, wrapped to fit the box.
        use_color: force color on or off; auto-detect if None.
    """
    message_lines = textwrap.wrap(message, width=RESULT_TEXT_WIDTH) or [""]
    lines = [f"Result: {status}"] + message_lines
    width = max(len(line) for line in lines) + 2
    border = "+" + "-" * (width + 2) + "+"

    if use_color is None:
        use_color = supports_color()
    color = RESULT_COLORS.get(status) if use_color else None

    print(border)
    for line in lines:
        padded = line.ljust(width)
        if color:
            padded = f"{color}{padded}{RESET_COLOR}"
        print("| " + padded + " |")
    print(border)


def main() -> None:
    """Run the interactive password leak and strength check."""
    args = parse_arguments()
    print_banner()

    wordlist_path = check_environment(override_path=args.wordlist)
    password = get_password()

    if password == "":
        fail("No password was entered.")

    print_status(STATUS_PREFIXES["info"], "Checking if the password is leaked...")
    if is_password_leaked(password, wordlist_path):
        print_result_summary(
            "LEAKED",
            "Your password is leaked. Please change it!",
        )
        print_footer()
        return

    print_status(
        STATUS_PREFIXES["info"],
        "No leaks found. Checking password strength...",
    )
    if not is_password_strong(password):
        print_result_summary(
            "WEAK",
            (
                "Not strong enough: use 12+ characters, letters, digits, "
                "and special characters."
            ),
        )
        print_footer()
        return

    print_result_summary(
        "SAFE",
        "No leaks found and password requirements are met.",
    )
    print_footer()


# Default path to Crackstation's list of leaked passwords.
# Can be overridden with --wordlist or the WORDLIST_PATH environment variable.
DEFAULT_WORDLIST_PATH = os.path.join(
    os.path.expanduser("~"), "Desktop", "realhuman_phill.txt"
)
# Minimum allowed length according to the password policy
MIN_LENGTH = 12


if __name__ == "__main__":
    main()
