# {Topic} — Implementation

## Summary
{What the change does.}
Code: branch `{branch}` from `{base}` ({commit}), not committed. Schema / migration: {yes — name / no}.
Files per layer (layers as in the profile's `Stack`): {layer} {n} · {layer} {n} · Tests {n}.
Non-code: {documents written, where they are}.

## Precedent
Mirrors {existing work}. Differs in: {…, and why}.

## Flow
<!-- Code: one line per hop for each new or changed interface. Non-code: leave out. -->
```
{METHOD} {route}
{Entry point} → {Handler}
  → {check} → {data access} → {domain method} → {side effect}
```

## Changes per layer (or per part)
| Layer / part | File / section | What | Why it is here |
|---|---|---|---|
| {…} | `{…}` | {…} | {rule it enforces / who uses it} |

## Persistence / migration
{Code: tables, columns, indexes; effect on existing rows; apply / roll back. Otherwise: "None".}

## Deliberately not changed
- {…} — {reason}

## Tests
- Unit: `{TestClass}` ({n}) — {what it covers}.
- Other tests or checks: see the test results file.

## Decisions → code → proof
| Decision | Where it is implemented | Proof |
|---|---|---|
| D{n}: {short} | `{file / section}` | {test ID or check / "code reading: …"} |
