# {Topic} — {Audience}

{Scope: what this document covers, what did not change.}

<!-- This file is sent alone to {audience}; their reader (often their own Claude) finishes the work from it alone. So it is complete enough that nothing must be assumed (field paths, types, null cases, date formats, status values).
     No internal state (branch, commit, date), no test results or test IDs, no session files, feature docs, rule numbers or links to other documents.
     Language: the profile's entry for this handoff. -->

## Contents
1. [To do](#1-to-do)
2. [Interface](#2-interface)

---

## 1) To do
{If nothing must change on the reader's side: "None — {reason}".}

| # | Topic | Interface section |
|---|---|---|
| H-1 | {…} | [§2.n {…}](#…) |

### H-1 — {Topic}

**Problem**
{What is wrong or missing; the screen text, message or code involved.}

**Current behaviour**
- {…}

**Expected behaviour**
- {…}

**How to verify**
1. {…}

---

## 2) Interface
{Facts about the interface only; no instructions.}

### 2.1 What changed
{What changed, what stayed the same.}

### 2.2 {METHOD} {route} (or the command / file format / event)
| Parameter | Type | Required | Description |
|---|---|---|---|

- Permission: {who may use it}

Example request / response, {what it shows}:
```json
```

### 2.n Error codes
| Status | Code | When |
|---|---|---|

### 2.n Edge cases and what did not change
- {…}
