# The project profile

The core is the way of working and is the same in every project. A **project profile** holds what belongs to one project: its facts (stack, build, branches, how to run and test it, files and secrets) and its own ways and preferences (which documents a session writes, in which language, extra review items, extra rules).

One file per project: `<project>/work-profile.md`, next to the sessions folder. Template: `assets/templates/work-profile.md`.

## What a profile may do

- **Fill in facts.** Everything the core needs to know about the project.
- **Add rules.** Extra review items, test notes, documents, project rules.
- **Change a core default.** Only the defaults listed below. A section that is missing or says "core default" means the core default applies. A section that says **not set yet** was skipped in the walkthrough: ask the first time the work needs it ("Gaps" below), never apply the default silently. A missing **fact** section, which has no default (for example `Repos` or `Other folders` in a profile written before they existed), is asked once, as a gap.
- **Never weaken a core rule.** The core rules in SKILL.md ("Core rules") hold in every project. A profile line that would weaken one is not followed. Point it out to the user instead.

The user's own preferences across all projects (how they like decisions presented, who commits) are not in a profile. They live in the user's memory and `CLAUDE.md`.

## Core defaults a profile may change

| # | Group | Core default | Profile section |
|---|---|---|---|
| 1 | Kind of work | decided per session: code or non-code | `Kind of work` |
| 2 | Sessions folder | `<project>/work-sessions/` | header `sessions_dir` |
| 2a | Global session index | none | header `global_index` |
| 3 | Session layout | `feature/` (plan, log, implementation, review), `tests/`, `COMMIT_MESSAGE.txt` at the top | header `work_dir`, `tests_dir`; section `Layout` |
| 4 | Phase names | Plan → Build → Test → Review → Document → Deliver | `Phases` |
| 5 | Documents per session | plan and log always; implementation and review notes (separate files for bigger work, sections for small work, size check with the user); test results when tests ran; commit message when the work changes a git repo; manager report only when asked | `Documents` |
| 6 | Design sections of the plan | API backend: Entities, Endpoints; other work: asked in the first plan | `Design sections` |
| 7 | Feature docs | kept, in `<sessions_dir>/feature-docs/`, rule prefix `RULE-` | header `feature_docs`; section `Feature docs` |
| 8 | Handoff docs | none | header `handoff_dirs`; section `Handoffs` |
| 9 | Languages | English for every document | `Languages` |
| 10 | Testing | the test kinds the work allows (unit, CLI or script runs, API tests, browser checks); API tests on a shared harness built from `references/test-harness/` | `Run and test` |
| 11 | SQL log | off; proposed (as a gap) the first time the tests touch a database | header `sql_log` |
| 12 | Review checklist | the general checklist in `references/implementation-and-review.md` | `Extra review items` (adds; never removes) |
| 13 | Technical docs | kept for code work, in `<sessions_dir>/feature-docs/technical/` (`references/technical-docs.md`) | header `technical_docs`; section `Feature docs` |
| 14 | Test pattern for background work | off (`references/worker-tests.md`) | header `worker_tests`; the fault statements in `Test notes` |
| 15 | Texts at the start and close of a task | none | `Start and close` |
| 16 | Team workspace | none: nothing is sent | `Team workspace` |

Facts with no core default (asked or read from the project): `Repos`, `Other folders`, `Stack`, `Branches`, `Git host`, `Files and secrets`, `Test notes`, `Documents tool`, `Project rules`.

## Switches: profile, account config, core default

The yes / no settings in the header are **switches**: `feature_docs`, `technical_docs`, `sql_log`, `worker_tests`. For each one the first value found wins:
1. the profile header (this project only);
2. the **account config**, `work-sessions-config.md` in the Claude account's config folder (`$CLAUDE_CONFIG_DIR`, else `~/.claude`): the same switches for every project of that account;
3. the core default (table above).

A switch left empty in the profile follows the account config. The account config is the catalog of every switch, with what it does (template: `assets/templates/work-sessions-config.md`); it lives outside the skill folder, so reinstalling the skill keeps it, and each account keeps its own. When the user wants a switch on or off for all projects, offer to create or change that file (with their OK, and a change-history line there). `scripts/new_session.py` prints each switch with where its value came from; record that line in WORK_STEPS Step 1.

Examples of filled-in profiles: `assets/examples/` (a code project and a non-code project).

## The recommended folder structure

Offered in the walkthrough, never required. It is the shape the core is built and checked on:

```
<workspace>/                    optional: only when the user has several projects
  sessions/session-index.md     optional: global session numbers (header global_index)
  projects/<project>/           or just <project>/ on its own
    work-profile.md
    <repo-a>/  <repo-b>/        the repos, each with its own git
    <other folders>/            deployment, configs, documents (profile `Other folders`)
    work-sessions/              sessions index, feature docs, session folders
```

The project folder is the user's own local working folder. It holds the repos; the session records sit next to them, outside every repo. A shared team workspace is never a project folder: it only receives finished docs (`references/deliverables.md`, "Team workspace").

## No profile yet: the walkthrough

When a session opens in a project without `work-profile.md`. Aim: a quick setup; everything the first session doesn't need is asked later, when the work first needs it.

