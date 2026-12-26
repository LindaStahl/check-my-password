# AGENTS.md

Rules for all work in this repository.

## General

- All code and documentation must be in English.
- Keep comments minimal: explain _why_, never _what_.
- Commits and pull requests created with AI assistance must include the line `Assisted-by: OpenCode (DeepSeek V4.1 Flash 1214 Free)` in the commit message and the `ai-assisted` label on the PR.
- If a skill contradicts these rules, AGENTS.md always wins.

## Coding rules

- Follow PEP 8 and use a formatter such as black or ruff format.
- Add type hints to public function signatures where practical (encouraged, but not required).
- Keep concise docstrings on modules and functions.
- Use only the Python standard library unless a new dependency is explicitly approved.
- Add unit tests for the password-checking logic.

## Security checks

- Never print, log, or persist the entered password.
- Read the password with `getpass.getpass()`; never use echoed input.
- Resolve and validate the wordlist path and its read permissions before reading it.
- Never commit secrets or leaked-password wordlists; review diffs before committing.
