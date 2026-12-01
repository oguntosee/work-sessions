# Plans and numbered decisions

## When to write a plan

**Every piece of work, fix or feature, code or non-code, whatever its size** gets a `feature/<TOPIC>_PLAN.md` in the session folder before any change (core rule 3). `<TOPIC>` is the session topic in upper snake case (`SHARE_LINK_CLOSED_EXPIRY_PLAN.md`).

The fix-or-feature test (core rule 5) decides *who may start the work* (Claude's own findings may only fix). It never decides whether there is a plan. Being small or being blocked (a service down, missing config, a source not reachable) is no reason to skip the plan or to write it afterwards either: a plan written after the change only describes what was done, and the user never got to decide.

WORK_STEPS Step 1 keeps the request and the exploration and links to the plan; the decision table lives in the plan only.

The plan is the step before the change: the user reads it, the decisions are agreed, and only then does the branch get created and the Build phase start. A plan change agreed later (during Build or Test) is written into the plan first, then into the work.

## Structure (`assets/templates/PLAN.md`)

1. **Description**:
   - for a feature: what will happen, which problem or need it solves (and for whom), and what is not in scope;
   - for a fix: the current (wrong) behaviour with where it shows (interface, page, document), the expected behaviour, the cause (file / function, or the source that is wrong), the fix-or-feature classification with its reason, and what is not in scope.
2. **What already exists (reuse)**: the closest precedent and the pieces to reuse, with file or document names. The precedent may be named per part (behaviour, deliverable), or "none close; nearest is X, for Y". Read the material before writing this section; a plan that ignores an existing pattern produces inconsistent work.
3. **Design sections**: the ones the profile's `Design sections` names. Core default for an API backend: **Entities** and **Endpoints** (below). For other work the first plan proposes its design sections and they are added to the profile as a gap (CLI: commands with arguments, output and exit codes; UI: screens with states and actions; data pipeline: steps with inputs, outputs and failure handling; a document: its outline with the source for each part).
4. **Side effects / consistency**: transactions, locks, history logs, notifications, background work; for a document, who else relies on it.
5. **Decisions**: the numbered table (below).
6. **Open points**: non-technical or external items (legal, privacy, product questions) that don't block the work but must not be forgotten.
7. **Work breakdown**: the steps, in order, after the plan is agreed.

### Default design sections for an API backend

- **Entities**: one subsection per new entity, and per existing entity that changes (only the changed parts):
  - **Properties**: name, type (with length for strings), nullable, notes (default, enum values, foreign key).
  - **Domain methods**: name, parameters, and the rule each one enforces (with the error it raises).
  - **Storage**: table name, indexes (columns, unique, filter), relations and delete behaviour, constraints.
  No entity change → write "None".
- **Endpoints**: one subsection per new or changed endpoint:
  - **Action**: what the caller does, plus method and route.
  - **Who may call it**: roles and permissions.
  - **Request** and **Response**: every field with its type (and required / notes); route and query parameters too.
  - **Errors**: status, code, when.
  - **Flow**: short numbered steps (load, permission check, validation, domain call, history / notification, save, return), with the error at each step that can fail. Full sentences are not needed; the flow just has to be easy to follow.

A fix whose only deliverable is a handoff (nothing changes on this side): design sections say "None" / "None changed", and the handoff's to-do section carries the fix.

Small work keeps the same sections but shorter: one changed entity with one new property, one changed endpoint with its new field and a two-line flow. A fix often has "Entities: None" and lists only the changed values and the step of the flow that changes.

Fill in types, roles and facts from the source (existing types in the code, the existing permission checks, the precedent; for a document, the source it is based on), not from guesses. Where the source doesn't settle it, make it a decision.

## Decision table

```markdown
| # | Question | Options / recommendation | Decision |
|---|---|---|---|
| D1 | Who may share? | Owner only (recommended) / also users with granted access | **Agreed:** owner only; role ≥ editor |
| D5 | Token validity | 7 days (the user invitation uses 3) | **Agreed:** 7 days |
| D9 | Edit e-mail while a share link is pending | (a) revoke the link (b) block the edit | **Agreed (user proposal):** block while the link is valid → 409 `…_LOCKED` |
```

- Each decision is one question with concrete options and a recommendation with its reason. The user should be able to answer "D3: b" in one line.
- Record the answer faithfully, mark user proposals as such, and note any clarification ("Clarified in the plan: …").
- A decision that changes later is revised in place ("**D9 revised**: …") and logged in WORK_STEPS.
- A fix found during the work that stays inside an agreed decision is logged in WORK_STEPS without a plan version bump; a changed decision bumps the version.
- Small choices Claude makes go in a separate list under the table: "Decisions made by Claude (reported to the user, easy to change)".

### When the user doesn't follow the options

When the user can't follow a decision's options, or puts decisions on hold, stop deciding. First explain how things work **today**, step by step:
- a concrete example run ("five items are waiting: what happens on each run until all are done or failed");
- real example answers for the failure cases (taken from the source, a log or a test, not invented);
- the list of checks each side does (caller, service, worker, database).

Write the explanation into the session (a plan section or a WORK_STEPS step), then return to the decisions. It often becomes the base of the feature's technical doc (`references/technical-docs.md`).

## Out of scope: backlog notes

When planning finds something real but out of scope, say so and, on the user's OK, write a **backlog note** (`assets/templates/backlog-note.md`): the problem, the idea, what it would touch (components, features), and whether it spans more than one repository or service. Link it from the plan's open points.

**A session that started from a backlog note** updates it at the close: status, a one-line outcome, what closes it, and its links; or removes it when the work is done.

A backlog note is meant for use outside the session, so it has no default place: it goes where the profile's `Layout` says; without a rule there, ask the user and offer to add the answer to the profile. When the project sends docs to a team workspace (profile `Team workspace`), the note is written locally first and reaches the team backlog when it is shared (`references/deliverables.md`).

## Size check

Bigger work always gets separate IMPLEMENTATION.md and REVIEW.md, without asking. When the work looks small (one area, a few files), ask whether they may be sections in WORK_STEPS instead, unless the profile's `Documents` settles it. Ask it as its own short line after the decision table, never inside it; an unanswered size check is "taken as recommended", recorded in Step 1.

## Versioning

The title carries the version: `# <Topic> — Plan (v0.2)`. Bump it whenever an agreed change goes in, and add the agreement date to the section that changed (`### 4.2 Rename item (agreed v0.6, 2026-10-13)`). The plan then shows how the design evolved without a separate change log.

## Test plan (bigger work)

`tests/<TOPIC>_TEST_PLAN.md`, written before the first run:
- **§0 Setup**: environment (what runs, test-only environment variables, external services), test users, test data (created through the interface where possible, ids saved in the run's state file), useful SQL.
- **One section per interface or rule**, with numbered cases (2.1, 2.2 …), each giving the action and the expected result (for an API: status and error code).
- **Concurrency, failure injection** (for example a broken mail host via an environment variable) and **regression** of existing flows the change touches.
- **Results** at the end, linking to the test results file.

For non-code work the test plan is a check plan: which claims are checked against which source, and who reviews the result.
