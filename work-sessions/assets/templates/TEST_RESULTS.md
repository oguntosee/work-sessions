# {Topic} — Test results

- Run: {DATE}; code: branch `{branch}` (not committed), {what ran and where} ({environment variables}), external services: {…}. Non-code: {documents and sources checked}.
- Test data: [scenarios/SETUP.md](scenarios/SETUP.md). Scripts: `test-run/{…}`.
- Each test has its own file in [`scenarios/`](scenarios/README.md).
- **Result: {x}/{y} pass.** Service log: {no exceptions}; call log: {no server errors}.
- Phases (when there was more than one): | Phase | External service | Result | — e.g. | 1 | stub | 85/85 | · | 2 | real, through the fault proxy | 85/85 |; cost of the real-service run: [COST_ESTIMATE.md](COST_ESTIMATE.md).
- Attempts: {when a scenario needed several runs, why each total changed (e.g. 84/85 → 85/85: test script fixed, F3)}.

## Results

| ID | Section | Test | Expected | Observed | Result |
|---|---|---|---|---|---|
| [L1](scenarios/L1.md) | {List} | {what it checks} | {status + code / value} | `{raw observed}` | ✅ |

## Findings

| ID | Class | Severity / status | What | Evidence | Suggested fix |
|---|---|---|---|---|---|
| F1 | {product / test script} | {Medium — fixed (step N) / pre-existing / out of scope} | {…} | {input → output, location} | {…} |
