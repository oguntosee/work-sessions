# work-sessions

A [Claude Code](https://code.claude.com) skill that runs every piece of work as a numbered, fully logged **work session**.

Each session is one folder with:
- a **plan** with numbered decisions (D1, D2 …), each with options and a recommendation, agreed by you before anything changes;
- a step-by-step **log** (`WORK_STEPS.md`), false starts included;
- implementation and **review** notes, with every review item's outcome;
- **test evidence**: scenario files and results you can open or repeat;
- a ready **commit message**. Claude never commits unless you ask; you do.

Across sessions it keeps **feature docs**, the agreed rules of each feature, so a new chat can continue where the last one stopped without you explaining anything again.

It works for code (features, fixes, reviews, test runs) and for non-code work (documents, research).

## How it fits your project

Each project gets a short **profile**, `work-profile.md`: its repos and their role, other folders, branches, languages, how to build and test, which documents a session writes. Claude creates it with you in the first session, with a short list of questions; everything else is asked the first time the work needs it.

The skill offers a recommended folder structure but never requires it:

```
<project>/
  work-profile.md
  <repo-a>/  <repo-b>/        your repos, each with its own git
  <other folders>/            deployment, configs, documents
  work-sessions/              sessions index, feature docs, session folders
```

If your project folder is itself a git repo, the skill keeps its files inside it, excluded from git through `.git/info/exclude` (or committed, if you prefer). Nothing is moved.

## Install

1. You need Claude Code and Python 3 (`python --version`).
2. If you have another work-session-style skill installed, move it out of your skills folder, so the two don't compete.
3. Copy the `work-sessions/` folder of this repo to your personal skills folder:
   - Windows: `%USERPROFILE%\.claude\skills\work-sessions\`
   - macOS / Linux: `~/.claude/skills/work-sessions/`

   It must contain `SKILL.md` directly. For one project only, use `<project>/.claude/skills/work-sessions/` instead.
4. Optional check: `python <skills folder>/work-sessions/scripts/check_core.py` should end with `23/23 checks passed`.
5. Start a new Claude Code chat in your project folder.

## Your first session

Ask for a real, small piece of work, for example: *"New session: add sorting by date to the list endpoint."*

1. **Profile setup** (once per project). Claude compares your folder with the recommended structure and asks a short list in one message: kind of work; each repo with its base branch and whether it is changed here or only handed off to; other folders (work in them or leave alone, secrets or not); files that must never be committed; languages; feature docs on or off. Config files are read by key names only, never their values. Existing session folders and docs are kept as they are. You see the draft profile before it is saved.
2. **Opening the session:** the skill's script (`scripts/new_session.py`) creates the session folder and prints the switches in force.
3. **Step 1:** Claude restates your request, reads the relevant feature doc and code, builds the starting code, and names the closest earlier work it will follow.
4. **Plan:** numbered decisions, each with options and a recommendation. Answer in one line (`D1: a, D2: ok`). Nothing changes before you agree.
5. Then branch, build, test, review, feature docs and commit message, as the work needs.

Expect about three messages of questions before the first change in the very first session; later sessions skip the setup.

## What's inside

- `work-sessions/SKILL.md`: the way of working and the ten core rules.
- `work-sessions/references/`: one file per step (profile, folder layout, plan and decisions, testing, review, feature docs, deliverables).
- `work-sessions/assets/templates/`: starting files, including the profile template.
- `work-sessions/assets/examples/`: two invented sample profiles (a code project and a non-code project).
- `work-sessions/scripts/`: `new_session.py` (opens a session) and `check_core.py` (checks the skill itself).

The "Team workspace" parts refer to a separate plugin for sharing finished docs with a team. That plugin is not published; the skill works fully without it.

## Feedback

Issues are welcome: what was unclear in the setup, which questions felt unnecessary, which documents you actually read, and anything Claude did against your wishes. Please leave out anything confidential.

## License

[MIT](LICENSE)
