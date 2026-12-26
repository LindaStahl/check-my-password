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
    A["Run python check-password.py"] --> B{"--help or --version passed?"}
    B -- "yes" --> C["Print help/version"]
    C --> Z0["Exit 0"]
    B -- "no" --> D["Environment checks"]
    D --> E{"OS is Windows, Linux, or Darwin?"}
    E -- "no" --> X1["Unsupported OS message"]
    X1 --> Z1["Exit 1"]
    E -- "yes" --> F{"Python 3.8 or newer?"}
    F -- "no" --> X2["Version requirement message"]
    X2 --> Z1
    F -- "yes" --> G["Resolve wordlist: --wordlist, then WORDLIST_PATH, then default; expand ~"]
    G --> H{"File exists?"}
    H -- "no" --> X3["File not found error"]
    H -- "yes" --> H2{"Is a regular file?"}
    H2 -- "no" --> X6["Path is not a file error"]
    H2 -- "yes" --> H3{"Readable?"}
    H3 -- "no" --> X7["Permission error"]
    X3 --> Z1
    X6 --> Z1
    X7 --> Z1
    H3 -- "yes" --> I["Prompt with getpass, no echo"]
    I --> J{"Empty password?"}
    J -- "yes" --> X4["No password entered"]
    X4 --> Z1
    J -- "no" --> K["Scan wordlist line by line (exact match, ignore BOM/CRLF)"]
    K --> L{"Wordlist read error?"}
    L -- "yes" --> X5["Print read error"]
    X5 --> Z1
    L -- "no" --> M{"Found in wordlist?"}
    M -- "yes" --> N["Output: leaked, change it"]
    N --> Z0
    M -- "no" --> O{"Strength policy met?"}
    O -- "no" --> P["Output: not strong enough"]
    P --> Z0
    O -- "yes" --> Q["Output: secure"]
    Q --> Z0
```

Error paths exit `1`, and invalid CLI usage (such as an unknown flag or a missing option value) exits `2`. Help, version, and all three completed result paths exit `0`.

## System Requirements, Installation & Usage

### Requirements

- Python **3.8+** (standard library only; no `pip install` needed).
- Windows, Linux, or macOS (`Darwin`).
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

In interactive terminals the result is color coded: green for safe, yellow for weak, and red for leaked. When output is redirected, `NO_COLOR` is set, or `TERM=dumb`, the result is shown as plain text without ANSI codes.

While scanning the wordlist, interactive terminals also show a running count of checked lines that updates every 100,000 lines, so long searches do not look frozen. Progress output is omitted when output is redirected. Entries are compared with exact, case-sensitive matching; a leading UTF-8 BOM and `CRLF`/`LF` line endings are ignored, while spaces are preserved.

## Flags & Options

| Option | Behavior | Exit code |
| --- | --- | --- |
| `-h`, `--help` | Show usage information and exit; no wordlist needed. | `0` |
| `--version` | Print `check-password.py 1.0.0` and exit; no wordlist needed. | `0` |
| `--wordlist PATH` | Use `PATH` instead of `WORDLIST_PATH` or the default path. Takes highest precedence and is resolved and validated before prompting; `~` is expanded, and an empty value fails instead of falling back. | `0` when the check completes; `1` if the path is empty, missing, not a regular file, unreadable, or fails during reading. |

| `--help` | `--version` |
| --- | --- |
| ![Help output](docs/screenshots/help.png) | ![Version output](docs/screenshots/version.png) |
| `--wordlist` |
![Wordlist flag run](docs/screenshots/wordlist.png)

With no flags, the script performs the interactive check described above.

Non-zero (`1`) results also occur for an unsupported OS, Python older than 3.8, an invalid wordlist path, or an empty password. Invalid CLI arguments exit `2`. Leaked, weak, and secure results all print their message and exit `0`.

## Demo (Screenshots)

The screenshots below show runs with a dummy password and the local default wordlist path. Input is hidden and only the result is displayed.

| Leaked password | Weak password |
| --- | --- |
| ![Leaked password result](docs/screenshots/leaked.png) | ![Weak password result](docs/screenshots/weak.png) |

| Safe password | Empty password |
| --- | --- |
| ![Safe password result](docs/screenshots/safe.png) | ![Empty password error](docs/screenshots/no-password.png) |
