# Testing with evidence

The point is evidence: every claim in the test results can be traced to something recorded (a logged request and response, a command's output, a screenshot, a source), and the run can be repeated.

What runs here, how it starts and stops, which test kinds the project uses and where its harness lives are in the profile's `Run and test`; inputs that must always be tried are in its `Test notes`. This file is the way of testing that holds everywhere.

## Test kinds

Use the kinds the work allows (profile `Run and test`, core default: whatever the project supports):
- **Unit tests**: new rules get unit tests, failing first, in the Build phase.
- **Script or CLI runs**: run the program as a user would, capture output and exit code.
- **API tests**: against the running service, through the shared harness (below).
- **Browser checks**: drive the UI with the test users, with screenshots and network evidence (below).
- **Checks for non-code work**: each claim checked against its source (below).

Optional pattern: with the switch `worker_tests` on, failure handling in background work is tested with the real worker, a stubbed external service and test-only database faults: read `references/worker-tests.md`.

## When the test scope changes

When the scope changes during a session (a new phase, a new kind of test, more scenarios), **add a section to the test plan first**, then run. The plan stays the record of what was meant to be tested.

## Real-service phase (on request)

When the user asks for proof against the real external service (an AI backend, a payment provider), run the same scenarios a second time against it:
- Put a small **logging proxy** between the product and the service. It passes calls through and only emulates the faults that must come from the service side (an unusable answer, a failed call, a missing item, an outage, a slow answer). Everything else is real.
- Each real-service run gets a short **cost estimate** (`<tests_dir>/COST_ESTIMATE.md`): number of calls, input and output tokens (or the service's own unit) taken from the logs, times the price table, and the total. Name the price source and its date.
- The test results show the **phases** (phase, external service, checks passed), and so do the commit message and the PR body (`references/deliverables.md`).

## Safety in test runs

- Test-only settings go in as **environment variables on the process**, never as edits to config files.
- Create test data through the interface where possible. SQL only for what the interface can't do, as clearly named statements, logged when `sql_log: yes`.
- **Destructive statements** (delete, truncate, drop, bulk updates on shared data) and setup scripts that change shared data run only with the user's OK, every time.
- Never print, log, write down or show secrets in the conversation (core rule 10); read config files by key names only. Diagnose config problems without exposing values: compare files by hash, and say which file holds a working value, never the value itself.

## Environment

- **Judge a run or a build by exit codes.** When text must be matched (a ready line, an error, a summary), check first which language the tool prints in on this machine, or set the tool's output language for the run.

- **Start what is tested yourself**, in the background, the way the profile describes, with its output going to `<tests_dir>/test-run/logs/<service>_runN.log`. Wait for the profile's "ready" line.
- Test users must exist; when they don't, the profile names the setup (ask the user before running it).
- Ask the user to start the external services the test needs and wait for confirmation; note it in the log.
- **Stop what you started at the end of the run** and say so in WORK_STEPS.
- If it doesn't start, read the log, report the cause and ask. Don't work around missing secrets.
- When the work lives in a separate worktree or a fresh clone, uncommitted local config is not there. Expect this and ask before the first start.

## API test harness

A project with API tests has one shared harness in the project folder (default `common-test-harness/`). The first time a project needs one, build it from `references/test-harness/` and record it in the profile (a gap). A harness built that way:
- logs in the test users (one alias per role, e.g. ADMIN, EDITOR, VIEWER, OUT) and caches tokens **outside the repo**;
- exposes `call(user, method, path, query=None, body=None, form=None, files=None)` → `(status, data)`; a rate-limit response is waited out and retried;
- appends every call to `<test-run>/logs/calls.jsonl` with test id, user alias, method, path, query, body, status, response code, duration, and **passwords, tokens and authorization headers masked** in requests and responses;
- has `set_test(id)` so each logged call belongs to a test, `parallel(fns)` for concurrency tests, `sql()` / `one()` for the local database, `check()` / `save()` for results, `save_state()` / `load_state()`, and `f(name)` for shared upload files.

A session's `<tests_dir>/test-run/sN.py` starts by finding the harness and pointing it at the session:

```python
HERE = os.path.dirname(os.path.abspath(__file__))
COMMON = HERE
while not os.path.isdir(os.path.join(COMMON, "common-test-harness")) and os.path.dirname(COMMON) != COMMON:
    COMMON = os.path.dirname(COMMON)
sys.path.insert(0, os.path.join(COMMON, "common-test-harness"))
import harness as h
h.use_session(HERE)
```

`sN.py` holds the session's own helpers: wrappers for the feature, and SQL helpers numbered like the blocks of the SQL log. Helpers from earlier sessions are copied in and adapted, never imported. Test scripts are `t1_<area>.py`, `t2_<area>.py`. Test ids are short and grouped by area: `L1…` (list), `S1…` (submit), `R1…` (regression), or `2.1, 2.2` matching the test plan sections.

A change to the harness affects every later session: record it in the harness README's change history and in the session's WORK_STEPS.

## Test data

- Prefer creating data **through the interface**, as a real user would. Give each run its own data, tagged with a run tag such as the time `143209`, so runs don't interfere and no reset is needed.
- Use SQL only for what the interface can't do (moving a timestamp back in time, simulating an external result, forcing a stuck state). With `sql_log: yes`, add each statement as a numbered block to `<tests_dir>/used-sqls/used-sqls.sql` (also the ones a shared helper runs, and the ones run by hand). Check which statements actually ran before listing them.
- Save ids of created data in the run's state file and describe the final run's data in `scenarios/SETUP.md`.
- **Reproducing before the plan** (Step 1): read-only queries are welcome; look column and field names up first, never guess. With `sql_log`, they go into the log too, false starts included.
- **Real data, only when a test must use it** (a real person's document that fails in production): no message may reach that person. Put the user's own test address (profile `Test notes`) on the test record, and point the mail settings to a host that doesn't exist, for that run (environment variables).
- **Files a test produces** (generated documents, exports, downloads): copy them into `<tests_dir>/test-run/output/` when they are produced, and name them in the test results. Files left in the application's storage or a temp folder get lost or overwritten.

## What to test

- The happy path, and **every field of the output** its consumers will use.
- Validation (each rejected input), access (no login / wrong user or tenant / invisible resource), and the documented error codes.
- **Inputs the way real clients send them**: upper and mixed case, non-ASCII letters, empty and whitespace-only values, plus the profile's `Test notes`.
- State rules and edge cases (deleted items, empty lists, limits, paging boundaries).
- Concurrency and idempotency where the code has locks or retries.
- **Consistency**: a new interface compared item by item with an existing one that shows the same data.
- **Regression** of the existing flows the change touches.
- A quick look at the service log for exceptions, and at the call log for server errors and unmasked secrets.

## When a test fails

1. **Suspect the test first**: wrong field name, truthiness (`1 == True`), URL building, timing. Fix it and re-run, and log it as a script error. Also check that a passing test passes for the right reason (assert the error code or text, not only the status).
2. If the product is wrong, record it as a **finding** with evidence (input, output, the code location if known):
   - **F1 … Fn**, each classified as *this work* (fix in this session, re-test, mark "fixed (step N)") / *pre-existing* / *out of scope* (propose a separate task, don't fix silently).
3. Keep earlier runs' logs when a run is repeated and state which run is final. Number service starts and test runs separately, and list in WORK_STEPS which file belongs to which attempt (`api_run1.log` = failed start, `calls_run2.jsonl` = test run 2 …). Without that list, the logs can't be told apart a week later.
4. Environment problems (rate limits, a missing service, missing config) are neither script errors nor product findings. Log them as environment issues, with the change made (for example the environment variable added).

## Test results (`assets/templates/TEST_RESULTS.md`)

- Header: run context (branch, what ran and where, environment variables, external services, test data reference, scripts).
- **Totals line**: `**Result: 43/43 pass.**`, or `26 pass · 0 fail (of 26)`, plus "service log: no exceptions; call log: no server errors".
- One results table per section: `| ID | Test | Expected | Observed | Result |`, with the ID linking to its scenario file and the result as ✅ / ❌ / ⏭ (skipped, with the reason).
- **Findings** table: `| ID | Severity / status | What | Evidence | Suggested fix |`.

## Scenario files (`assets/templates/scenario.md`)

One per test, generated by a script from the call log and the result records when there are many, so they never drift from the real run:
- section, what it tests, result;
- **evidence source**: where the observed value comes from: call log, command output, browser network tab, screenshot, database query, code reading, or simulation (SQL that forces a state). A reader must be able to tell a measured result from a reasoned one;
- preconditions (link to SETUP.md);
- steps; expected; observed (the raw value the assertion checked);
- **calls**: method, path, user, query/body, status, response code, duration, and the response (long arrays shortened).

`scenarios/README.md` is the index table: `| ID | Section | Test | Result |`.

## Browser checks

When a UI must be checked, drive it in the browser with the test users, save screenshots under `scenarios/screenshots/` (`sNN-<step>-<what>.jpg`), and put each step's request / response under the step, taken from the browser's network tab, naming that as the evidence source. A UI problem not caused by this work is a finding for whoever owns the UI (an item in the to-do part of the matching handoff doc, see `deliverables.md`).

## Checks for non-code work

The Test phase of a document or research session is a check against the sources:
- list each claim (fact, number, limit, quote, recommendation) and the source it rests on;
- check it, and record the result per claim in the test results file: ✅ matches / ❌ wrong (with the fix) / ⏭ not checkable (with the reason);
- label each item as measured (checked in the source) or reasoned (follows from other facts);
- findings use the same F-numbers and classes as code tests.
