# {Topic} — Review

## Scope
Code: branch `{branch}`, base `{base}` ({commit}); `git diff {base}...HEAD` — {n} files. Non-code: {documents reviewed}.
Reviewed {DATE}, after test / check run {n}.

## Checklist
<!-- Keep the list that fits (code or non-code; both when the work has both). Every item gets "OK: why", "R<n>" or "n/a: why".
     Add the profile's `Extra review items` at the end. -->

**Code**
| Area | Outcome |
|---|---|
| Concurrency | {OK: … / R1} |
| Idempotency | {…} |
| Transactions & locks | {…} |
| Validation | {…} |
| Text & culture | {…} |
| Permissions & visibility | {…} |
| Error codes | {…} |
| Background work | {…} |
| Performance | {…} |
| Data migration | {…} |
| Secrets & logging | {…} |
| Backward compatibility | {…} |
| Consistency with precedent | {…} |
| Tests | {…} |

**Non-code**
| Area | Outcome |
|---|---|
| Accuracy | {…} |
| Completeness | {…} |
| Audience | {…} |
| Consistency | {…} |
| Secrets & personal data | {…} |
| Links and references | {…} |

**Profile extra items**
| Area | Outcome |
|---|---|
| {item} | {…} |

## Findings
| ID | Severity | Location | Problem | Decision | Fix | Proof |
|---|---|---|---|---|---|---|
| R1 | {High/Medium/Low} | `{file / section}` | {…} | {Fix now / Accept: reason / Separate task} | {…} | {test or check ID / n/a: reason} |

## Sign-off
{Read by the user ({DATE}): approved. / Changes requested: … → R{n}}
