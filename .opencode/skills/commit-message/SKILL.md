---
name: commit-message
description: Writes a complete Conventional Commits message in English from the staged diff. Use when the user asks for a commit message.
---

## Workflow

1. Run `git diff --staged` and read the changes in full.
2. Determine the correct type from Conventional Commits: feat, fix, docs, test, refactor, or chore.
3. Write the complete message yourself, fully filled in — never leave placeholders, blanks, or template brackets for the user to complete:
   - **Subject line:** `<type>: <short description in English>`, under 72 characters, written in the imperative mood (e.g. "add", not "added" or "adds").
   - **Purpose:** one short sentence explaining *why* the change was made, not just what changed.
   - **Verification:** a short line stating what was tested and against which concrete acceptance criteria from the related issue (e.g. error handling, flags, logging, exit codes). Ask the user what they actually tested if this isn't clear from the conversation — never invent testing that didn't happen.
   - **Closing line, if this resolves a GitHub issue:** `Closes #<issue-number>`. Determine the issue number from context (the user's request, branch name, or conversation) — ask the user if it's genuinely unclear, rather than leaving a blank `#`.
   - **Attribution line:** `Assisted-by: OpenCode (<model name>)`, naming the actual model used, and which skill(s) were applied (e.g. `Skills applied: commit-message`).
4. Show the complete, ready-to-commit message — with every line filled in, nothing left for the user to edit — and wait for my approval before running any commit.
5. If I ask for changes, revise the full message again rather than only tweaking the part I mentioned.

## Example output

```
feat: add empty password validation

Purpose: prevent the script from running leak/strength checks on
blank input, which previously produced misleading FAIL results.

Verified: tested with empty input (Enter with no text) and confirmed
the script exits with code 1 and prints a clear error message, without
reaching the leak or strength checks. Confirmed a valid password still
passes through normally.

Closes #11
Assisted-by: OpenCode (DeepSeek V4.1 Flash 1214 Free)
Skills applied: commit-message
```