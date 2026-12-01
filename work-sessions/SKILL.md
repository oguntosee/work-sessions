---
name: work-sessions
description: Run work in a project (features, fixes, reviews, test runs, and non-code work such as docs or research) as numbered, fully logged work sessions — one folder per session with a WORK_STEPS.md log, a plan with numbered decisions, implementation and review notes, tests with evidence, the session's deliverables and a commit message; plus a sessions index and living per-feature rule docs. Each project has a work-profile.md with its facts and its own ways of working; the skill reads it, and creates it with the user on the first session. Use it whenever the user starts, continues, parks or wraps up a piece of work — "new session", "continue session 6", "plan this", "review the diff", "test it", "update the feature doc", "write the handoff / commit message", "check before I commit", "park this" — and whenever they ask for a change in a project with a `work-sessions/` folder or a `work-profile.md`, even if they never say "session".
---

# Work sessions

Every piece of work runs as a **work session**: one folder that holds the plan, a step-by-step log, the implementation and review notes, the test evidence and the deliverables of that piece of work. What the features *do* (their rules) lives across sessions in the feature docs.

This skill is the **core**: the way of working, the same in every project. What belongs to one project lives in its **project profile**, `<project>/work-profile.md`: facts (stack, build, branches, how to run and test, files and secrets) and the project's own ways (which documents a session writes, languages, extra review items, extra rules). On/off switches the user wants for all their projects live in the **account config** (`work-sessions-config.md` in the account's config folder); a profile overrides it. Read `references/profile.md` for what a profile holds and may change.

This skill covers **how** a piece of work is done, in the local project. A shared team-docs workspace (kept by the team-docs-workspace plugin) is not a place to work in: when the profile names one, finished docs are handed to the plugin, which decides where they go (`references/deliverables.md`, "Team workspace").

Why this matters:
- **Continuity.** A new conversation reads the profile, the sessions index, the feature doc and the last WORK_STEPS.md and continues where the work stopped, without the user re-explaining anything.
- **Evidence instead of claims.** "It works" is backed by runs, outputs and logs that anyone can open or repeat, and "it was reviewed" by a written review.
- **Free reporting.** The index row, a manager report and the commit message are written from the session documents, not from memory.

## Core rules

These hold in every project. A profile can add to them but never weaken them; if a profile line would, say so instead of following it.

1. **The user decides.** Scope, design decisions, anything risky or hard to undo, every commit / push / merge, and every change to the profile. Never commit, push or merge unless the user explicitly asks for that one; prepare `COMMIT_MESSAGE.txt` instead.
2. **Claude does the work and reports it.** Explore, propose, build, test, review, document. Small decisions may be taken by Claude, but list them under "Decisions made by Claude (reported to the user, easy to change)" so the user can overrule them.
3. **A plan with numbered decisions before any change.** Every piece of work, small or big, fix or feature. Being small or blocked is never a reason to skip the plan or write it afterwards.
4. **Stop at decision points.** When a choice changes the design, a contract, data, permissions or what is delivered, write the options with a recommendation and wait. Don't continue on an assumption. A message that asks for a decision ends with it: the decision table or summary goes last, right before the question, never above a long block of text. When one message asks several things, the order at the end is: decision table, then short single-line questions (size check, a profile gap), then the closing question.
5. **Fix or feature.** Work that starts from Claude's own finding (a test finding, a review item, a follow-up Claude proposed) may only *fix*: make the work do what it already intends or documents. Anything *new* needs the user's request. When it is borderline, say which one it is and why in the plan.
6. **Log as you go.** WORK_STEPS.md is written during the work, step by step, including false starts.
7. **Evidence.** Every result claimed can be traced to something recorded (a logged call, an output, a file, a source). A reasoned claim is labelled as reasoned, never presented as measured.
8. **Review with a record.** Changes are reviewed against a checklist, and every item gets a written outcome.
9. **Standalone sessions, one thing at a time.** One topic per session. A session folder never links to, mentions or imports another session's files; what sessions share lives in the project folder. A side finding is noted (findings list, or a backlog note on the user's OK), never started as parallel or background work.
10. **No secrets anywhere.** Passwords, tokens and connection strings are never printed, logged, written down or shown in the conversation. Config and secret files are read by key names only, never opened whole.

## Before anything: profile, index, feature

