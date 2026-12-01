# Session {NN} — {Title} (work steps)

<!-- Example steps for code work. Non-code work: Request and decisions → Sources read → Draft → Check against the sources → Review → Delivery.
     Drop the steps the session doesn't have; add a step for every notable event. Language: the profile's `Languages`. -->

## Step 1 — Request and decisions ({DATE})
- Request: {the user's words, quoted when short} → goal: {why they want it}.
- Profile: `work-profile.md` read {/ created from the walkthrough / changed: … (user OK)}. Switches: {as `new_session.py` printed them}.
- Languages (profile): {work docs …, feature docs …, technical docs …, handoffs …}.
- Start text (profile `Start and close`): {given / none}.
- Feature doc(s) read: `feature-docs/{feature}.md` — rules touched: {RULE-n …} / no feature doc yet.
- Current state: {how it works today; interfaces / files / documents involved}.
- Closest precedent: {existing work this mirrors}.
- Plan: [{TOPIC}_PLAN.md]({TOPIC}_PLAN.md) v{x}: {feature | fix}; decisions D1–D{n} agreed on {date} (D{k} made by Claude, reported to the user).
- Size: {bigger → separate IMPLEMENTATION.md / REVIEW.md | small, user agreed → sections in this log}.

## Step 2 — Branch
- `{base}` clean and up to date with its remote ({commit}) → `{branch}`.

## Step 3 — Implementation ({DATE}, not committed)
- {Layer / part}: {…}
- Unit tests: {class (count)}. Build {N} errors; {x}/{y} unit tests pass.
- Details and reasons: [IMPLEMENTATION.md](IMPLEMENTATION.md).

## Step 4 — Test run ({DATE})
- Started by Claude: {what, how, extra environment variables}; log `../tests/test-run/logs/{service}_run1.log`.
- Test data: {how it was created}. Scripts: `../tests/test-run/{…}`. SQL: `../tests/used-sqls/used-sqls.sql` (with sql_log).
- Run 1: {result + cause of failures}. Run 2: **{x}/{y} pass**. Details: [TEST_RESULTS.md](../tests/TEST_RESULTS.md).
- Findings: {F1 …, classified}.
- {Service} stopped after the run.

## Step 5 — Review ({DATE})
- Change reviewed against `{base}`: {n} findings (R1 …): {fixed / accepted / separate task}. Re-test: {…}. Details: [REVIEW.md](REVIEW.md).
- User read the change: {approved / asked for …}.

## Step 6 — Feature doc ({DATE})
- `feature-docs/{feature}.md`: {RULE-n added / changed / removed}; known issues: {R/F/backlog lines added}; index row updated.
- `feature-docs/technical/{feature}.md`: {sections updated / created}.

## Step 7 — Handoff and commit message ({DATE})
- {Handoff doc per the profile}: to-do H-1 … + interface facts.
- [COMMIT_MESSAGE.txt](../COMMIT_MESSAGE.txt) (user commits; leave out {the profile's never-commit files}).
- Team workspace (profile): {files the user picked → handed to the plugin / not sent}.
