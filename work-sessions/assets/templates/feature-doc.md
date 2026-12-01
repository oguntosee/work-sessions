# {Feature name}

Last update: session {N}. Source sessions: {1, 4, 6}.
Technical doc: [technical/{feature}.md](technical/{feature}.md).

<!-- Headings and text in the profile's language for feature docs (core default English). Rule prefix from the profile (core default RULE-). -->

## Purpose
{What the feature is for, 2–3 sentences.}

## Actors and permissions
| Who | What they can do |
|---|---|
| {Role} | {…} |

## Concepts and states
- {Object}: {states} — transitions: {A → B (who / when)}

## Business rules
| # | Rule | Test | Session |
|---|---|---|---|
| RULE-1 | {One sentence, business wording.} | {S6/L13 / no test} | {N} |

## Validations
| Field | Rule | Error code |
|---|---|---|
| {field} | {…} | `{CODE}` |

## Limits
- {…}

## Side effects
- {Notifications, history entries, background work …}

## Known issues and open points
<!-- One line per accepted or backlogged item: review findings (even minor), test findings, backlog notes, gaps in testing. -->
- Session {N}, {R1 / F7 / backlog}: {what, in one line} — {accepted: why / backlog: where the note is}.

## Change history
- Session {N} — {what changed}; {RULE-n added / changed}.
