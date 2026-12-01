---
profile_version: 3
sessions_dir: work-sessions
work_dir: feature
tests_dir: tests
handoff_dirs: web-doc
global_index:            # no global numbering
feature_docs: yes
technical_docs:          # empty: follows the account config
sql_log: yes
worker_tests: yes
---
# Work profile — invoices (example)

<!-- Example for a code project: a small invoicing API in Python with a separate web client. Invented; read the core against it, don't copy its facts. -->

How work runs in this project, on top of the work-sessions core (`references/profile.md`). A section that says "core default" uses the core default, chosen by the user. A section that says **not set yet** hasn't been asked: Claude asks the first time the work needs it. Changed only with the user's OK; every change gets a line in the change history.

## Kind of work
Both: API changes (most sessions) and their docs; now and then a customer-facing document about a release.

## Repos
- `invoices-api/`: the API. Base `main`; branches `feat/<slug>`, `fix/<slug>`. Remote on GitHub.
- `invoices-web/`: the web client, another team's repo; this project only reads it and hands off to it. Never changed here.

## Other folders
- `deploy/`: compose file and the staging deploy script. Part of the work only when a plan says so; holds secrets: yes (`deploy/staging.env`, key names only).
- `notes/`: the user's own notes. Leave alone.

## Stack
- `invoices-api/`: Python 3.12, FastAPI, SQLAlchemy, PostgreSQL 16, Alembic migrations.
- Layers in build order: models → services → repositories → routers.
- Build check: `ruff check .` and `mypy app`; unit tests: `pytest tests/unit -q`.
- `invoices-web/` belongs to another team; this project only hands off to it.

## Branches
`main` is kept releasable; no direct pushes to it; the user merges. Base and naming per repo: `Repos`.

## Git host
GitHub. No CLI: Claude writes `PR_BODY.md` when asked to commit, the user opens the PR. Squash merges.

## Files and secrets
- UTF-8 everywhere, LF line endings (`.gitattributes` enforces it).
- `invoices-api/.env` holds the local database URL and the signing key: untracked, never committed, never printed. A wrong database password shows as `password authentication failed` at start.
- Migration files are generated (`alembic revision --autogenerate`) and reviewed before they are applied.

## Layout
core default; backlog notes go to `backlog/<slug>.md` in the project folder.

## Phases
core default

## Documents
core default. Plus, for any change to a public endpoint: a line for the API changelog (`invoices-api/CHANGELOG.md`), written in the Deliver phase.

## Design sections
core default (Entities, Endpoints); "Entities" covers the SQLAlchemy models.

## Feature docs
core default (English, `RULE-`); technical docs in the core default folder.

## Handoffs
- **Web client handoff**: folder `web-doc`, file `<topic>-web.md`, for the web team and their Claude, English. §1 To do + §2 Interface. Sent alone.

## Languages
core default (English for every document).

## Run and test
- Test kinds: unit (`pytest tests/unit`), API tests on the shared harness, a browser check only when the user asks.
- Start: `bash common-test-harness/start_backend.sh <log> [VAR=value ...]` runs `uvicorn app.main:app --port 8040`. Ready line: `Application startup complete.` Stop: `python common-test-harness/stop_backend.py`.
- Test-only settings: `RATE_LIMIT_PER_MINUTE=5000` always; `SMTP_HOST=invalid.example.test` for mail-failure tests.
- Harness: `common-test-harness/` (users ADMIN, ACCOUNTANT, VIEWER, OUT in `TEST_USERS.md`). Shared SQL: `common-sqls/` (`test-users-setup.sql`).
- External services the user starts: the PDF renderer (`docker compose up renderer`), only for export tests.

## Extra review items
- Money: amounts are `Decimal` with two places end to end; no float anywhere in a calculation or a response.
- Time: timestamps stored in UTC; due dates are dates without a time.
- Async: no blocking call (file, network) inside an `async def` route.

## Test notes
- Amounts with three decimals and negative amounts (credit notes) found real bugs here: always try them.
- Customer names with non-ASCII letters in search and in the PDF export.
- Worker tests (the export worker that calls the PDF renderer): the renderer is replaced by `tests/stub_renderer.py`; faults are forced by `common-sqls/faults/fail_nth_export.sql` (a trigger that fails the Nth insert into `export_jobs`, counted by a sequence) and by renaming `export_files`. Each scenario ends with `common-sqls/faults/remove_all.sql`, then a check that no fault trigger is left.

## Documents tool
None; manager reports are Markdown.

## Start and close
None.

## Team workspace
Team-docs workspace `billing-team`, project `invoices`: feature docs, technical docs and backlog notes are sent there.

## Project rules
- Every new public endpoint gets an entry in the API changelog.

## Change history
- 2026-03-02 (session 1): created from the walkthrough; changed defaults: handoff `web-doc`, `sql_log: yes`; left for later: browser checks.
- 2026-03-20 (session 4): added the changelog line to Documents (gap: first public endpoint change).
- 2026-04-08 (session 7): `worker_tests: yes` (the PDF worker's failure handling), its fault SQL in Test notes; Git host, backlog place and team workspace added (gaps).
