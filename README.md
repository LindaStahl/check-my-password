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
- The wordlist path and read permissions are validated before the file is opened.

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
    F -- "yes" --> G["Resolve wordlist: flag, then env var, then default"]
    G --> H{"File exists and is readable?"}
    H -- "no" --> X3["Path/permission error"]
    X3 --> Z1
    H -- "yes" --> I["Prompt with getpass, no echo"]
    I --> J{"Empty password?"}
    J -- "yes" --> X4["No password entered"]
    X4 --> Z1
    J -- "no" --> K["Scan wordlist line by line"]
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

Error paths exit `1`. Help, version, and all three completed result paths exit `0`.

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
The default path only works if that file is saved directly on your Desktop as `realhuman_phill.txt`. If you save it in another directory, change the path with `--wordlist` or `WORDLIST_PATH` accordingly.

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

macOS / Linux:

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

In interactive terminals the result is color coded: green for safe, yellow for weak, and red for leaked. When output is redirected or `NO_COLOR` is set, the result is shown as plain text without ANSI codes.

While scanning the wordlist, interactive terminals also show a running count of checked lines that updates every 100,000 lines, so long searches do not look frozen.

## Flags & Options

| Option | Behavior | Exit code |
| --- | --- | --- |
| `-h`, `--help` | Show usage information and exit; no wordlist needed. | `0` |
| `--version` | Print `check-password.py 1.0.0` and exit; no wordlist needed. | `0` |
| `--wordlist PATH` | Use `PATH` instead of `WORDLIST_PATH` or the default path. Takes highest precedence and is validated before reading. | `0` when the check completes; `1` if the file is missing, unreadable, or fails during reading. |

With no flags, the script performs the interactive check described above.

## Output Format

Each interactive run prints one banner with `check-password.py`, the tool version, and a one-line purpose before the environment check and password prompt. Status lines use a fixed prefix set: `[*]` for information, `[OK]` for success, `[!]` for warnings, and `[ERROR]` for errors. Sections and terminal paths use the same 60-character `-` divider, and output is wrapped to fit within 80 columns. `--version` prints only `check-password.py <version>` and exits without the banner or environment check.

## Exit Codes

| Exit code | Result | Terminal paths |
| --- | --- | --- |
| `0` | Success | `--help`, `--version`, leaked password, weak password, secure password |
| `1` | Error | Unsupported OS, Python older than 3.8, missing wordlist, unreadable wordlist, wordlist read error, empty password |

## Demo (Screenshot / Recording)

![Demo](docs/demo.png)

Replace the placeholder above with a screenshot or terminal recording that shows a run using a dummy password and a local wordlist.
