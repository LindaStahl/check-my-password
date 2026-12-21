---
name: python-security
description: Enforces secure Python coding, safe password handling, and pytest patterns for check-my-password. Use when writing, refactoring, or testing Python code.
---
## Workflow & Standards

1. **Zero Secret Exposure**
   - Never print, log, or write raw passwords, tokens, or full hashes to stdout, stderr, or files.
   - Use `getpass.getpass()` for interactive password prompts so input is not echoed to the terminal.
   - Mask sensitive strings (e.g., show only the first 4 characters of a SHA-1 prefix if querying an API like Have I Been Pwned via k-anonymity).

2. **Safe Comparisons & Cryptography**
   - Use `secrets` instead of `random` for any security-sensitive token or salt generation.
   - Use `hmac.compare_digest()` instead of `==` when comparing hashes or secrets to prevent timing attacks.

3. **Input Validation & Error Handling**
   - Validate empty inputs, non-string types, and excessive lengths before processing.
   - Catch specific exceptions (e.g., `ValueError`, `requests.RequestException`) rather than bare `except:`.
   - Never leak stack traces containing user input in CLI error messages.

4. **Testing Requirements**
   - Write `pytest` (or `unittest`) test cases covering weak passwords, strong passwords, edge cases (empty string, unicode, whitespace), and mocked network calls if checking breached password APIs.
   - Run the test suite and verify all tests pass before proposing a commit.