# Deliverables at the end of a session

What a session delivers comes from the profile: its `Handoffs` (zero or more handoff docs), `Documents` (which documents a session writes), `Documents tool` and `Files and secrets`. This file holds the rules that apply to every deliverable.

## Handoff docs

A handoff doc is written for a reader outside the session (another team, another Claude, a customer) who must act on it. The profile lists each one: name, folder (header `handoff_dirs`), audience, language, what it must contain and any extra rules. Template: `assets/templates/handoff.md`. Without a profile entry, a needed handoff is a gap (`references/profile.md`, "Gaps").

Rules for every handoff doc:

- **No assumptions left.** The reader (often their own Claude) must be able to finish their work from the doc **with no assumptions and no extra searching**. Write every fact that work needs: exact field paths (`data.invoice.shareLink.expiresAt`), types (`string | null`), when a value is null, date formats (with or without a time-zone suffix), status / enum values with their meaning, where the value shows, and what did not change. Before handing it over, re-read it as that reader: is anything left to guess?
- **One document per audience per session.** Don't split one audience's needs over several overlapping files (an interface doc plus a separate to-do list); merge them into one doc with the parts below.
- **Self-contained.** The doc is sent alone. It must not link to or mention test results, test IDs ("test 2.2a"), scenario files, the plan, WORK_STEPS, feature docs, rule numbers, session numbers or earlier session documents. Everything the reader needs is written into the doc itself; links to its own sections are fine. If earlier behaviour matters, describe it in a sentence instead of pointing to an older doc.
- **No internal state.** No branch, commit, date or repository status. That is not what the reader needs.

Default structure (a profile may change it per handoff). Header: one line on the scope (what this doc covers, what stays unchanged). Then two parts:

### §1 To do (what the reader must change)

The reader uses it as their task. A summary table (H-n, topic, link to the §2 section), then one item per change (H-1, H-2 …):
- **Problem**: what goes wrong or what is missing, with the screen text, message or code involved.
- **Current / expected behaviour**: in the reader's terms.
- **How to verify**: the steps that show it is done.

Not included: the reader's own file, component or function names, implementation suggestions, test advice, effort estimates. The reader owns how they implement it. If nothing must change on their side, write "None" with one line of reason, and keep §2.

### §2 Interface (facts only)

The reader uses it to update their side of the contract. It contains **only facts about the interface** they need:

1. **What changed / scope**: what changed in behaviour and what stayed the same.
2. **Interfaces**: for an API, method, route, parameters (meaning, type, required, limits), body, response fields with their meaning, and **real request / response examples taken from the test run** (not invented), labelled by what they show ("Example response, revoked invitation"), never by test ID. For other interfaces (a CLI, a file format, an event), the same facts in that shape.
3. **Permissions**: who may use it.
4. **Error codes**: status + code + when it happens ("No change" when none).
5. **Edge cases / unchanged**: empty results, limits, ordering, time zone, non-ASCII text, concurrency behaviour, known issues, related interfaces that did not change.

Not included in §2: implementation plans for the reader's side, UI suggestions, smoke checklists, or "do this" sentences. If a line sounds like advice, phrase it as interface behaviour instead: not "send the end of the day" but "a date without a time is read as 00:00". If something the reader will need is missing on this side, state it as a known gap. What the reader's side should do belongs in §1 as expected behaviour, never in §2.

When the reader asks a question, answer it from the source (interface → handler → query) and, if needed, test the claim before writing it into the doc.

## Manager report (only when asked)

- Non-technical: what was asked, what was delivered, decisions and their reasons (D1, D2 …), the test or check result ("43/43 scenarios passed"), open points and proposed follow-ups.
- Built from WORK_STEPS and the test results, in the profile's language for manager documents.
- Format and tool: the profile's `Documents tool` (core default: a Markdown file). When the tool builds Word or PDF, follow its own instructions. For small changes to an existing report, point the user to the tool's source so they can edit and rebuild it themselves, instead of rebuilding it through Claude.

