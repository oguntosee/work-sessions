# {Feature name} — technical

Last updated: session {N}. Business rules: [{feature}.md](../{feature}.md).

<!-- Language: the profile's `Languages` for technical docs (core default English). Names from the code (classes, methods,
     settings, log texts) are allowed; no code is copied. Diagrams in Mermaid. Leave out sections the feature doesn't have,
     and name the business rules (RULE-n) each section implements. -->

## Overview
{What the feature does technically, in 3–5 lines; the main parts and how they connect.}

```mermaid
flowchart LR
  {Client} --> {Entry point} --> {Service} --> {Store}
```

## Data and statuses
| Object / table | Key fields | Statuses and transitions | Rules |
|---|---|---|---|
| {…} | {…} | {A → B (who / when)} | {RULE-n} |

## Interfaces and the code path behind them
- `{METHOD} {route}` / `{command}` → {entry point} → {handler} → {data access}. Rules: {RULE-n}.

## How work enters the feature
{Requests, uploads, events, schedules: what creates the work and in which status it starts.}

## Background workers
### {Worker name}
- Schedule and settings: {interval, batch size, retries; where they are set}.
- Reads / writes: {…}.
- One cycle: {numbered steps}; how a cycle ends: {…}.
- Logs: {the lines it writes and their level}.

## Failure handling
| Step | Per item or shared | Spends an attempt? | Log level and text | What the next run does |
|---|---|---|---|---|
| {…} | {…} | {yes / no} | {…} | {…} |

## Admin actions
{Actions that touch the workers or the data by hand (reset, retry, cancel), and what each changes.}

## Settings
| Setting | Default | What it changes |
|---|---|---|
| `{name}` | {…} | {…} |

## How it is tested
{Unit tests, API tests, worker tests (pattern, if used); what is not covered by a test and is checked by reading the code.}

## Change history
- Session {N} — {what changed}.
