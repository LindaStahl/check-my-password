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
Last Update:   2026-12-20
"""

import argparse
import getpass
import string
import os
import sys
import platform

VERSION = "1.0.0"
MIN_PYTHON_VERSION = (3, 8)


def parse_arguments():
    """
    Parses command-line flags. Supports --version to show the script's
    version, --wordlist to override the wordlist path, and --help
    (built in automatically by argparse) to show usage information.

    Returns:
        argparse.Namespace: the parsed arguments.
    """
    parser = argparse.ArgumentParser(
        description="Checks whether a password has been leaked and whether it meets strength requirements."
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"check-password.py {VERSION}",
        help="Show the script's version number and exit."
    )
    parser.add_argument(
        "--wordlist",
        type=str,
        default=None,
        help="Path to the leaked-password wordlist file to check against."
    )

    return parser.parse_args()


def check_environment(override_path=None):
    """
    Verifies that the script is running in a usable environment:
    OS, Python version (dependency), required permissions, and the
    wordlist path (resolved from --wordlist, then the WORDLIST_PATH
    environment variable, then a default path).
    Exits with a clear message and a non-zero exit code if something
    is wrong, instead of letting the script crash uncontrolled later.

    Args:
        override_path (str or None): a wordlist path passed via the
            --wordlist flag, taking priority over the environment
            variable and default path if provided.

    Returns:
        str: the resolved path to the wordlist file to use.
    """
    print("-" * 60)
    print("Environment Check")
    print("-" * 60)

    # --- OS ---
    system = platform.system()
    if system in ("Windows", "Linux", "Darwin"):
        print(f"[*] OS detected: {system}")
    else:
        print(f"[!] Unknown operating system: {system}")
        print("[!] This script has not been tested on this system. Aborting.")
        sys.exit(1)

    # --- Dependencies (Python version) ---
    current_version = sys.version_info[:2]
    if current_version < MIN_PYTHON_VERSION:
        print(f"[!] Python {MIN_PYTHON_VERSION[0]}.{MIN_PYTHON_VERSION[1]}+ is required.")
        print(f"[!] You are running Python {platform.python_version()}.")
        sys.exit(1)
    print(f"[*] Python version: {platform.python_version()}")

    # --- Path resolution: --wordlist flag > WORDLIST_PATH env var > default ---
    wordlist_path = override_path or os.environ.get("WORDLIST_PATH", DEFAULT_WORDLIST_PATH)
    print(f"[*] Wordlist path: {wordlist_path}")

    if not os.path.exists(wordlist_path):
        print(f"[!] ERROR: Wordlist file not found: {wordlist_path}")
        sys.exit(1)

    # --- Permissions ---
    if not os.access(wordlist_path, os.R_OK):
        print(f"[!] ERROR: No read permission for: {wordlist_path}")
        sys.exit(1)

    print("[OK] Environment is correctly configured.")
    print("-" * 60)

    return wordlist_path


def get_password():
    """
    Asks the user to type their password without showing it on screen.

    Returns:
        str: the password the user typed.
    """
    return getpass.getpass("Write your password: ")


def is_password_leaked(password, wordlist_path):
    """
    Checks whether the password appears in a known leaked password
    wordlist, by comparing it line by line.

    Args:
        password (str): the password to check.
        wordlist_path (str): path to the wordlist file.

    Returns:
        bool: True if the password is found in the wordlist.
    """
    try:
        with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if line.strip() == password:
                    return True
        return False
    except OSError as e:
        print(f"[!] ERROR: Could not read wordlist file: {e}")
        sys.exit(1)


def is_password_strong(password):
    """
    Checks whether the password meets the minimum strength policy:
    at least MIN_LENGTH characters, and contains letters, digits,
    and at least one special character.

    Args:
        password (str): the password to check.

    Returns:
        bool: True if the password meets all requirements.
    """
    long_enough = len(password) >= MIN_LENGTH
    has_letter = any(c.isalpha() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in string.punctuation for c in password)

    return long_enough and has_letter and has_digit and has_special


def main():
    """
    Main function: parses CLI flags, verifies the environment, asks
    for a password, rejects empty input, checks it against the leak
    wordlist, then checks strength if no leak was found, and prints
    the appropriate result message.
    """
    args = parse_arguments()

    print("-" * 60)
    print("Password Check")
    print("-" * 60)

    wordlist_path = check_environment(override_path=args.wordlist)

    password = get_password()

    if password == "":
        print("-" * 60)
        print("[ERROR] No password was entered.")
        print("-" * 60)
        sys.exit(1)

    print("[*] Checking if the password is leaked...")
    if is_password_leaked(password, wordlist_path):
        print("-" * 60)
        print("[!] Your password is leaked. Please change it!")
        print("-" * 60)
        return

    print("[*] No leaks found. Checking password strength...")
    if not is_password_strong(password):
        print("-" * 60)
        print(f"[!] Your password is not strong enough.")
        print(f"[!] Requirements: at least {MIN_LENGTH} characters, letters, digits, and special characters.")
        print("[!] Please choose a stronger password!")
        print("-" * 60)
        return

    print("-" * 60)
    print("[OK] Your password is secure.")
    print("[OK] No leaks found and password requirements are met.")
    print("-" * 60)


# Default path to Crackstation's list of leaked passwords.
# Can be overridden with --wordlist or the WORDLIST_PATH environment variable.
DEFAULT_WORDLIST_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "realhuman_phill.txt")
# Minimum allowed length according to the password policy
MIN_LENGTH = 12


if __name__ == "__main__":
    main()