1. **Find the project** (`<workspace>/projects/<project>/` or the folder the user names) and **read `work-profile.md`**. No profile yet → run the walkthrough in `references/profile.md` ("No profile yet") before the session opens: it offers the recommended folder structure and asks a short list; the rest is asked when first needed. A profile fact the project contradicts → report it and propose the change. The profile's `Project rules` hold for the whole session, on top of the core rules.
2. Read `<sessions_dir>/README.md` (the index of all sessions). When continuing, read that session's WORK_STEPS.md and test results too. A **Parked** or unfinished session other than this one: mention it to the user in one line.
3. **Find the feature(s) the task touches and read their feature docs** (when the profile keeps feature docs). Match the task against `feature-docs/README.md`: names, keywords, interfaces (routes, commands, pages) and code or document areas, because the user may describe the change without naming the feature. The doc's rules are the current agreed behaviour: a change keeps them or changes them on purpose, as a decision. If the work contradicts a documented rule, report it as a finding instead of silently picking one side. No match → a new feature; its doc is created in the Document phase. A feature with no doc yet: earlier sessions are the source (`references/feature-docs.md`, "Existing features without a doc"). *Code:* when technical docs are kept, read the feature's technical doc too (`references/technical-docs.md`). A doc kept in the team workspace is read only after the plugin has synced it.
4. Check memory for the feature's status and the user's standing preferences.

## Session lifecycle

One session = one topic (one feature, one fix, one review, one test campaign, one document). An unrelated new request gets a new session; a follow-up on the same topic continues the current one.

