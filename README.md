# check-my-password

`check-password.py` is a fully offline, first-line checker for leaked and weak passwords. It scans a local leaked-password wordlist and then applies a basic strength policy, while keeping the entered password in memory only.

## Purpose & Goals

The script automates two checks that people often avoid because online "password checkers" require sending the secret to someone else:

- **Leak check:** compares the entered password line by line against a wordlist you supply locally.
- **Strength check:** verifies at least 12 characters, at least one letter, one digit, and one special character (Python `string.punctuation`).

It is built for privacy-minded users who want a quick, trustworthy local check without transmitting, storing, or logging the password. Leaked-password wordlists are never bundled with this repository.

### Security and privacy

- Passwords are read with `getpass.getpass()`, so input is not echoed to the terminal.
- Passwords are never printed, logged, or written to disk; only non-secret status messages and the result are shown.
- The tool makes no network requests and works entirely offline.
- The wordlist path is resolved and validated before the password prompt: it must exist, be a regular file (not a directory), and be readable before it is opened.
- Wordlist entries are matched exactly, preserving spaces. A leading UTF-8 BOM and Windows (`CRLF`) or Unix (`LF`) line endings are ignored.

## Logic Flowchart

```mermaid
flowchart TD
    A["Run python check-password.py"] --> B["Parse CLI arguments"]
    B --> B1{"Valid arguments?"}
    B1 -- "no (unknown flag or missing value)" --> X0["Usage error message"]
    X0 --> Z2["Exit 2"]
    B1 -- "yes" --> C{"--help or --version passed?"}
    C -- "yes" --> D["Print help or version"]
    D --> Z0["Exit 0"]
    C -- "no" --> E["Environment checks"]
    E --> F{"OS is Windows or Linux?"}
    F -- "no" --> X1["Unsupported OS message"]
    X1 --> Z1["Exit 1"]
    F -- "yes" --> G{"Python 3.8 or newer?"}
    G -- "no" --> X2["Version requirement message"]
    X2 --> Z1
    G -- "yes" --> H["Resolve wordlist: --wordlist, then WORDLIST_PATH, then default; expand ~"]
    H --> I{"File exists?"}
    I -- "no" --> X3["File not found error"]
    I -- "yes" --> J{"Is a regular file?"}
    J -- "no" --> X6["Path is not a file error"]
    J -- "yes" --> K{"Readable?"}
    K -- "no" --> X7["Permission error"]
    X3 --> Z1
    X6 --> Z1
    X7 --> Z1
    K -- "yes" --> L["Prompt with getpass, no echo"]
    L --> M{"Empty password?"}
    M -- "yes" --> X4["No password entered"]
    X4 --> Z1
    M -- "no" --> N["Scan wordlist line by line (exact match, ignore BOM/CRLF)"]
    N --> O{"Wordlist read error?"}
    O -- "yes" --> X5["Print read error"]
    X5 --> Z1
    O -- "no" --> P{"Found in wordlist?"}
    P -- "yes" --> Q["Output: leaked, change it"]
    Q --> Z0
    P -- "no" --> R{"Strength policy met?"}
    R -- "no" --> S["Output: not strong enough"]
    S --> Z0
    R -- "yes" --> T["Output: secure"]
    T --> Z0
```

Error paths exit `1`, and invalid CLI usage (such as an unknown flag or a missing option value) exits `2`. Help, version, and all three completed result paths exit `0`.

## System Requirements, Installation & Usage

### Requirements

- Python **3.8+** (standard library only; no `pip install` needed).
- Windows or Linux.
- A plaintext leaked-password wordlist, one password per line, readable by the current user. The default path currently points to `~/Desktop/realhuman_phill.txt` (`%USERPROFILE%\Desktop\realhuman_phill.txt` on Windows).

### Installation

```bash
git clone https://github.com/LindaStahl/check-my-password.git
cd check-my-password
```

