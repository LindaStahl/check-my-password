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

import argparse  # Reads command-line options like --version and --wordlist
import getpass  # Reads the password without showing it on screen
import string  # Provides string.punctuation for the special-character check
import os  # Checks file paths, permissions, and environment variables
import sys  # Gives access to the Python version and sys.exit()
import platform  # Detects the operating system and Python version

VERSION = "1.0.0"  # Version number printed by --version
MIN_PYTHON_VERSION = (3, 8)  # Oldest Python version the script supports


def parse_arguments():
    """
    Parses command-line flags. Supports --version to show the script's
    version, --wordlist to override the wordlist path, and --help
    (built in automatically by argparse) to show usage information.

    Returns:
        argparse.Namespace: the parsed arguments.
    """
    parser = argparse.ArgumentParser(  # Creates the command-line argument parser
        description="Checks whether a password has been leaked and whether it meets strength requirements."  # Help text shown by --help
    )  # Ends the argparse setup
    parser.add_argument(  # Adds the --version option to the parser
        "--version",  # Option name typed by the user
        action="version",  # Prints the version and exits when used
        version=f"check-password.py {VERSION}",  # Text printed for --version
        help="Show the script's version number and exit."  # Help text for this option
    )  # Ends the --version option definition
    parser.add_argument(  # Adds the --wordlist option to the parser
        "--wordlist",  # Option name typed by the user
        type=str,  # Stores the value as a string
        default=None,  # Uses no override unless the user passes the option
        help="Path to the leaked-password wordlist file to check against."  # Help text for this option
    )  # Ends the --wordlist option definition

    return parser.parse_args()  # Parses the command line and returns the results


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
    print("-" * 60)  # Prints a divider line
    print("Environment Check")  # Prints the section heading
    print("-" * 60)  # Prints a divider line

    # --- OS ---
    system = platform.system()  # Gets the operating system name
    if system in ("Windows", "Linux", "Darwin"):  # Checks if the OS is supported
        print(f"[*] OS detected: {system}")  # Shows the detected OS
    else:  # Runs when the OS is not supported
        print(f"[!] Unknown operating system: {system}")  # Shows the unknown OS
        print("[!] This script has not been tested on this system. Aborting.")  # Explains why it stops
        sys.exit(1)  # Stops the script with an error code

    # --- Dependencies (Python version) ---
    current_version = sys.version_info[:2]  # Gets the current Python major.minor version
    if current_version < MIN_PYTHON_VERSION:  # Checks if Python is too old
        print(f"[!] Python {MIN_PYTHON_VERSION[0]}.{MIN_PYTHON_VERSION[1]}+ is required.")  # Shows the required version
        print(f"[!] You are running Python {platform.python_version()}.")  # Shows the current version
        sys.exit(1)  # Stops the script with an error code
    print(f"[*] Python version: {platform.python_version()}")  # Shows the current Python version

    # --- Path resolution: --wordlist flag > WORDLIST_PATH env var > default ---
    if override_path is not None:  # Distinguishes an explicit flag from no flag
        wordlist_path = override_path  # Even an empty value must fail loudly
    else:  # No flag was passed
        wordlist_path = os.environ.get("WORDLIST_PATH", DEFAULT_WORDLIST_PATH)  # Uses env var or default
    wordlist_path = os.path.expanduser(wordlist_path)  # Expands ~ passed literally by some shells
    print(f"[*] Wordlist path: {wordlist_path}")  # Shows which wordlist will be used

    if not os.path.exists(wordlist_path):  # Checks if the wordlist file exists
        print(f"[!] ERROR: Wordlist file not found: {wordlist_path}")  # Shows the missing-file error
        sys.exit(1)  # Stops the script with an error code

    if not os.path.isfile(wordlist_path):  # Rejects directories and other non-file paths
        print(f"[!] ERROR: Wordlist path is not a file: {wordlist_path}")  # Shows the not-a-file error
        sys.exit(1)  # Stops the script with an error code

    # --- Permissions ---
    if not os.access(wordlist_path, os.R_OK):  # Checks if the file can be read
        print(f"[!] ERROR: No read permission for: {wordlist_path}")  # Shows the permission error
        sys.exit(1)  # Stops the script with an error code

    print("[OK] Environment is correctly configured.")  # Shows that all checks passed
    print("-" * 60)  # Prints a divider line

    return wordlist_path  # Sends the chosen wordlist path back to main()


def get_password():
    """
    Asks the user to type their password without showing it on screen.

    Returns:
        str: the password the user typed.
    """
    return getpass.getpass("Write your password: ")  # Prompts for a hidden password and returns it


PROGRESS_INTERVAL = 100000  # How many wordlist lines to check between progress updates


def show_progress(lines_checked, stream=None):
    """Shows how many wordlist lines have been checked in interactive terminals."""
    stream = sys.stdout if stream is None else stream
    if hasattr(stream, "isatty") and stream.isatty():  # Avoids progress text in piped output
        stream.write(f"\r[*] Searching wordlist... {lines_checked} lines checked")
        stream.flush()  # Makes the update visible right away