1. **Tell the user** that the project has no profile, and that you will ask a few questions once to set up how work runs here; the rest is asked along the way.
2. **Read what the project already shows** (only inside the project folder): the top-level listing; repos (each `.git`), their stack, build and test commands, base branch, remote; an existing `CLAUDE.md` or `README`; existing sessions, feature docs or other doc folders; a `.gitignore` with local secret files. Put these in as proposals marked "(read from the project)". **Config and secret files** (settings files, `.env`, deploy configs): read the key names only, never the values; never open such a file whole.
3. **Folder structure first.** Compare the folder with the recommended structure (above) and say which case it is:
   - **New or empty project:** propose the recommended structure and create the folders on the user's OK.
   - **The folder already fits** (repos inside, maybe a sessions folder): say so; only `work-profile.md` and anything missing are added.
   - **The folder is itself a git repo:** show the structure, move nothing, and ask how the skill's own files (`work-profile.md` and the sessions folder) are kept: (a) inside the repo, kept local through `.git/info/exclude` (recommended: a chat opened in the repo finds them, and the repo doesn't change; the records stay on this PC only); (b) inside the repo, committed with it (the team shares the records); (c) in a folder next to the repo, with Claude opened from the folder above both from then on (that folder becomes the project folder; the repo is listed in `Repos`). Record the answer in `Layout`; for (a), add the two entries to `.git/info/exclude` on the user's OK.
   - **Several projects:** ask whether the user wants global session numbers across them; if so, the profile's `global_index` names the file, and `scripts/new_session.py` creates it when it is missing.
4. **Ask the short list**, in one message (use a question tool where the session has one), each with the core default or the value read from the project:
   1. folder structure and records place (step 3);
   2. kind of work (code, non-code, both);
   3. repos: path, base branch, branch naming, and the role of each: **changed here**, or **only handed off to** (read, and changed through a handoff doc) (read; confirm);
   4. other folders: each top-level folder or file group that is not a repo, what it is, part of the work or leave alone, holds secrets (read; confirm);
   5. files and secrets: files never to commit, where local secrets live, and tracked files that hold secret keys (read by key names; confirm);
   6. languages: the chat, and each document type (plan and log, feature docs, technical docs, handoffs);
   7. feature docs on or off, and for code technical docs on or off (both decide which folders the script creates);
   8. handoff docs the project already uses (for example a handoff folder in earlier sessions): kept as `handoff_dirs` and `Handoffs`;
   plus anything the first task itself needs (for code: the build and test commands found).
   Everything else goes into the profile as **not set yet**. Keep the first session to three question messages before the first change: this list, the draft profile (step 7), then the plan. A not-set-yet setting the work needs later (for example design sections at the first plan) is proposed in the message that needs it, with its default, and added to the profile on the user's OK: no separate question round.
5. **An existing project with earlier sessions or docs** (for example from an earlier way of working):
   - Earlier sessions stay as they are, as history: numbering continues after the highest one; their layouts are not changed; add a line under the sessions index table saying which sessions predate the profile.
   - Existing feature docs keep their language and layout; record both in the profile (`Feature docs`, `Languages`). Migrate them only when the user asks, as its own session.
   - A parked or unfinished earlier session: list it to the user before the new session opens.
6. **The project's own `CLAUDE.md`**: its facts stay there. The profile points to it ("branches: see `CLAUDE.md`") instead of copying, so the two can't drift apart. A conflict between `CLAUDE.md`, the project and the core (a branch that doesn't exist, a docs place different from the sessions folder) is reported and settled with the user before the profile is saved. When the user settles it differently from `CLAUDE.md`, the profile records the settled value and the conflict, and you offer to update `CLAUDE.md` (the user's file, changed only on their OK). Until it is updated, the settled value in the profile wins.
7. **Show the draft profile** in full and save it only after the user's OK.
8. **Log it** in WORK_STEPS Step 1, once the session is open: profile created, which defaults changed, which sections are not set yet.

## Gaps: a need the profile doesn't cover yet

During a session, when the work needs a document, log, folder or setting the profile doesn't mention (a first handoff doc, a first test run, a new document type with no language set):

When each group usually comes up for the first time:

| First … | Asked then |
|---|---|
| plan | `Design sections` |
| test run | `Run and test`, the harness, `sql_log`, `Test notes` |
| review | `Extra review items` |
| handoff or Deliver | `Handoffs`, `Team workspace`, `Git host` |
| manager report | `Documents tool` |
| when the user wants it | `Phases`, `Start and close`, `worker_tests`, `Branches` rules |

1. Say what is missing and propose the core default (or, without one, a concrete proposal).
2. On the user's OK, add it to the profile and add a line to the profile's change history.
3. Note the profile change in that session's WORK_STEPS.

Never change the profile without the user's OK, even for a fact that is plainly out of date. Propose the change instead.

## How the core reads the profile

- **At the start of every session** read the whole profile, before the session's first step. It is short on purpose.
- **The header** (between `---` lines, plain `key: value`) is the only part scripts read: `scripts/new_session.py` uses it (and the account config for empty switches) to create the session's folders. Keep it in that simple form.
- **The sections** are for Claude. Follow them wherever the core refers to that section. A section marked **not set yet** is asked at first need ("Gaps").
- A fact in the profile that the project contradicts (a renamed branch, a moved harness): report it and propose the profile change; don't silently follow either one.

## The profile and the harness guide

When a project first needs API tests, `references/test-harness/README.md` guides building `<project>/common-test-harness/`. Its "Project settings" blocks (base URL, login, response envelope, DB connection, start command, process name) are facts of the project: record where the harness is and what it offers in the profile's `Run and test` section, and the settings themselves stay in the harness scripts.
