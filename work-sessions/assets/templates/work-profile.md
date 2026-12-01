---
profile_version: 1
sessions_dir: work-sessions
work_dir: feature
tests_dir: tests
handoff_dirs:
global_index:          # path of the global session index (relative to this folder or absolute); empty = none
feature_docs:          # switches: yes / no; empty = the account config, else the core default
technical_docs:
sql_log:
worker_tests:
---
# Work profile — {project}

How work runs in this project, on top of the work-sessions core (`references/profile.md`). A section that says "core default" uses the core default, chosen by the user. A section that says **not set yet** hasn't been asked: Claude asks the first time the work needs it. Changed only with the user's OK; every change gets a line in the change history.

## Kind of work
{code | non-code | both — what kind of work happens here, e.g. "backend API changes and their docs"}

## Repos
{One line per repo: path (relative to this folder), what it holds, role (changed here / only handed off to, through which handoff), base branch, branch naming (e.g. `feat/<slug>`), remote. A session's plan names the repo(s) it changes.}

## Other folders
{None — or one line per top-level folder or file group that is not a repo (deployment, configs, loose documents): what it is; part of the work (changed only when a plan says so) or leave alone; read for context: yes / no; holds secrets (yes → only key names are read, never values).}

## Stack
{Per repo: layers in build order, e.g. domain → application → persistence → API. Build command, unit-test command.}

## Branches
{not set yet | rules for all repos (protected branches, worktrees). Base branch and naming per repo are in `Repos`.}

## Git host
{not set yet | Where the repos are hosted; how pull requests are opened and by whom (e.g. "no CLI: Claude writes PR_BODY.md, the user opens the PR"); merge habits.}

## Files and secrets
{Line endings (the repos' `.gitattributes` / `core.autocrlf`) and non-UTF-8 files, and how to edit them safely. Local files that hold secrets and must never be committed; where the local secret lives and what its failure looks like.}

## Layout
{core default — or the session folder layout this project uses. When this folder is itself a git repo: how the skill's own files are kept (local only via `.git/info/exclude` / committed with the repo / next to the repo, Claude opened from the folder above). Where documents for use outside a session go (e.g. backlog notes).}

## Phases
{not set yet | core default | this project's phase names}

## Documents
{not set yet | core default | which documents a session writes here, and any document the core doesn't have}

## Design sections
{not set yet | core default | the plan's design sections for this project, e.g. CLI commands, screens, pipeline steps}

## Feature docs
{not set yet | core default | language, rule prefix, extra sections; for technical docs: folder (core default `<sessions_dir>/feature-docs/technical/`), extra sections}

## Handoffs
{not set yet | None | one entry per handoff doc: name, folder, audience, language, what it must contain, rules (e.g. sent alone, self-contained)}

## Languages
{core default (English) — or one line per document type, e.g. "feature docs: Turkish"}

## Run and test
{not set yet | Test kinds used here. How Claude starts and stops what is tested, and what "ready" looks like. Test-only settings (as environment variables, never config edits). Harness folder and what it offers; test users file; shared test-data SQL folder. External services the user starts.}

## Extra review items
{not set yet | Items added to the core checklist for this stack, e.g. culture-sensitive string handling, the database's concurrency token.}

## Test notes
{not set yet | Inputs that found real bugs here and must always be tried. The user's own test address, for tests that must use real data. With `worker_tests`: how faults are forced here (the test-only SQL: triggers, renames) and how they are removed.}

## Documents tool
{not set yet | Tool for manager documents (Word / PDF), if any.}

## Start and close
{not set yet | None | what Claude hands the user when a task starts and when it closes, e.g. "start: tracking-sheet title + short explanation; close: notes + short commit IDs (work and merge commit); language: …"}

## Team workspace
{not set yet | None | the team-docs workspace this project's finished docs go to (its name in the plugin, the project there) and which docs are sent: feature docs, technical docs, handoffs, backlog notes …}

## Project rules
{Anything else the core must follow in this project.}

## Change history
- {date} (first session): created from the walkthrough; changed defaults: {…}; not set yet: {…}.
