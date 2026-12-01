# Feature docs: living rules

Kept when the profile header says `feature_docs: yes` (core default). Language, rule prefix and extra sections come from the profile's `Feature docs` and `Languages` (core default: English, prefix `RULE-`).

## Why they exist and why they are not per session

A feature's rules are built up over several sessions: a first build, a fix, a new filter, a limit that changed. Session folders record *what happened*; the feature doc records *what is true now*. It is the first thing to read before changing a feature, and it is updated at the end of every session that changed one.

Readers are product, QA, managers, new team members and future Claude sessions, so the docs are written **at business level**: what the system (or the documented process) does and allows, not how the code or the material is organised.

For non-code projects a "feature" is whatever has rules that outlive a session: a process, a policy, a product area a set of documents describes. Its doc holds the agreed facts and rules the documents must follow.

## Location and index

```
<sessions_dir>/
  feature-docs/
    README.md                 index: one row per feature
    invoice-batch.md
    invoice-sharing.md
    ...
```

`feature-docs/README.md` is how a session finds the right doc, so it carries the matching hints:

```markdown
# Feature docs

| Feature | File | Keywords | Interfaces | Code or document areas | Last update |
|---|---|---|---|---|---|
| Invoice batch | [invoice-batch.md](invoice-batch.md) | batch, bulk upload, submit for approval, files | `batches/*`, `batches/requests/*` | `Batch*`, `BatchRequest*` | Session 6 |
```

- **Keywords**: the words people use for the feature (in every language the project's users use), including UI terms.
- **Interfaces**: route prefixes, commands, pages. **Code or document areas**: class / folder prefixes, document names. A task that names a route, a class or a document can then be matched even if nobody names the feature.
- **Last update**: the session that last changed the doc.

**Existing docs from an earlier way of working** keep their language, layout and rule prefix; the profile records them (`Feature docs`, `Languages`), and new docs follow the same. Migrate them only when the user asks, as a session of its own.

### Finding the doc at the start of a session

Match the request (its words, any interface, class, table or document it mentions, and the material you are about to read) against the index. If one or more features match, read their docs before exploring. If you are unsure whether a feature matches, read it; it's cheap. If nothing matches, note "no feature doc yet" in Step 1; the Document phase creates one.

## Structure of a feature doc (`assets/templates/feature-doc.md`)

Section names below are the core default (English); the profile's language applies to headings and text.

1. **Purpose**: what the feature is for, in two or three sentences.
2. **Actors and permissions**: who can do what (roles, ownership, granted access), in plain words.
3. **Concepts and states**: the main objects and their states, and the allowed transitions (a small table or list: Uploaded → Pending → Processing → Created / Failed / Duplicate …).
4. **Business rules**: numbered rules, one sentence each, with the evidence:

   | # | Rule | Test | Session |
   |---|---|---|---|
   | RULE-7 | Uploaded files are not processed until a user submits them. | S4/1.5, S6/S3 | 4 |
   | RULE-8 | At most 100 files can be submitted in one call. | S6/S9 | 6 |

   - Rule numbers are never reused. A removed rule stays in the table, struck through, with the session that removed it, so old references still resolve.
   - "Test" points to the test or check IDs that prove the rule, prefixed with the session (`S6/L13` = session 6, test L13). A rule without one is marked "no test", which makes the gaps visible.
5. **Validations**: field-level validations: field, rule, error code. Business wording, with the code only as a reference.
6. **Limits**: file sizes, counts, page sizes, rate limits, validity periods.
7. **Side effects**: notifications, history entries, background processing.
8. **Known issues and open points**: one short line per item that was accepted as a known limit or moved to the backlog, with the session and the item ID (`Session 7, R1: …`, `Session 7, F3: …`, `Session 7, backlog: …`); open legal or product questions too. The session's own files keep the full record; the feature doc is where the next person looks before changing the feature, so an accepted risk that lives only in a closed session is lost.
9. **Change history**: one line per session: `Session 6 — batch-level file list and bulk submit; RULE-8, RULE-9 added.`

## Updating it (Document phase)

- Change only what the session changed, and keep the rest as it is. When a rule changes, rewrite it and add the change to the history; when a decision (D-n) changed a rule, mention the decision.
- Every new or changed rule gets a test or check reference from this session. A rule that is only checked by reading the code says so in its test column, and the gap gets a known-issues line.
- **Known issues**: go through REVIEW.md (or the Review section), the test findings and the backlog notes this session wrote. Each item accepted or moved to the backlog, minor review findings included, gets its line in "Known issues and open points".
- When technical docs are kept, update the feature's technical doc in the same step (`references/technical-docs.md`); the feature doc's line under its title links to it.
- If the session found that the work contradicts a documented rule, the doc doesn't silently follow the work. Record it as a finding, and update the doc only after the user decides which one is right.
- Update the README index (keywords, interfaces, areas, last update).
- Note in WORK_STEPS which rules were added, changed or removed.

## Existing features without a doc

When a session touches a feature that has no doc yet, create one from what the code, the documents and earlier sessions show. Mark rules that were read from the source but not tested or checked in this session as "no test", and tell the user that the doc is a first version built from the source.