def clear_progress(stream=None):
    """Clears the progress line in interactive terminals."""
    stream = sys.stdout if stream is None else stream
    if hasattr(stream, "isatty") and stream.isatty():  # Only clears text that was shown
        stream.write("\r" + " " * 60 + "\r")
        stream.flush()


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
    try:  # Catches errors while opening or reading the file
        with open(wordlist_path, "r", encoding="utf-8-sig", errors="ignore") as f:  # Opens the wordlist as text, dropping any BOM
            lines_checked = 0  # Counts how many lines have been checked
            for line in f:  # Reads the file one line at a time
                lines_checked += 1  # Updates the line count
                if lines_checked % PROGRESS_INTERVAL == 0:  # Updates only now and then to stay fast
                    show_progress(lines_checked)
                if line.rstrip("\r\n") == password:  # Keeps spaces that may be part of the password
                    clear_progress()  # Removes the progress line before the result
                    return True  # Stops and reports that the password is leaked
        clear_progress()  # Removes the progress line after the search finishes
        return False  # Reports that the password was not found
    except OSError as e:  # Catches file reading errors
        clear_progress()  # Removes the progress line before showing the error
        print(f"[!] ERROR: Could not read wordlist file: {e}")  # Shows the read error
        sys.exit(1)  # Stops the script with an error code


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
    long_enough = len(password) >= MIN_LENGTH  # Checks that the password is long enough
    has_letter = any(c.isalpha() for c in password)  # Checks that at least one character is a letter
    has_digit = any(c.isdigit() for c in password)  # Checks that at least one character is a digit
    has_special = any(c in string.punctuation for c in password)  # Checks that at least one character is punctuation

    return long_enough and has_letter and has_digit and has_special  # True only if every rule passes


RESULT_COLORS = {  # ANSI color codes for each result status
    "SAFE": "\033[32m",  # Green
    "WEAK": "\033[33m",  # Yellow
    "LEAKED": "\033[31m",  # Red
}
RESET_COLOR = "\033[0m"  # Restores the terminal's default color


def supports_color(stream=None):
    """Returns True when ANSI colors should be used on the given stream."""
    stream = sys.stdout if stream is None else stream
    if os.environ.get("NO_COLOR") is not None:  # Respects the NO_COLOR convention
        return False
    if os.environ.get("TERM") == "dumb":  # Avoids codes on dumb terminals
        return False
    return hasattr(stream, "isatty") and stream.isatty()  # Only color interactive terminals


def print_result_summary(status, message, use_color=None):
    """
    Prints the final result in a simple box, colored by status when supported.

    Args:
        status (str): result label such as "SAFE", "WEAK", or "LEAKED".
        message (str): one-line explanation for the user.
        use_color (bool or None): force color on or off; auto-detect if None.
    """
    lines = [f"Result: {status}", message]  # Builds the two lines shown inside the box
    width = max(len(line) for line in lines) + 2  # Finds the widest line plus padding
    border = "+" + "-" * (width + 2) + "+"  # Builds the top and bottom border

    if use_color is None:  # Auto-detects color support when not forced
        use_color = supports_color()
    color = RESULT_COLORS.get(status) if use_color else None  # Picks the status color, if any

    print(border)  # Prints the top border
    for line in lines:  # Goes through each line of the result
        padded = line.ljust(width)  # Pads plain text so color codes do not affect alignment
        if color:  # Wraps the text in ANSI codes only when color is enabled
            padded = f"{color}{padded}{RESET_COLOR}"
        print("| " + padded + " |")  # Prints the line padded to the box width
    print(border)  # Prints the bottom border


def main():
    """
    Main function: parses CLI flags, verifies the environment, asks
    for a password, rejects empty input, checks it against the leak
    wordlist, then checks strength if no leak was found, and prints
    the appropriate result message.
    """
    args = parse_arguments()  # Reads the command-line flags

    print("-" * 60)  # Prints a divider line
    print("Password Check")  # Prints the program heading
    print("-" * 60)  # Prints a divider line

    wordlist_path = check_environment(override_path=args.wordlist)  # Checks the environment and gets the wordlist path

    password = get_password()  # Asks the user for a hidden password

    if password == "":  # Checks if the user entered nothing
        print("-" * 60)  # Prints a divider line
        print("[ERROR] No password was entered.")  # Shows the empty-password error
        print("-" * 60)  # Prints a divider line
        sys.exit(1)  # Stops the script with an error code

    print("[*] Checking if the password is leaked...")  # Tells the user the leak check is starting
    if is_password_leaked(password, wordlist_path):  # Checks if the password is in the wordlist
        print_result_summary(  # Prints the boxed result
            "LEAKED",  # Result label
            "Your password is leaked. Please change it!",  # Explanation for the user
        )  # Ends the print call
        return  # Ends main() after reporting a leak

    print("[*] No leaks found. Checking password strength...")  # Tells the user the strength check is starting
    if not is_password_strong(password):  # Checks if the password fails the strength rules
        print_result_summary(  # Prints the boxed result
            "WEAK",  # Result label
            "Not strong enough: use 12+ characters, letters, digits, and special characters.",  # Explanation for the user
        )  # Ends the print call
        return  # Ends main() after reporting a weak password

    print_result_summary(  # Prints the boxed result
        "SAFE",  # Result label
        "No leaks found and password requirements are met.",  # Explanation for the user
    )  # Ends the print call


# Default path to Crackstation's list of leaked passwords.
# Can be overridden with --wordlist or the WORDLIST_PATH environment variable.
DEFAULT_WORDLIST_PATH = os.path.join(os.path.expanduser("~"), "Desktop", "realhuman_phill.txt")  # Builds the default wordlist path
# Minimum allowed length according to the password policy
MIN_LENGTH = 12  # Smallest password length that counts as strong


if __name__ == "__main__":  # Runs main() only when this file is executed directly
    main()  # Starts the password checker
