# Vision

## Problem Area

Most online password strength and breach checkers require sending the
actual password to a third party — a website, a browser extension, or
an external API. For a privacy-minded user, or for anyone handling
credentials professionally, this is itself a security risk: the
"check" can become the leak. There is no reason a simple length,
character, and known-breach check needs to leave the user's own
machine at all.

## Long-Term Vision

`check-password.py` aims to become a fast, fully offline, trustworthy
first-line check for leaked or weak passwords — something a
security-conscious user, student, or small team can run locally
without installing dependencies, without a network connection, and
without any risk of the password itself ever being transmitted,
stored, or logged.

The goal is not to replace a full password manager or a corporate
breach-monitoring service, but to be the simple, auditable tool
someone reaches for when they want a quick, honest answer: _is this
password something I should actually be worried about?_

## Core Principles (non-negotiable)

- Never transmit, store, or log a password, in any form.
- Never bundle leaked-password wordlists in the repository.
- Fail loudly and clearly on bad input or a broken environment —
  never silently, and never with an uncontrolled crash.
- Stay dependency-free (Python standard library only) unless a new
  dependency is explicitly justified and approved.

## Future Development (current roadmap)

The following open issues represent the next planned work on this
project:

- **Add a clean CLI banner and consistent output formatting**
  ([#19](https://github.com/LindaStahl/check-my-password/issues/19)) —
  unify the script's visual presentation (banner, section dividers,
  spacing) so all output follows one consistent style, building on
  the color-coding and boxed result work already merged.

- **Harden password input and guarantee no plaintext or derived
  secrets are ever logged**
  ([#20](https://github.com/LindaStahl/check-my-password/issues/20)) —
  audit every code path (including error messages and future logging)
  to guarantee the password, or anything derived from it, can never
  end up in a log file, traceback, or debug output.

- **Add automated unit tests and lint checks that must pass before
  merge**
  ([#21](https://github.com/LindaStahl/check-my-password/issues/21)) —
  wire the existing `tests/` suite and a linter (e.g. `ruff` or
  `flake8`) into the GitHub Actions pipeline as required checks,
  alongside the existing Bandit, Semgrep, and Dependency Review scans.

## Longer-Term Direction (not yet scheduled)

Beyond the current roadmap, possible future directions include:

- A configurable strength policy (e.g. adjustable minimum length)
  instead of a hardcoded constant.
- Packaging as a standalone executable for users without Python
  installed, while preserving the no-network, no-logging guarantees
  above.
