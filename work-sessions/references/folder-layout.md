# Folder layout and the sessions index

Names below are the core defaults. The profile header can rename `sessions_dir` (`work-sessions`), `work_dir` (`feature`) and `tests_dir` (`tests`), and its `Layout` section can set a different structure (`references/profile.md`). Which optional folders exist follows the switches (`feature_docs`, `technical_docs`, `sql_log`): profile, else the account config, else the core default.

## Project folder

The project folder is the user's own local working folder: it holds the repos, and the session records sit next to them, outside every repo. It is never a shared team workspace, which only receives finished docs (`references/deliverables.md`, "Team workspace"). The walkthrough offers this shape as the recommended structure, never requires it (`references/profile.md`, "The recommended folder structure"). When the user keeps another shape (for example the project folder is itself a repo), the profile's `Layout` says where the skill's files are kept.

```
<project>/
  work-profile.md            the project profile (references/profile.md)
  <repo>/ …                  repos (profile `Repos`), each with its own git; never inside a session
  <other folder>/ …          deployment, configs, documents (profile `Other folders`: work in it, or leave alone)
  common-test-harness/       when the project has API tests: shared by every session's tests (references/test-harness/)
  common-sqls/               when tests need long shared test-data SQL (README there)
  work-sessions/
    README.md                index of all sessions
    feature-docs/            switch feature_docs: living rules, one file per feature
      README.md              index: feature → file, keywords, interfaces, code or document areas
      <feature>.md
      technical/             switch technical_docs: how each feature is built (references/technical-docs.md)
        README.md
        <feature>.md
    session-01_<date>_<topic>/
    session-02_<date>_<topic>/
    ...
```

A workspace may also keep a global `sessions/session-index.md` (named in the profile's `global_index`, see "Global session index" below) and per-chat notes (the workspace's `CLAUDE.md`).

## One session folder

Folder name: `session-NN_<YYYY-MM-DD start date>_<topic-slug>`, where NN is two digits and the slug is kebab-case English (`invoice-sharing`, `release-notes-q3`).

```
session-NN_<date>_<topic>/
  COMMIT_MESSAGE.txt                code: ready commit message (the user commits);
                                    COMMIT_MESSAGE.<repo>.txt, one per repo, when the session changed several
  PR_BODY.md                        code, only when the user asked Claude to commit: the pull request text
                                    (these two are the only files at the top level)
  feature/
    <TOPIC>_PLAN.md                 always, before any change: description, design sections, decisions D1…
    WORK_STEPS.md                   always: the step-by-step log
    IMPLEMENTATION.md               bigger work: flow, changes and why they sit where they do, not-changed list
    REVIEW.md                       bigger work: checklist with outcomes, findings R1…, sign-off
    <generated artefact>            when the work generated something that needs review (e.g. a migration script)
  <handoff dir>/                    one per profile handoff doc (header handoff_dirs)
    <topic>-<audience>.md           the handoff doc; sent alone
  tests/
    <TOPIC>_TEST_PLAN.md            bigger work: what will be tested, setup, sections §0…
    TEST_RESULTS.md                 whenever tests or checks ran: totals, results table, findings
    COST_ESTIMATE.md                after a real-service test phase: calls, tokens, price, total
    scenarios/
      README.md                     index table of all scenario files
      SETUP.md                      test data of the final run
      <ID>.md                       one file per test (L1.md, S3.md, 2.4.md …)
      screenshots/                  browser checks: sNN-<step>-<what>.jpg
    test-run/
      sN.py                         this session's helpers on top of the shared harness
      t1_<area>.py, t2_<area>.py    test scripts (one per area)
      files/                        only test inputs special to this session
      output/                       files the tests produced (generated documents, exports, downloads), copied when produced
      logs/                         call log, per-test records, state, output of each start; earlier runs kept as *_run1.*
    used-sqls/
      used-sqls.sql                 with sql_log: yes — every SQL run in the session, one numbered block each
```

Only create what the session needs. A small fix may have just the plan, WORK_STEPS (with Implementation and Review sections, if the user agreed), `tests/` and COMMIT_MESSAGE. Non-code work usually has the plan, WORK_STEPS, the document(s) it produces and a check record in `tests/`. The feature doc is updated in every session that changes a feature.

**Where non-code output goes.** Session records (plan, log, review, test results) and documents about the session's own work stay in the session folder. A document the session produces for use outside the session (release notes, a user guide in a repo, a report for a decision, a document for another person) goes where the profile's `Layout` says. Without a rule there, **ask the user where it goes** before writing it, and offer to add the answer to the profile as a gap (`references/profile.md`, "Gaps"). Never pick a place silently. Backlog notes are such documents (`references/plan-and-decisions.md`).

**Team workspace.** When the profile names a team-docs workspace, it is a separate folder that only receives finished docs, through the plugin; it is never a place to work in. Paths during the work still come from this layout and the profile (`references/deliverables.md`, "Team workspace").

**Standalone sessions.** A session folder never links to, mentions or imports another session's files. Shared code and data live in the project folder, next to the sessions folder (`common-test-harness/`, `common-sqls/`). A session's test scripts find the harness by walking up from their own folder, so they keep working wherever the session folder is. Feature helpers are not shared: each session copies what it needs into its own `sN.py`. Sessions that predate this layout keep their old structure as history; say so in the index instead of changing them.

**`used-sqls.sql`.** With `sql_log: yes`, every statement run against the database in the session, by a test script, a shared helper or by hand, is one numbered block:

```sql
-- [2] WRITE (simulation) · test 1.2
-- Expired link: set the current token's expiry to one minute ago.
UPDATE share_tokens SET expires_at = now() - interval '1 minute'
WHERE share_id = :'share_id' AND used_at IS NULL;
```

The file header says how to run one block (with the profile's database client) and where the final run's ids are. A helper that runs SQL carries the same block number in its docstring. Long scripts (a migration, a big setup) are separate files; SQL every session needs goes to `common-sqls/`.

## Sessions index

The top of `<sessions_dir>/README.md`:

```markdown
# Work sessions — <project / area>

One folder per work session: `session-NN_<start date>_<topic>`. Each folder holds the documents and test assets produced in that session.
The project's repos and other folders are listed in `work-profile.md` (`Repos`, `Other folders`).

| # | Folder | Dates | Scope | Outcome |
|---|---|---|---|---|
| 1 | `session-01_2026-10-08_invoice-sharing` | 2026-10-08 | Share links for invoices: plan, build, tests | Committed on `feat/invoice-sharing`. Tests 26/26 pass. Open: handoff review |
```

- **Scope**: what the session was about, in one line.
- **Outcome**: what was delivered; for code the branch, committed or not, test totals (`26/26 pass`); fixed or open findings, open points. Keep it factual and update it when the state changes (for example when the user commits later). A session the user stopped before finishing is marked **Parked**, with the reason and a pointer to its redo step.
- Every session folder has a row. Add a missing one when you notice it.
- Sessions from before the profile (an earlier way of working) keep their rows and layouts; a line under the table says which ones predate it.

Under the table, one `## Session N contents` section per session lists its files with a one-line purpose each, so someone can find a document without opening folders.

## Global session index

When the profile's `global_index` names a global session index (numbers across all projects, usually `<workspace>/sessions/session-index.md`), `new_session.py` adds the row when it opens a session (global number, `<project>_session_NN`, date, topic, folder path relative to the folder that holds `sessions/`) and raises "Next global number". A named file that doesn't exist yet is created. The project's own number stays in the folder name and its index. Without `global_index` the script skips this step; it never searches parent folders. Which chats get a global number, and any per-chat notes, follow the workspace's `CLAUDE.md`.