The phases (core default names; the profile's `Phases` may rename them) each leave a document. Parts marked *code* apply when the work changes code; non-code work skips them. Whether a session is code or non-code follows the profile's `Kind of work`; when the profile allows both, the plan says which.

| Phase | Document (bigger work) | Small work |
|---|---|---|
| Plan | `<TOPIC>_PLAN.md` (always) | same, shorter sections |
| Build | `IMPLEMENTATION.md` | "Implementation" section in WORK_STEPS |
| Test | test results + one scenario file per test (+ test plan) | same, shorter |
| Review | `REVIEW.md` | "Review" section in WORK_STEPS |
| Document | the feature doc(s), updated | same (always, when feature docs are kept) |
| Deliver | the profile's handoff docs; `COMMIT_MESSAGE.txt` (*code*) | same |

Folder names below are the core defaults (`feature/` = the profile's `work_dir`, `tests/` = its `tests_dir`). Layout details: `references/folder-layout.md`.

### 0. Open the session
```
python <this skill>/scripts/new_session.py <project folder> <topic-slug> "<one-line scope>" [--non-code]
```
It reads the profile header, creates `<sessions_dir>/session-NN_<YYYY-MM-DD>_<topic-slug>/` with WORK_STEPS.md and the folders the profile asks for, adds an "in progress" row to the sessions index, and creates the feature-docs index if feature docs are kept and it is missing. When the profile's `global_index` names a global session index, it also takes the next global number and adds the row there (parent folders are never searched). `--non-code` leaves out the handoff folders and the SQL log for a session that changes no code. It prints the numbers and the switches in force (with where each came from: profile, account config or default); use them in WORK_STEPS' title, Step 1 and when reporting. Templates for every other file: `assets/templates/`.

When the profile's `Start and close` asks for a start text (for example a title and a short explanation for the user's tracking sheet), give it now, in the fields and language it names.

### 1. Understand and explore → WORK_STEPS Step 1
- Restate the request in the user's words (quote them when short) and the goal behind it.
- Note which feature doc(s) were read and which of their rules the request touches.
- Read what is involved and **find the closest precedent**: an existing piece of work with the same shape (a feature, a document, a script). New work mirrors it; record which one. A precedent may be named per part (one for the behaviour, one for the deliverable), or "none close; nearest is X, for Y". Copy its structure, not its mistakes: when you notice one, fix it in the new work and record the precedent's copy as a pre-existing finding.
- **Reproduce read-only** when it helps: reading data or running a read-only query before the plan is welcome. Look names (columns, fields, routes) up before using them, never guess. With `sql_log`, the queries go into the SQL log, false starts too.
- *Code:* **build the base** of each repo the work touches (profile `Repos`), before the plan. A base that doesn't build is reported now and becomes a decision in the plan, never fixed silently.
- **Check the goal when the work changes kind.** When exploring shows the work is different from what was expected (no change on this side, much bigger, someone else's part), restate the session's goal in one line and recommend what serves that goal, even if that means switching or parking the work.
- Answer the user's questions with facts from the source, naming the files.
- Record the settings in force: the switches, and the language of each document type from the profile (no language question).

### 2. Plan and decisions
- Write `feature/<TOPIC>_PLAN.md` from `assets/templates/PLAN.md` before any change (`<TOPIC>` = the topic in upper snake case). It holds the description (feature: what happens and which need it serves; fix: current behaviour, expected behaviour, cause, fix-or-feature classification), what already exists, the design sections the profile names (core default for an API backend: entities and endpoints with types, roles, errors and a short numbered flow; when the profile's `Design sections` is not set yet, propose the default in this plan and add it to the profile on the user's OK), side effects, and the numbered decisions D1, D2 … with options and a recommendation. The user's answer is recorded as **Agreed:** …; bump the version on every agreed change.
- **Size check.** Bigger work always gets the separate files, without asking. When the work looks small (one area, a few files), ask whether the implementation and review notes may be sections in WORK_STEPS instead, unless the profile's `Documents` already settles it. Ask it as **its own short line** after the decisions, so it can't be missed; unanswered → "taken as recommended", recorded in Step 1.
- **The user can't follow the options?** Stop deciding and first explain how it works today, step by step, with a concrete example, real failure answers and each side's checks; then return to the decisions.
- **Out of scope but real?** On the user's OK, write a backlog note and link it from the plan; its place is the profile's `Layout`, else ask.
- Nothing is changed until the user has read the plan and agreed the open decisions. A change agreed later goes into the plan first, then into the work. Details: `references/plan-and-decisions.md`.

### 3. Branch (*code*)
In each repo the plan changes (profile `Repos`): start from the base branch (fetched first when the repo has a remote) with a clean working tree (the skill's own files, when kept in the repo, don't count), and create the branch with the repo's naming; the same branch name in every repo of the session. Record each base commit. A dirty tree or a stale base: tell the user instead of guessing.

### 4. Build → IMPLEMENTATION.md
- *Code:* layer by layer in the profile's order (`Stack`), following the precedent. Build after every meaningful step, with a build that covers the changed files; judge it by the exit code and the tool's own summary, in the language the tool prints in. Broken code doesn't move on. New rules get unit tests, failing first. Follow the profile's `Files and secrets` (encoding, line endings). At the end, check the diff: only the lines you meant.
- *Non-code:* draft the document(s) in the plan's structure, with sources for each fact.
- Write `IMPLEMENTATION.md` (`references/implementation-and-review.md`): the flow, every change with **the reason it sits where it does**, what was deliberately left unchanged, and a **decisions → code → proof** table (each agreed decision, where it is, what proves it). WORK_STEPS gets a short summary and a link.

### 5. Test → tests/
Read `references/testing.md` before the first test run of a session. In short:
- A test plan for bigger work, written before the run. Every new or changed rule gets at least one test. When the scope changes mid-session, add a section to the test plan first, then run.
- Run what the profile's `Run and test` describes; Claude starts what is tested and stops it at the end. Test-only settings go in as environment variables, never as config edits. The first API test run of a project with no harness: build one from `references/test-harness/` (and add it to the profile, as a gap).
- One scenario file per test and a test results file with the totals and findings.
- Files a test produces (generated documents, exports, downloads) are copied into `tests/test-run/output/` when they are produced, and named in the results.
- A test that must use a real person's document or data: no message may reach the real person (the user's own test address on the record, mail pointed to a host that doesn't exist, for that run).
- Judge runs by exit codes; when text must be matched (a ready line, an error), check the language the tool prints in first.
- A failing test: **check the test first**. A failure is a product finding only once the evidence shows it.
- Findings F1, F2 … with a class: *this work* (fix now) / *pre-existing* / *out of scope* (propose a separate task).
- With `sql_log: yes`, every SQL statement the session runs is a numbered block in `tests/used-sqls/used-sqls.sql`.
- Non-code work: check each claim against its source and record the check the same way.
- On the user's request, a second phase against the real external service, through a fault-emulating proxy, with a cost estimate; the phases show in the results, the commit message and the PR body.
- With the switch `worker_tests` on: background work is tested with the pattern in `references/worker-tests.md`.

### 6. Review → REVIEW.md
Review the whole change the way a strict reviewer would (*code:* the branch diff against the base), against the core checklist plus the profile's `Extra review items` (`references/implementation-and-review.md`). Record **every item with its outcome**, both "issue → R1" and "checked, OK: why". Findings R1, R2 … get a location, severity, the user's decision (fix now / accept / separate task), the fix and its proof; fixes are re-tested. Record the user's sign-off. **No code diff** (a change to documents only): draft the documents of the Document and Deliver phases first, review those drafts with the non-code checklist, then finalise them. When findings or questions grow into behaviour different from this work, propose: commit the current work as it is, and do the new work in a new session with its own plan.

### 7. Document → feature docs
Read `references/feature-docs.md`. Update the living rule doc of each feature the session touched, at business level, in the profile's language: new, changed or removed rules (each with the tests that prove it, prefixed with the session: `S6/L13`), validations, states, limits, side effects, permissions. A new feature gets a doc and an index row; keep the index's matching hints current. **Known issues**: every item this session accepted or moved to the backlog (review findings, even minor; test findings; backlog notes; rules only checked by reading the code) gets a line with the session and its ID. Add a change-history line, and note in WORK_STEPS which rules changed.
*Code:* when technical docs are kept, update the feature's technical doc in the same step, or create it if missing (`references/technical-docs.md`).

### 8. Deliver
Read `references/deliverables.md`.
- **The profile's handoff docs**, each for its audience. A handoff doc that is sent alone is self-contained (no links to session files, no test IDs, no internal state) and complete enough that its reader needs no assumptions.
- **Manager report** only when asked, built from the log and the feature doc, with the profile's `Documents tool`.
- **`COMMIT_MESSAGE.txt`** (*code*): conventional-commit subject and a body on what changed and why; it names the files that must not be committed (profile `Files and secrets`). One per changed repo: `COMMIT_MESSAGE.<repo>.txt` when the session changed more than one.
- **Pre-commit check** when the user is about to commit: only the session's files changed, no encoding or line-ending changes, local secrets left out. Report; the user commits.
- **Only when the user asks Claude to commit**: commit and push, check the remote, write `PR_BODY.md`, check the base branch merges and builds, and after the merge check it (`references/deliverables.md`).
- **Team workspace** (profile): offer to send the docs it lists; the user picks the files; hand them to the plugin.

### 9. Close
- Final WORK_STEPS step: what was delivered, what is open.
- When the profile's `Start and close` asks for a close text (for example notes and short commit IDs for the user's tracking sheet), give it, in the fields and language it names.
- A session that started from a backlog note updates it: status, a one-line outcome, what closes it (or remove it when done).
- Update the session's index row (scope + outcome) and its contents section. Add a missing row for an earlier session when you notice one.
- Save or refresh a memory note for the feature: status, what still waits for the user.
- If the workspace's `CLAUDE.md` asks for a per-chat log note, write it with the session's numbers.
- Name follow-ups as separate tasks; don't fold them into this session.

### Gaps in the profile
When the work needs a document, log, folder or setting the profile doesn't cover yet: propose it (core default first), add it to the profile on the user's OK with a change-history line, and note it in WORK_STEPS (`references/profile.md`, "Gaps").

### Parking a session
When the user stops work before it is finished or committed: add a `## Step N — Parked (<date>)` step with the reason, the state (working tree, branch, data left behind) and **exact redo steps**; set the index outcome to **Parked** with a pointer to that step; update the memory note.

## WORK_STEPS.md — the log

The most important file. Write it **as you go**, one `## Step N — <title> (<date>)` per phase or notable event. Each step answers *what was done, why, and what came out*, with names of files, interfaces and numbers. Record false starts too; those notes save the most time later. Style and an example: `references/work-steps.md`.

## Reference files

- `references/profile.md`: the project profile, the walkthrough, gaps.
- `references/folder-layout.md`: session folder layout, naming, the sessions index.
- `references/work-steps.md`: how to write the log, with an example.
- `references/plan-and-decisions.md`: plan structure, decision table, versioning, test plan.
- `references/implementation-and-review.md`: IMPLEMENTATION.md and REVIEW.md, with the core review checklist.
- `references/testing.md`: evidence, test kinds, scenario files, test results, findings, SQL log.
- `references/test-harness/`: guide and templates for a project's API test harness.
- `references/worker-tests.md`: the optional test pattern for background work (switch `worker_tests`).
- `references/feature-docs.md`: the living rule docs and their index.
- `references/technical-docs.md`: the technical doc per feature (switch `technical_docs`).
- `references/deliverables.md`: handoff docs, manager report, commit message, pre-commit check, committing on request, the team workspace.
- `assets/templates/`: starting files for all of the above, including `work-profile.md` and the account config `work-sessions-config.md`.
- `assets/examples/`: two filled-in profiles (a code project, a non-code project), to show what a profile looks like.
- `scripts/check_core.py`: checks the core itself (run it after changing the skill).