## Pre-commit check (*code*)

When the user is about to commit (or asks for a check):
Per repo the session changed:
1. `git status` and `git diff --stat <base>`: only the session's files, each with the expected number of changed lines. A file shown as fully rewritten usually means changed line endings → restore the original line endings byte-wise.
2. Encoding: files the profile's `Files and secrets` lists as non-UTF-8 still decode the same and their special characters are intact.
3. Local secrets: the files the profile names as never-commit are untracked and don't appear in `git status`; tracked config files that hold a default secret show no change. If the user reset a config file, check that no other keys were lost with it.
4. A schema migration in the diff: say whether it was applied locally and where its generated script is for review.

Report the result in WORK_STEPS. The user commits.

## Other documents (when the topic needs them)

- A legal or privacy risk note for whoever handles that, when personal data is shared, copied between parties or used for contact (language per the profile).
- The generated script of a new schema migration, in `feature/`, for review before it is applied anywhere but locally.
- Any document type the profile's `Documents` adds.

## COMMIT_MESSAGE.txt (*code*)

The user commits; Claude prepares the message. Format:

```
<type>(<scope>): <what changed, lower case, no period>

- Behaviour change in one or two lines (what a user of the interface sees)
- New / changed interfaces:
  POST batches/requests/{requestId}/items/submit   body { itemIds? }
  with the important rules (limits, idempotency, error codes, permission)
- Domain / storage changes (entities, statuses, migration yes/no)
- What stayed unchanged when someone could expect otherwise
- Tests added; with more than one test phase, a small table:
  Phase | External service | Checks passed
  1     | stub             | 85/85
  2     | real (via proxy) | 85/85

Co-Authored-By: <as the environment specifies>
```

- `type`: feat / fix / refactor / test / docs / chore; `scope`: the feature area.
- **Several repos:** one message per changed repo, `COMMIT_MESSAGE.<repo>.txt`, each about that repo's change only; when one change needs the other (an interface and its client), each message says so.
- After the message, tell the user which files to leave out of the commit (the profile's never-commit files) and whether a migration must be applied.

## When the user asks Claude to commit (*code*)

The user normally commits. Only when they explicitly ask Claude to commit (core rule 1), for that commit:
1. Take the message from `COMMIT_MESSAGE.txt` (without any "do not commit" note the file carries), commit the session's files on the feature branch, push the branch.
2. **Check the remote**: the commit's hash, its files and its message are there as meant.
3. Write the **PR body** to `PR_BODY.md` at the session's top level: title, base ← compare branch, problem, changes, tests (with the phases when there were several), known limits, deployment notes. How the PR is opened follows the profile's `Git host` (core default: the user opens it from this file).
4. **Check the base branch on the remote**: does the branch merge cleanly into it (`git merge-tree`), and does the merged result build.
5. After the user says the PR is merged: fetch, check the merge commit's parents, check that the merged content has no difference from the feature commit's content, and fast-forward the local base branch.

Log each step in WORK_STEPS. Anything unexpected (a conflict, a failing build, a difference after the merge) is reported, never fixed silently.

## Team workspace (when the profile names one)

The profile's `Team workspace` names a shared, documents-only workspace kept by the team-docs-workspace plugin. The work itself always happens in the local project; the team workspace only **receives** finished docs.
- **Reading**: before reading a doc there (for example the team's current feature doc), let the plugin sync the workspace, so the doc isn't stale.
- **Sending**: never write into the team workspace directly. In the Deliver step, offer to send the docs the profile lists (feature docs, technical docs, handoffs, backlog notes …), suggest the files and let the user pick. Hand the picked files to the plugin: it decides where each goes, runs its checks, and commits and pushes on the user's OK.
- **Updating an earlier team doc**: prepare the new version locally (in the session), then hand it to the plugin the same way.
- Note in WORK_STEPS what was sent and where the plugin put it.

Without a `Team workspace` entry nothing is sent; when the user asks for it, it is a gap (`references/profile.md`, "Gaps").
