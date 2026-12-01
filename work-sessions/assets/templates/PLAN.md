# {Topic} — Plan (v0.1)

Status: draft, waiting for decisions D1–D{n}. Session: `{session folder}`. Kind: {feature | fix} · {code | non-code}.

## 1. Description
{Feature: keep the first block. Fix: keep the second block.}

- **What will happen:** {what the work adds or produces, in a few lines}
- **Problem / need it solves:** {why the user wants it; who needs it}
- **Not in scope:** {what this work deliberately does not do}

- **Current behaviour:** {what goes wrong, where it shows: interface, page, document; an example}
- **Expected behaviour:** {what it should do instead}
- **Cause:** {file / function, or the source that is wrong, and why}
- **Fix or feature:** {fix, because … nothing new is added | borderline, because …}
- **Not in scope:** {related things deliberately left as they are}

## 2. What already exists (reuse)
- {Closest precedent: files, documents, interfaces. Per part when useful (behaviour / deliverable), or "none close; nearest is X, for Y".}
- {Repos this work changes (profile `Repos`), when the project has more than one.}
- {Rules, conventions or services the work must respect.}

## 3. Design
<!-- The design sections the profile's `Design sections` names. Core default for an API backend: 3.1 Entities and 3.2 Endpoints below.
     Other work: the sections the first plan proposes (CLI commands, screens, pipeline steps, a document outline with the source for each part). Delete what doesn't apply. -->

### 3.1 Entities
{One subsection per new entity. A changed entity lists only the added / changed parts. No entity change → "None".}

#### {EntityName} (new | changed)
{One line: what a record represents.}

| Property | Type | Nullable | Notes |
|---|---|---|---|
| Id | {id type} | no | |
| {Name} | {string(200)} | {no} | {default, enum values, foreign key → …} |

**Domain methods**
| Method | Parameters | What it does / enforces |
|---|---|---|
| `Create(...)` | {…} | {invariants, initial state} |
| `{Rename}(...)` | {…} | {rule, error raised} |

**Storage**
- Table: `{table}`
- Indexes: {columns, unique, filter}
- Relations: {foreign key → …, delete behaviour}
- Constraints: {max lengths, required fields, filters}

### 3.2 Endpoints
{One subsection per new or changed endpoint.}

#### {Action in a few words}
- **Action:** {what the caller does}
- **Route:** `{METHOD} {route}`
- **Who may call it:** {roles / permissions}

**Request**
| Field | Type | Required | Notes |
|---|---|---|---|
| {name} | {string} | {yes} | {max length, format, where it comes from (route / query / body)} |

**Response** `{200 OK}`
| Field | Type | Notes |
|---|---|---|
| {id} | {id type} | |

**Errors**
| Status | Code | When |
|---|---|---|
| 404 | `{…_NOT_FOUND}` | {…} |

**Flow**
1. {Load X by id; not found → 404 `…`}
2. {Check the caller's permission on X; no access → 403}
3. {Validate …; conflict → 409 `…`}
4. {Call `Entity.Method(...)`, write history entry, save}
5. {Return …}

## 4. Side effects / consistency
{Transactions, locks, history entries, notifications, background work; for a document, who else relies on it.}

## 5. Decisions
| # | Question | Options / recommendation | Decision |
|---|---|---|---|
| D1 | {…} | {(a) … (recommended, because …) / (b) …} | open |

Decisions made by Claude (reported to the user, easy to change):
- {…}

## 6. Open points (non-technical)

Out of scope, written as backlog notes: {[title](link to the note) — or "None"}

## 7. Work breakdown (after the plan is agreed)
1. {…}
