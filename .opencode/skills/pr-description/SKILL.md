---
name: pr-description
description: Fills in .github/pull_request_template.md completely from an already-approved commit message and conversation context. Use when the user is about to open or update a pull request.
---

## Workflow

1. Read `.github/pull_request_template.md` to get its exact current structure — never assume the old version.
2. Take the Purpose, Verification, Closes #, and Assisted-by/Skills-applied content from the most recently approved commit message in this conversation.
3. Fill in every field completely:
   - **Purpose & Summary:** rewrite the commit's Purpose line as 1-2 sentences. Fill `Closes #` with the real issue number if one exists in context; if there is none, write `Closes # (no related issue)` rather than leaving a bare, blank `#`.
   - **Author & AI Assistance:** fill "Created by" with the user's name from context (ask if unknown — never guess). Fill "AI Assistance" as `Yes — Assisted-by: OpenCode (<model name>)`. Fill "Agent Skills Applied" with the actual skill names used (e.g. `@create-readme, @commit-message, @pr-description`), never leaving the example text or "None" unless genuinely no skill was used.
   - **Verification & Testing checklist:** tick `[x]` only the boxes that the commit's Verification line, or this conversation, actually confirms were done. Leave a box as `[ ]` if it genuinely wasn't done — never tick a box to make the checklist look complete. If a box doesn't apply (e.g. `@security-reviewer` for a docs-only change), write `[ ] N/A — docs-only change` instead of leaving it as a plain unchecked, unexplained box.
4. Never leave any `<!-- -->` HTML comment, placeholder bracket, or bare `#` in the final output — every line must contain real, specific content or an explicit "N/A" with a reason.
5. Show the complete, fully-filled PR description and wait for approval before using it to open or update the PR.