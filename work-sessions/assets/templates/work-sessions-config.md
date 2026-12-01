---
config_version: 1
feature_docs:          # empty = the core default (yes)
technical_docs:        # empty = the core default (yes)
sql_log:               # empty = the core default (no)
worker_tests:          # empty = the core default (no)
---
# Work-sessions config — this account

The work-sessions switches for **every project** worked on with this Claude account. Lives in the account's config folder (`$CLAUDE_CONFIG_DIR`, else `~/.claude`) as `work-sessions-config.md`, outside the skill folder, so reinstalling the skill keeps it. Each account keeps its own file.

For each switch, the first value found wins:
1. the project's `work-profile.md` header (that project only);
2. this file (all projects of this account);
3. the core default.

Changed only with the user's OK; every change gets a line in the change history. `scripts/new_session.py` reads the header and prints where each value came from.

## Switches

| Switch | What it does | Core default | Read more |
|---|---|---|---|
| `feature_docs` | Living business-rule doc per feature, with an index | yes | `references/feature-docs.md` |
| `technical_docs` | Technical doc per feature for developers (code work), with an index | yes | `references/technical-docs.md` |
| `sql_log` | Every SQL statement a session runs, logged in `<tests_dir>/used-sqls/used-sqls.sql` | no | `references/folder-layout.md` |
| `worker_tests` | Test pattern for background work: real worker, stubbed external service, test-only faults | no | `references/worker-tests.md` |

## Change history
- {date}: created; switches set: {…}.
