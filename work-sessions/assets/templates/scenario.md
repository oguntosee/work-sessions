# {ID} — {test title}

**Section:** {section}  
**What it tests:** {one sentence}  
**Result:** {✅ PASS | ❌ FAIL | ⏭ SKIPPED (reason)}  
**Evidence:** {call log | command output | browser network | screenshot | database query | code reading | source check | simulation (SQL)}

## Preconditions
{Data and users, link to [SETUP](SETUP.md).}

## Steps
1. `{METHOD} {path}?{query}` as {USER} (or the command run, or the source checked).

## Expected
{status + code, the values that matter}

## Observed
```
{raw value the assertion checked}
```

## Calls ({n}, from the run's call log)

### 1. `{METHOD} {path}` — user **{USER}** query `{…}`
Response: **{status}** `{CODE}` ({ms} ms)
```json
{response, long arrays shortened}
```
