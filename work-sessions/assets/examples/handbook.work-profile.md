---
profile_version: 1
sessions_dir: work-sessions
work_dir: work
tests_dir: checks
handoff_dirs:
global_index: ../sessions/session-index.md   # the user numbers sessions across projects
feature_docs: yes
technical_docs: no       # non-code
sql_log: no
worker_tests: no
---
# Work profile — team handbook (example)

<!-- Example for a non-code project: a handbook a small team keeps as Markdown files. Invented; read the core against it, don't copy its facts. -->

How work runs in this project, on top of the work-sessions core (`references/profile.md`). A section that says "core default" uses the core default, chosen by the user. A section that says **not set yet** hasn't been asked: Claude asks the first time the work needs it. Changed only with the user's OK; every change gets a line in the change history.

## Kind of work
Non-code: writing and updating handbook chapters, and short research notes that feed them.

## Repos
None (the folder is not a git repo).

## Other folders
- `sources/`: PDFs and exported pages the chapters cite. Read only; holds secrets: no.

## Stack
- `handbook/`: one Markdown file per chapter, `handbook/README.md` is the table of contents. No build.

## Branches
None (the folder is not a git repo).

## Git host
None.

## Files and secrets
UTF-8, LF. No secrets; personal data of staff never goes into the handbook (names only for role owners, with their OK).

## Layout
- Session folders: `work/` for the plan, log and review; `checks/` for the source check.
- Chapters the session writes or changes go to `handbook/` directly, never into the session folder.
- Research notes go to `research/<YYYY-MM>_<topic>.md`.
- Backlog notes go to `backlog/<topic>.md`.

## Phases
Plan → Draft → Check → Review → Document → Deliver.

## Documents
Plan and log always; the review as a section in the log (all sessions are small); a source check in `checks/` for every chapter change; no commit message.

## Design sections
Outline: one line per section of the chapter, with the source each part rests on.

## Feature docs
Kept; here a "feature" is a handbook topic with rules (e.g. leave requests, expenses). English, prefix `RULE-`.

## Handoffs
None.

## Languages
core default (English).

## Run and test
Checks only: every claim in a chapter traced to its source (policy document, decision note, the user), recorded per claim in `checks/TEST_RESULTS.md`.

## Extra review items
- Every rule in a chapter matches the feature doc of its topic.
- Dates and amounts say which period or year they apply to.

## Test notes
None yet.

## Documents tool
None.

## Start and close
Start: a one-line title for the team's task list. Close: two lines for the chapter announcement (see Project rules). English.

## Team workspace
None.

## Project rules
- A chapter change is announced by the user; Claude prepares a two-line summary for that announcement in the Deliver phase.

## Change history
- 2026-05-11 (session 1): created from the walkthrough; changed defaults: `work_dir: work`, `tests_dir: checks`, phase names, the review always a section, chapters and research notes outside the session folder; left for later: none.
