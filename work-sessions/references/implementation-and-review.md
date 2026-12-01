# IMPLEMENTATION.md and REVIEW.md

Both are written per session, in the session's `feature/` folder (next to the plan and WORK_STEPS), in the profile's language for work documents (core default English). For small work the user may agree to keep them as `## Implementation` and `## Review` sections in WORK_STEPS.md. The content rules are the same, only shorter.

## IMPLEMENTATION.md: why the work is where it is

The diff shows *what* changed. This file explains *why* each piece is where it is, for the colleague who reviews the work and for whoever debugs it months later. For code, write it after the code builds and the unit tests pass; update it when review fixes change the work.

### Structure (`assets/templates/IMPLEMENTATION.md`)

1. **Summary**: one paragraph: what the change does; for code the branch, base commit, schema or migration change yes/no, files touched per layer (counts, layers as in the profile's `Stack`).
2. **Precedent**: the existing work it mirrors, and where it deliberately differs.
3. **Flow per interface** (*code*): one line per hop, so the reader can follow a request, command or event:
   ```
   POST batches/{batchId}/request-items/submit
   BatchController.SubmitItems → SubmitBatchItemsHandler
     → actor check → batch visibility (404) → repository.GetRequestIdsByItemIds (404 if any id is foreign)
     → transaction, row lock per request in id order → BatchRequest.SubmitItems(ids) → history entry per request
   ```
4. **Changes per layer** (or per part, for non-code work): a table or bullets per file: *what* was added or changed and **why it is there**. Examples of good "why" lines:
   - "`SubmitItems` is on the `BatchRequest` aggregate, not in the handler, because the Uploaded → Pending rule belongs to the domain; the handler only coordinates."
   - "The visibility lookup moved to a shared query because the request detail and the new batch list both need it; behaviour unchanged."
   - "The validator limits `itemIds` to 100 = the list page size, so a client can submit one full page."
   - "Locks are taken in id order so two overlapping submits can't deadlock."
   - Non-code: "The limits table sits in §2, before the examples, because support staff look it up first."
5. **Persistence / migration** (*code*): tables and columns, indexes, whether existing rows are affected, how to apply and how to roll back.
6. **Deliberately not changed**: things a reader might expect to change but that stayed the same, with the reason ("the worker and the stuck-item reset are unchanged: they only see Pending items").
7. **Tests**: unit test classes and what they cover; a link to the test results for the other tests.
8. **Decisions → code → proof**: one row per agreed decision of the plan: the decision, where it is implemented (file or section), and what proves it (a test ID, a check, or "code reading: …" when no test covers it). The user reads this before the commit, so it must let them check each decision at a glance. Small work keeps the same table in the WORK_STEPS Implementation section.

Keep it at the level of reasons and structure. Don't paste code or text, and don't list every line; the diff already does that.

## REVIEW.md: a review that leaves a record

A review without a record can't be told apart from no review at all. REVIEW.md shows what was checked, what was found, what was decided and how it was proven fixed. Review the **whole change** (*code:* the branch diff against the base) after the first test run, so fixes can be re-tested in the same session. **No code diff** (a change to documents only): the things to review are the handoff and doc edits, which are written in the Document and Deliver phases. Draft them first, review the drafts with the non-code checklist, then finalise them. Fixes change the work, so rebuild, re-run the **full** suite (not only the new test) and regenerate the test results; the final totals are from that last run.

### Structure (`assets/templates/REVIEW.md`)

1. **Scope**: what was reviewed; *code:* branch, base commit, the diff (`git diff <base>...HEAD`, file count); date.
2. **Checklist**: every item gets an outcome. Either "R<n>" (issue found) or "OK", with a one-line reason. The "OK" lines matter as much as the findings: they show what was considered, so the user's own reading can focus on the rest. An item that doesn't apply gets "n/a" with the reason. The profile's `Extra review items` are added at the end of the list; they never replace an item.

   **Core checklist for code:**

   | Area | What to look for |
   |---|---|
   | Concurrency | two requests at once on the same row or aggregate: lost updates, the optimistic concurrency check → conflict, limits exceeded under parallel calls |
   | Idempotency | client retries / double clicks: duplicate rows, duplicate side effects (mails, history entries) |
   | Transactions & locks | everything that must be atomic is in one transaction; lock order (deadlocks); no external call inside a held lock |
   | Validation | every input bounded (lengths, list sizes, ranges, enum values, empty ids); validator and domain agree; **the validator and the code that uses the value treat empty / whitespace / mixed-case input the same way** (a value the validator skips must still get the documented default) |
   | Text & culture | case changes, comparisons, sorting and search on user input follow explicit rules (invariant or ordinal where the server's culture could change the result); the profile adds what this stack and language need |
   | Permissions & visibility | role and ownership checks; the not-found vs forbidden policy kept; other users' or tenants' data never leaks (lists, counts, includes) |
   | Error codes | specific codes instead of generic ones; consistent with existing codes; documented |
   | Background work | interrupted or stuck jobs recover; retries bounded; workers only pick what they should |
   | Performance | N+1 queries, missing index for new filters, unbounded queries, paging |
   | Data migration | existing data, nullability, defaults, long locks on big tables, rollback |
   | Secrets & logging | no passwords, tokens or personal data in logs or responses |
   | Backward compatibility | existing clients and interfaces unchanged, or the change is in the handoff |
   | Consistency with precedent | naming, folders, response shape, history entry types match the existing pattern |
   | Tests | each new rule has a test; tests assert error codes, not only statuses |

   **Core checklist for non-code work:**

   | Area | What to look for |
   |---|---|
   | Accuracy | every fact traced to its source; numbers, names and limits match the source |
   | Completeness | everything the plan promised is there; open points are marked as open |
   | Audience | the reader can act on it without asking; no internal jargon or internal state for an outside reader |
   | Consistency | agrees with the feature docs and earlier documents, or the difference is a decision |
   | Secrets & personal data | none in the text, examples or screenshots |
   | Links and references | every link works and points where it says; nothing points into session files when the doc is sent alone |

3. **Findings**: one row per issue:

   | ID | Severity | Location | Problem | Decision | Fix | Proof |
   |---|---|---|---|---|---|---|
   | R1 | High | `AddItemHandler` | the expected file count can be exceeded by parallel uploads | Fix now (user) | row lock on the request | API test 13.2 (parallel uploads) |

   - IDs use **R** so review findings stay apart from test findings (F).
   - The decision is the user's for anything beyond a clear bug: *fix now* / *accept (with reason)* / *separate task*.
   - "Proof" is the test or check that fails without the fix and passes with it, or "n/a" with the reason. Say whether the test was actually run before the fix. If it wasn't, write "not run before the fix; the failure follows from the code", so nobody reads a reasoned claim as a measured one.
4. **Sign-off**: when the user has read the change: "Read by the user (<date>): approved", or the changes they asked for (which then become R-items).

Log in WORK_STEPS that the review ran, how many R-items it found and how they were resolved, with a link.

### When review work grows into new work

When findings or the user's questions grow into behaviour that differs from what this session set out to change (a fix of the pick order turns into a new failure-handling design), don't widen the session. Propose to the user:
1. finish and commit the current work as it is (its R-item gets the decision *separate task*);
2. do the new work as its own task, in a **new session** with its own plan, which names where it came from in one line (no links into this session's files).

One change per commit and per pull request stays reviewable, and each session folder tells one story.
