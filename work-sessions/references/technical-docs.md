# Technical docs: how each feature is built

Kept when the switch `technical_docs` is on (core default: yes; profile header, else the account config). They apply to code work; a non-code project switches them off. Language from the profile's `Languages` (core default English); folder and extra sections from its `Feature docs` (core default `<sessions_dir>/feature-docs/technical/`).

## Why a separate doc

The feature doc holds the **business rules**, for everyone. The technical doc holds **how the feature is built**, for developers and for Claude before a change. They are kept apart because the readers differ, they change at different rates, and the technical doc uses the words of the code (step names, settings, log texts), which the business doc avoids.

It is Claude's current technical picture of a feature: read before changing it, kept up to date after, so no session has to rebuild that picture from the code.

## Location and index

```
<sessions_dir>/feature-docs/
  README.md                  business-rule docs index
  invoice-batch.md           business rules; one line under the title links to technical/invoice-batch.md
  technical/
    README.md                technical docs index: feature, file, business-rule doc, code areas, last update
    invoice-batch.md
```

`scripts/new_session.py` creates `technical/README.md` when the switch is on and it is missing.

## Content (`assets/templates/technical-doc.md`)

Only what applies to the feature:
- overview, with a Mermaid diagram of the main parts;
- data and statuses (objects or tables, key fields, transitions);
- interfaces and the code path behind each one;
- how work enters the feature;
- each background worker: schedule, settings, what it reads and writes, how one cycle runs and ends, its log lines;
- failure handling per step: per item or shared step, whether the item spends an attempt, log level and text, what the next run does;
- admin actions that touch the workers or the data;
- settings, log rows, how the feature is tested (and what is only checked by reading the code);
- change history.

Rules:
- Class, method and setting names are allowed; **no code is copied**.
- Each section names the business rules it implements (`RULE-n`), so the two docs can be read together.
- The header carries `Last updated: session N`.

## When to read, write and update

- **Before anything** (SKILL.md): a session that changes a feature's code reads its technical doc after the feature doc.
- **Document phase**: update it in the same step as the feature doc: the sections the session changed, the header, a change-history line. A feature with no technical doc yet gets one, built from the code and the session's findings; tell the user it is a first version.
- A session that explains the current behaviour before a decision (`references/plan-and-decisions.md`, "When the user doesn't follow the options") can use that explanation as the base of the doc.
- When the docs are sent to a team workspace (profile `Team workspace`), the technical doc goes with the feature doc.
