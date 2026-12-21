---
name: create-readme
description: Generates or updates README.md to satisfy all assignment requirements based on the actual codebase, AGENTS.md, and VISION.md. Use when asked to create or update project documentation.
---
## Workflow & Standards

1. **Inspect Before Writing**
   - Read `VISION.md`, `AGENTS.md`, and the main script (`check-password.py`) before drafting.
   - Document only real flags, features, exit codes, and dependencies that exist in the code.

2. **Mandatory README.md Structure**
   Ensure `README.md` is formatted in clean Markdown and includes all five required sections:
   1. **Purpose & Goals:** Explain what `check-password.py` automates, the security problem it solves, and its target audience.
   2. **Logic Flowchart:** Include a clear Mermaid (` ```mermaid `) flowchart illustrating environment checks, input validation, password analysis, error handling/exit codes, and output.
   3. **System Requirements, Installation & Usage:** List exact Python/OS requirements, installation commands, and copy-pasteable CLI usage examples (using safe dummy inputs, never real secrets).
   4. **Flags & Options:** Document every CLI flag/option supported by the script (minimum two, such as `--help` and `--version`) along with expected behavior and exit codes.
   5. **Demo (Screenshot / Recording):** Include a placeholder or link (`![Demo](docs/demo.png)`) for a screenshot or terminal recording showing the script running.

3. **Security & Verification**
   - Explicitly note how passwords are protected (no plaintext logging or echoing).
   - Present the full proposed `README.md` diff and wait for explicit human approval before writing to disk.