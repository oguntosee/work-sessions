# Writing WORK_STEPS.md

## Purpose

The log lets anyone (the user next week, a colleague, a new Claude session) understand in two minutes what happened, why, and where things stand. It is also the source for the index row, the manager report and the commit message.

## Rules

- **Write as you go.** Add a step when a phase ends or something notable happens, not in one go at the end of the session. If a conversation is cut off, the log is still correct up to that point.
- **Heading per step:** `## Step N — <short title> (<YYYY-MM-DD>)`. The date goes on the first step of each day, at least.
- **Bullets, dense and concrete.** Name files, interfaces (routes, commands, pages), error codes, commits, branch names, sources and numbers. Avoid vague lines like "implemented the feature", "tests pass" or "wrote the doc".
- **Say why.** Decisions carry their reason, and user decisions are marked as such ("User decision: …").
- **Record false starts.** A failed start and its cause, a test that failed because of the script, a source that turned out to be outdated, a wrong assumption that was corrected. These lines save the most time later.
- **State what is NOT done.** "not committed", "migration applied locally only", "legal review still open", "section 3 not checked against the source yet".
- **Record profile changes.** When the session adds or changes something in `work-profile.md` (a gap filled, a default changed), say what and why.
- **Link, don't copy.** Point to the test results, the plan or a scenario instead of pasting their content.
- Language: the profile's `Languages` (core default English).
- **Step 1 records the settings in force**: the switches as `new_session.py` printed them, and one line with the language of each document type, read from the profile. No language question per session: the profile settles languages once per project.

## Typical steps

Code work:
1. Request / question and decisions
2. Branch
3. Implementation (not committed)
4. Test run(s)
5. Review fixes (if any)
6. Feature doc, handoff docs and commit message
7. Follow-ups (the user commits or merges, a later question on the same topic)

Non-code work:
1. Request and decisions
2. Sources read
3. Draft
4. Check against the sources
5. Review fixes (if any)
6. Delivery (where the document went, who it is for)

Small sessions may use a numbered list instead of `## Step` headings.

## Example (code work, shortened)

```markdown
# Session 6 — Batch-wide uploaded file list + batch-level submit (work steps)

## Step 1 — Request and decisions (2026-10-14)
- User note: "It would help to have one screen listing all uploads of a batch."
  Since session 4, uploaded items wait for an explicit submit, so the user needs one place to see a batch's files uploaded on different days.
- Before this session a batch's files were visible only per request: `GET batches/requests?batchId=` and `GET batches/requests/{id}`.
- Decisions (user): backend only, the frontend gets a handoff doc; filters: status (multiple), file name search, upload date range, uploaded by;
  new batch-level submit endpoint (the per-request one rejects items of other requests with 404).
- Decisions made by Claude (reported to the user, easy to change): `batchId` in the submit route; `itemIds` required; at most 100 ids per call (= page size).
- Precedent: the invoice list endpoint (same filters and paging).

## Step 2 — Branch
- Base branch clean and up to date with its remote → `feat/batch-request-items`. Base commit `3f2a9c1`.

## Step 3 — Implementation (2026-10-14, not committed)
- `GET batches/{batchId}/request-items?page&limit&statuses&search&uploadedFrom&uploadedTo&uploadedById`
  - Query handler, request, response and validator next to the other request queries. Batch must be visible (else 404).
  - Search the same way as the invoice list (case-insensitive, wildcards escaped).
- `POST batches/{batchId}/request-items/submit`: one transaction, a row lock per touched request in id order (no deadlock).
- No schema change. Build 0 errors; 47/47 unit tests pass.

## Step 4 — API test run (2026-10-14)
- First start failed: the local database password was wrong → user corrected it.
- Run 1 and run 2 failures were all script errors (a record field name; `?` doubled in the URL for repeated `statuses`,
  which also made L13 pass for the wrong reason → L13 now also checks the error text).
- User started the document parser → run 3: t1 35/35, t2 C1–C2 pass. Details: `TEST_RESULTS.md`.
- Finding F1 (pre-existing, out of scope): file names with non-ASCII letters end Failed in the document parser → proposed as a separate task.
- Service stopped after the run.

## Step 5 — Feature doc, handoff and commit message (2026-10-14)
- Feature doc `batch-uploads.md`: RULE-7 (batch-level submit) added, proved by S6/L13–L15.
- Handoff doc `batch-request-items-frontend.md` (interface facts only).
- `COMMIT_MESSAGE.txt` (user commits; leave out the local settings file with the database password).
```

## Example (non-code work, shortened)

```markdown
# Session 3 — Release notes for version 2.4 (work steps)

## Step 1 — Request and decisions (2026-11-02)
- User: "Write the 2.4 release notes for customers."
- Decisions (user): customer-facing, no internal ticket numbers; one section per area. Claude: order areas by size of change (reported).

## Step 2 — Sources read
- Merged changes since tag `v2.3.0` (42 entries), the feature docs of the three areas touched.

## Step 3 — Draft
- `RELEASE_NOTES_2.4.md`: 3 areas, 11 items. Two entries left out as internal-only (listed in the plan).

## Step 4 — Check against the sources
- Each item traced to its change and feature-doc rule: 11/11 checked. One wording fix: the export limit is 10 000 rows, not 1 000 (RULE-4).
- Not done: screenshots for the new filter (the user will add them).
```
