# Common test harness: guide and template

Use this when a project needs real API test runs with Claude: the backend runs locally, and Claude calls it as different test users, checks the answers and the database, and keeps a full log of every call. Build the harness once per project, the first time a work session needs API tests, and reuse it in every later session.

The scripts here are templates. They contain no project's endpoints, users or data. Fill in the marked "Project settings" blocks; the rest is general and works as it is.

Use the project's own test framework first (unit and integration tests in each repo). This harness is for API runs across test users, with a call log, when those are needed.

The harness is part of the project, not of a session. Building it is a gap in the profile (`references/profile.md`, "Gaps"): propose it, build it on the user's OK, and record in the profile's `Run and test` where it is, how Claude starts and stops what is tested, the "ready" line, and the test users file. The settings themselves stay in the harness scripts.

## What a project's harness folder holds

```
<project>/common-test-harness/
  README.md            this guide, adapted: settings, how to run, change history
  harness.py           login, calls, call log, SQL, results, state (fill in "Project settings")
  start_backend.sh     starts the backend for a run, output to the session's log (fill in "Project settings")
  stop_backend.py      stops it: graceful, or --force to simulate a crash (fill in PROCESS_NAME)
  TEST_USERS.md        test users: aliases, e-mails, roles, the password (from TEST_USERS.example.md)
  TEST_FILES.md        shared upload files, what each contains and is for (only if the API takes files)
  files/               those files; a generator script next to them if they are made by code
```

A session keeps only its own test scripts in `<session>/tests/test-run/` and imports this harness. It never imports another session's files.

## Setting it up for a project

1. Copy the templates into `<project>/common-test-harness/`.
2. `harness.py`, "Project settings":
   - `BASE`: the local API base URL;
   - `LOGIN_PATH`, `login_body()`, `token_from()`: how a test user logs in and where the token is in the answer;
   - `DATA_KEY`, `CODE_KEY`, `MESSAGE_KEY`: the API's response envelope (set to `None` when there is none);
   - `DB_SETTINGS` and `db_env()`: where the local DB connection comes from (an untracked local file or environment variables; never printed). The included `db_env()` is an example that reads a PostgreSQL connection string from a JSON settings file; adjust it to the stack;
   - `PSQL`: full path if `psql` is not on PATH (for another database, swap `sql()` for that database's client).
3. `start_backend.sh`: `BACKEND_DIR`, `START_CMD`, and the test-only settings every run needs (for example raised rate limits).
4. `stop_backend.py`: `PROCESS_NAME`. The script is the Windows version; on Linux or macOS use SIGINT / SIGKILL.
5. `TEST_USERS.md` from `TEST_USERS.example.md`: one user per role, plus an outsider. The SQL that creates them goes in the project's shared SQL folder.
6. A first smoke run: start the backend, log in every alias, call one read endpoint, run `one("select 1")`, stop the backend.
7. Record it in the profile's `Run and test` (on the user's OK) and add the first line of this README's change history.

## Run the backend

```bash
bash common-test-harness/start_backend.sh "<session>/tests/test-run/logs/backend_run1.log"            # in the background
bash common-test-harness/start_backend.sh "<session>/tests/test-run/logs/backend_run2.log" <Setting>=<value>   # extra test-only settings
python common-test-harness/stop_backend.py            # graceful; --force = hard kill
```

Test-only settings go in as environment variables on that process; config files are never edited for a test. Wait for the backend's "listening" line in the log before the first call. External services the backend needs are started by the user, only when a run needs them.

## Use in a session

```python
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))                        # <session>/tests/test-run
COMMON = HERE                                                            # walk up to the project folder
while not os.path.isdir(os.path.join(COMMON, "common-test-harness")) and os.path.dirname(COMMON) != COMMON:
    COMMON = os.path.dirname(COMMON)
sys.path.insert(0, os.path.join(COMMON, "common-test-harness"))
import harness as h
h.use_session(HERE)

h.set_test("1.1")
r = h.call("ADMIN", "GET", "/<resource>")
h.check("1.1", "ADMIN lists <resource>", h.code(r), "200", r[0] == 200)
h.save("t1_example")
```

## What it does for every session

| Function | Behaviour |
|---|---|
| `call(user, method, path, query, body, form, files)` | Logs in the alias on first use (token cached outside the project, `TOKEN_CACHE`) and logs in again on 401. `user=None` = anonymous. A rate-limiter 429 is waited out and retried; a handler 429 with an error code is returned. Repeated query values (lists) become repeated parameters. |
| call log | Every call is appended to `<test-run>/logs/calls.jsonl`: test id, user, method, path, query, body, status, error code, message, duration, response (3000 chars). Values of `password`, `passwordConfirm`, `token`, `authorization`, `refreshToken` are masked as `***`, in requests and responses. Add the project's other secret field names to `MASKED_KEYS`. |
| `code(r)` / `is_code(r, status, c)` / `data(r)` | Compact checks: `"404 NotFound"`, status plus error code, the payload inside the envelope. |
| `sql(q)` / `one(q)` | `psql` against the local DB; the password is never printed. With the profile's `sql_log: yes`, every statement a session runs also goes into that session's `tests/used-sqls/used-sqls.sql`. |
| `check(...)` / `save(name)` | PASS / FAIL line per check; `save` writes `<test-run>/logs/<name>.json`. |
| `save_state(d)` / `load_state()` | Ids of the data a run created, `<test-run>/logs/state.json`, so a later script can continue. |
| `parallel(fns)` | Starts the callables at the same moment (concurrency tests). |
| `f(name)` | Path of a shared test file in `files/` (error if it does not exist). |

## Rules

- Standard library only, plus the database client. No test framework: one plain script per test group, readable top to bottom.
- Claude starts and stops the backend itself, and stops it after every run.
- Never print or log a secret: passwords, tokens, connection strings.
- Test data uses invented people and reserved domains (`example.test`); never real people or real addresses.
- Changing the harness affects every later session's run. Record each change in this README's change history and in the work-steps log of the session that made it.

## Change history

- <date> (session <n>): created.
