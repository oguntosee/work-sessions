# Test users (template)

Copy to `TEST_USERS.md` and fill in. One user per role the API distinguishes, plus an outsider for "no access" tests. The users must exist in the local DB; keep the SQL that creates them in the project's shared SQL folder and name it here. Use a reserved test domain such as `example.test`. Never use real people or real addresses.

- Password: `<one password for all test users>`
- ADMIN: admin@example.test
- EDITOR: editor@example.test
- VIEWER: viewer@example.test
- OUT: out@example.test

Created by: `<shared-sql-folder>/test-users-setup.sql`

| Alias | Role | Belongs to | Used for |
|---|---|---|---|
| ADMIN | <highest role> | <tenant / company A> | full access |
| EDITOR | <write role> | <tenant A> | normal write paths |
| VIEWER | <read-only role> | <tenant A> | forbidden writes (403) |
| OUT | <any role> | <tenant B> | other tenant's data (404) |
