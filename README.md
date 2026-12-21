# Test permission
# check-my-password

A password checker that verifies whether a password has appeared in a
known data breach (checked locally against a leaked-password wordlist (Crackstation)
and whether it meets basic strength requirements — without ever saving
or logging the password anywhere.

## Requirements

- Python 3
- A leaked-password wordlist file, e.g. `realhuman_phill.txt` from
  CrackStation (or any similar plaintext password list, one password
  per line)

## Installation

1. Clone this repository:

git clone https://github.com/LindaStahl/check-my-password.git
cd check-my-password

2. Download or copy a password wordlist file to your own computer
   (e.g. to your Desktop). This file is **not** included in the repo,
   since it's large and contains leaked credential data that shouldn't
   be redistributed through Git.
   The script has been tested with the torrent (684 MiB) downloaded from https://crackstation.net/crackstation-wordlist-password-cracking-dictionary.htm
3. Open `check-password.py` and update the `WORDLIST_PATH` variable
   near the bottom of the file so it points to wherever you saved your
   wordlist file.

## How to run

python check-password.py

The script will ask you to type a password (your input will not be
shown on screen). It will then tell you one of three things:

- Your password was found in the wordlist → **leaked**, change it
- Your password wasn't found, but doesn't meet the strength policy
  (minimum 12 characters, letters, digits, and special characters)
  → **weak**, change it
- Your password wasn't found and meets the strength policy → **safe**

## Status

Work in progress — MVP under development.
