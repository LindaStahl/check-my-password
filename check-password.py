#!/usr/bin/env python3
# -*- -*- -*-

"""
Password Leak & Strength Checker
Checks whether a password appears in a known leaked password list
(e.g. Crackstation) and verifies that it meets basic password strength
requirements (length, letters, digits, special characters).

The password is NEVER saved to disk or logged anywhere - it only
exists in memory while the script runs.

Author:        Linda Stahl
Last Update:   2026-12-20
"""

import getpass
import string
import os
import sys


def check_environment():
    """
    Verifies that the required wordlist file exists before the script
    does anything else. Exits with a clear error message and a
    non-zero exit code if the file is missing, instead of letting the
    script crash later with an unclear error or traceback.
    """
    if not os.path.isfile(WORDLIST_PATH):
        print("-" * 60)
        print(f"[ERROR] Wordlist not found: {WORDLIST_PATH}")
        print("[ERROR] Please check the WORDLIST_PATH variable in the script.")
        print("-" * 60)
        sys.exit(1)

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
        wordlist_path (str): path to the wordlist file (e.g. rockyou.txt).

    Returns:
        bool: True if the password is found in the wordlist.
    """
    with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.strip() == password:
                return True
    return False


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
    Main function: verifies the environment, asks for a password,
    rejects empty input, checks it against the leak wordlist, then
    checks strength if no leak was found, and prints the appropriate
    result message.
    """
    print("-" * 60)
    print("Password Check")
    print("-" * 60)

    check_environment()

    password = get_password()

    if password == "":
        print("-" * 60)
        print("[ERROR] No password was entered.")
        print("-" * 60)
        sys.exit(1)

    print("[*] Checking if the password is leaked...")
    if is_password_leaked(password, WORDLIST_PATH):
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


# Path to Crackstations list of leaked passwords
WORDLIST_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "realhuman_phill.txt")
# Minimum allowed length according to the password policy
MIN_LENGTH = 12


if __name__ == "__main__":
    main()