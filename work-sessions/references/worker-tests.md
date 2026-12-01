# Test pattern for background work (switch `worker_tests`)

An optional pattern, used only when the switch `worker_tests` is on (core default: off; profile header, else the account config). It proves how a background worker handles failures through its real code paths, without test switches in the product.

The project's concrete fault statements (which triggers, which tables, how they are removed) are in the profile's `Test notes`.

## The setup

- **Run the real worker** against the local database, started the way the profile's `Run and test` says.
- **Stub the external service** the worker calls (an AI service, a payment provider, a mail host) with a small local server that answers like the real one and can be told to be slow, fail or answer badly.
- **Force failures with test-only database changes**, never with hooks in product code:
  - a trigger that fails on the Nth call (counted by a sequence), to break one step at a chosen point;
  - a renamed table, to break a whole step.
- **Every fault is removed after its scenario**, and the removal is checked before the next one starts. With `sql_log: yes`, each statement is a block in the SQL log.

The test plan lists the faults per scenario, the expected behaviour (per item or shared, attempt spent or not, log level and text, what the next run does), and how each fault is removed.

## Lessons that hold for this pattern

- Inject faults only **after the service has finished starting** (wait for its ready line); start-up work (seeding, migrations) fails otherwise.
- **Narrow log checks to the worker under test**: other workers may hit the same broken table and log errors of their own.
- Make the stub log a **"waiting" line when a slow call arrives**, not only after it answers, so a timeout can be told apart from a call that never came.
- A run that was stopped and its later summary line count as **one** run.

## Results

- Scenario files are generated from the run data (call log, worker log, database state), as in `references/testing.md`.
- Each finding is classed **test script** or **product**.
- When a scenario needed several attempts, the test results keep the history (why 84/85 became 85/85), not only the final number.