Supply your own wordlist (for example, a local CrackStation list). Do not add wordlist files to Git.
The default path only works if that file is saved directly on your Desktop as `realhuman_phill.txt`. If you save it in another directory, change the path with `--wordlist` or `WORDLIST_PATH` accordingly. The path must point to an existing, readable regular file; `~` is expanded automatically.

### Usage

PowerShell:

```powershell
# Use the default path only if the wordlist is on your Desktop as realhuman_phill.txt
python .\check-password.py

# Override the path for this run
python .\check-password.py --wordlist "$env:USERPROFILE\Desktop\my-wordlist.txt"

# Set the path for the session
$env:WORDLIST_PATH = "$env:USERPROFILE\Desktop\my-wordlist.txt"
python .\check-password.py
```

Linux:

```bash
# Use the default path only if the wordlist is on your Desktop as realhuman_phill.txt
python3 check-password.py

# Override the path for this run
python3 check-password.py --wordlist "$HOME/Desktop/my-wordlist.txt"

# Set the path for the session
export WORDLIST_PATH="$HOME/Desktop/my-wordlist.txt"
python3 check-password.py
```

When prompted, enter only a dummy test value such as `Example!Passphrase123`; never enter a real password you still use. The prompt is `Write your password: ` and the text is hidden.

In interactive terminals the boxed result is color coded: green for safe, yellow for weak, and red for leaked. When output is redirected, `NO_COLOR` is set, or `TERM=dumb`, the result is shown as plain text without ANSI codes.

While scanning the wordlist, interactive terminals also show a running count of checked lines that updates every 100,000 lines, so long searches do not look frozen. Progress output is omitted when output is redirected. Entries are compared with exact, case-sensitive matching; the wordlist is read as UTF-8, a leading BOM and `CRLF`/`LF` line endings are ignored, and spaces are preserved.

## Flags & Options

The wordlist path is chosen with this precedence: `--wordlist`, then the `WORDLIST_PATH` environment variable, then the default path `~/Desktop/realhuman_phill.txt`.

| Option | Behavior | Exit code |
| --- | --- | --- |
| `-h`, `--help` | Show usage information and exit; no wordlist needed. | `0` |
| `--version` | Print `check-password.py 1.0.0` and exit; no wordlist needed. | `0` |
| `--wordlist PATH` | Use `PATH` instead of `WORDLIST_PATH` or the default path. Takes highest precedence and is resolved, expanded (`~`), and validated before prompting; an empty value fails instead of falling back. | `0` when the check completes; `1` if the path is empty, missing, not a regular file, unreadable, or fails during reading. |
| `WORDLIST_PATH` (environment variable) | Used when `--wordlist` is not passed; defaults to `~/Desktop/realhuman_phill.txt`. Resolved, expanded (`~`), and validated before prompting. | `0` when the check completes; `1` if the path is missing, not a regular file, unreadable, or fails during reading. |

With no flags, the script performs the interactive check described above.

Unsupported operating systems, Python older than 3.8, invalid or unreadable wordlist paths, wordlist read errors, and empty passwords exit `1`. Invalid CLI usage (unknown flags or missing option values) exits `2`. Help, version, leaked, weak, and secure results exit `0`.

### Flag output examples

| `--help` | `--version` | `--wordlist` |
| --- | --- | --- |
| ![Help output](docs/screenshots/help.png) | ![Version output](docs/screenshots/version.png) | ![Wordlist flag run](docs/screenshots/wordlist.png) |

## Demo (Screenshots)

The screenshots below show runs with a dummy password and the local default wordlist path. Input is hidden; completed checks end with a boxed result.

| Leaked password | Weak password |
| --- | --- |
| ![Leaked password result](docs/screenshots/leaked.png) | ![Weak password result](docs/screenshots/weak.png) |

| Safe password | Empty password |
| --- | --- |
| ![Safe password result](docs/screenshots/safe.png) | ![Empty password error](docs/screenshots/no-password.png) |
