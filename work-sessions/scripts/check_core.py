"""Checks the work-sessions core. Standard library only.

Usage:
    python check_core.py

1. Terms: no stack- or project-specific words in the core's text (list below; this file is skipped).
2. Encoding: every text file is UTF-8 without a byte-order mark.
3. Links: every `references/…`, `assets/templates/…` and `scripts/…` path the core names exists.
4. Profile sections: every section the core names is in the profile template, and the example
   profiles in assets/examples/ have exactly the template's sections.
5. new_session.py on temporary projects: without a profile (refused, nothing created), with the
   template profile, with a changed profile (renamed folders, handoff folders, SQL log, no feature docs),
   a second session, --non-code (no handoff folders, no SQL log), a global index named in the profile in
   either "Next global number" form, a named index that doesn't exist yet (created), an index in a parent
   folder the profile doesn't name (left alone: no walk-up), a bad slug, and each example profile.
6. Switches: profile → account config → default (empty profile value follows the config, a profile value wins,
   a bad config value is refused); the config template names exactly the switches new_session.py knows.
   Every run uses a temporary account config folder (CLAUDE_CONFIG_DIR), never the real one.

Prints one line per check and the totals. Exit code 0 = all passed, 1 = a check failed.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True   # importing new_session.py must not leave __pycache__ in the core

CORE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW_SESSION = os.path.join(CORE, "scripts", "new_session.py")
TEXT_EXT = {".md", ".py", ".sh", ".txt"}

# Words that belong in a project profile, not in the core. Case-insensitive unless marked.
TERMS = [r"\.NET\b", r"appsettings", r"tr-TR", r"\bKURAL", r"\bOturum", r"\bxmin\b", r"\bKVKK\b",
         r"Windows-1254", r"doc-generator", r"frontend-doc/", r"\bWebAPI\b", r"launch-profile"]
# Case-sensitive: with IGNORECASE, Python matches the dotless ı against every plain i.
TERMS_EXACT = [r"[ıİşŞğĞ]"]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f" — {detail}" if detail and not ok else ""))


def text_files():
    for d, dirs, files in os.walk(CORE):
        dirs[:] = [x for x in dirs if x != "__pycache__"]
        for f in files:
            if os.path.splitext(f)[1].lower() in TEXT_EXT:
                yield os.path.join(d, f)


def rel(path):
    return os.path.relpath(path, CORE).replace(os.sep, "/")


def check_terms():
    hits = []
    for path in text_files():
        if os.path.abspath(path) == os.path.abspath(__file__):
            continue
        for i, line in enumerate(open(path, encoding="utf-8", errors="replace"), 1):
            for t in TERMS:
                if re.search(t, line, re.IGNORECASE):
                    hits.append(f"{rel(path)}:{i} ({t})")
            for t in TERMS_EXACT:
                if re.search(t, line):
                    hits.append(f"{rel(path)}:{i} ({t})")
    check("terms: no project or stack terms in the core", not hits, "; ".join(hits[:10]))


def check_encoding():
    bad = []
    for path in text_files():
        raw = open(path, "rb").read()
        if raw.startswith(b"\xef\xbb\xbf"):
            bad.append(rel(path) + " (BOM)")
            continue
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError:
            bad.append(rel(path) + " (not UTF-8)")
    check("encoding: UTF-8 without BOM", not bad, ", ".join(bad))


def check_links():
    missing = set()
    pattern = re.compile(r"`?((?:references|assets/templates|scripts)/[A-Za-z0-9_./-]+)")
    for path in text_files():
        if path.endswith(".py") and "scripts" in rel(path):
            continue
        for m in pattern.finditer(open(path, encoding="utf-8", errors="replace").read()):
            target = m.group(1).rstrip(".,)`")
            if "<" in target or "{" in target:
                continue
            if not os.path.exists(os.path.join(CORE, target)):
                missing.add(f"{target} (in {rel(path)})")
    check("links: every core path named in the text exists", not missing, ", ".join(sorted(missing)))


def headings(path):
    return {m.group(1).strip() for m in re.finditer(r"^## (.+)$", open(path, encoding="utf-8").read(), re.MULTILINE)}


def check_profile_sections():
    """Every profile section the core names exists in the template; the examples have the template's sections."""
    template = os.path.join(CORE, "assets", "templates", "work-profile.md")
    sections = headings(template)
    named, described = set(), set()
    for path in text_files():
        text = open(path, encoding="utf-8", errors="replace").read()
        named |= set(re.findall(r"profile(?:'s)? `([A-Z][A-Za-z ]+)`", text))
        if rel(path) == "references/profile.md":
            for row in (l for l in text.splitlines() if l.startswith("| ")):
                described |= set(re.findall(r"`([A-Z][A-Za-z ]+)`", row.rsplit("|", 2)[-2]))   # the "Profile section" column
            facts = re.search(r"Facts with no core default[^\n]*", text)
            described |= set(re.findall(r"`([A-Z][A-Za-z ]+)`", facts.group(0))) if facts else set()
    missing = sorted((named | described) - sections)
    check("profile: every section the core names is in the template", not missing, ", ".join(missing))
    undescribed = sorted(sections - described - {"Change history"})
    check("profile: every template section is described in references/profile.md", not undescribed, ", ".join(undescribed))
    examples = os.path.join(CORE, "assets", "examples")
    for name in sorted(os.listdir(examples)) if os.path.isdir(examples) else []:
        diff = sorted(sections ^ headings(os.path.join(examples, name)))
        check(f"profile: example {name} has the template's sections", not diff, ", ".join(diff))


CONFIG_DIR = None   # temporary account config folder, set in check_new_session


def run(project, slug="first-topic", scope="test scope", *extra):
    env = dict(os.environ, CLAUDE_CONFIG_DIR=CONFIG_DIR, PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, NEW_SESSION, project, slug, scope, *extra], capture_output=True, text=True,
                          encoding="utf-8", env=env)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write(text)


def only_session(sessions):
    names = [n for n in os.listdir(sessions) if n.startswith("session-")]
    return os.path.join(sessions, names[0]) if len(names) == 1 else None


def check_new_session():
    global CONFIG_DIR
    tmp = tempfile.mkdtemp(prefix="check_core_")
    CONFIG_DIR = os.path.join(tmp, "account-config")
    os.makedirs(CONFIG_DIR)
    try:
        # a) no profile
        a = os.path.join(tmp, "a-no-profile")
        os.makedirs(a)
        r = run(a)
        check("new_session: no profile → exit 3, nothing created", r.returncode == 3 and os.listdir(a) == [],
              f"exit {r.returncode}, created {os.listdir(a)}")

        # b) template profile (core defaults)
        b = os.path.join(tmp, "b-template")
        os.makedirs(b)
        shutil.copy(os.path.join(CORE, "assets", "templates", "work-profile.md"), os.path.join(b, "work-profile.md"))
        r = run(b)
        s = os.path.join(b, "work-sessions")
        folder = only_session(s) if os.path.isdir(s) else None
        ok = (r.returncode == 0 and folder is not None
              and os.path.isfile(os.path.join(folder, "feature", "WORK_STEPS.md"))
              and os.path.isdir(os.path.join(folder, "tests"))
              and not os.path.exists(os.path.join(folder, "tests", "used-sqls"))
              and os.path.isfile(os.path.join(s, "feature-docs", "README.md"))
              and os.path.isfile(os.path.join(s, "feature-docs", "technical", "README.md"))
              and "| 1 | `session-01_" in open(os.path.join(s, "README.md"), encoding="utf-8").read()
              and "switches: feature_docs=yes (default) technical_docs=yes (default) sql_log=no (default) "
                  "worker_tests=no (default)" in r.stdout
              and f"account config: {os.path.join(CONFIG_DIR, 'work-sessions-config.md')} (none)" in r.stdout)
        check("new_session: template profile → core default layout, index row, feature and technical docs indexes, "
              "switches from the defaults", ok, f"exit {r.returncode}: {r.stdout.strip()} {r.stderr.strip()}")

        # c) second session in the same project
        r = run(b, "second-topic")
        names = sorted(n for n in os.listdir(s) if n.startswith("session-"))
        check("new_session: second session → session-02", r.returncode == 0 and len(names) == 2 and names[1].startswith("session-02_"),
              f"{names}")

        # d) changed profile
        c = os.path.join(tmp, "c-changed")
        write(os.path.join(c, "work-profile.md"),
              "---\nprofile_version: 3\nsessions_dir: sessions-log   # renamed\nwork_dir: work\ntests_dir: checks\n"
              "handoff_dirs: ui-doc, ops-doc\nfeature_docs: no\ntechnical_docs: no\nsql_log: yes\n---\n# Work profile — c\n")
        r = run(c)
        s = os.path.join(c, "sessions-log")
        folder = only_session(s) if os.path.isdir(s) else None
        ok = (r.returncode == 0 and folder is not None
              and os.path.isfile(os.path.join(folder, "work", "WORK_STEPS.md"))
              and os.path.isfile(os.path.join(folder, "checks", "used-sqls", "used-sqls.sql"))
              and os.path.isdir(os.path.join(folder, "ui-doc")) and os.path.isdir(os.path.join(folder, "ops-doc"))
              and not os.path.exists(os.path.join(s, "feature-docs")))
        check("new_session: changed profile → renamed folders, handoff dirs, SQL log, no feature docs", ok,
              f"exit {r.returncode}: {r.stderr.strip()}")

        # d2) --non-code: same profile, no handoff folders and no SQL log
        r = run(c, "notes-topic", "non-code scope", "--non-code")
        folder = os.path.join(s, next((n for n in os.listdir(s) if n.startswith("session-02_")), "missing"))
        ok = (r.returncode == 0 and os.path.isfile(os.path.join(folder, "work", "WORK_STEPS.md"))
              and os.path.isdir(os.path.join(folder, "checks"))
              and not os.path.exists(os.path.join(folder, "checks", "used-sqls"))
              and not os.path.exists(os.path.join(folder, "ui-doc")) and not os.path.exists(os.path.join(folder, "ops-doc"))
              and "non-code: no handoff folders, no SQL log" in r.stdout)
        check("new_session: --non-code → no handoff dirs, no SQL log", ok, f"exit {r.returncode}: {r.stdout.strip()} {r.stderr.strip()}")

        # e) bad profile values
        e = os.path.join(tmp, "e-bad")
        write(os.path.join(e, "work-profile.md"), "---\nsessions_dir: ../outside\n---\n")
        r1 = run(e)
        write(os.path.join(e, "work-profile.md"), "---\nsql_log: maybe\n---\n")
        r2 = run(e)
        check("new_session: bad profile values → exit 2, nothing created",
              r1.returncode == 2 and r2.returncode == 2 and os.listdir(e) == ["work-profile.md"],
              f"exits {r1.returncode}, {r2.returncode}")

        # f) global index, both "Next global number" forms
        for form, before, after in (("session-NNN", "Next global number: session-007", "Next global number: session-008"),
                                    ("**N**", "Next global number: **7**", "Next global number: **8**")):
            ws = os.path.join(tmp, "ws-" + ("a" if form.startswith("s") else "b"))
            write(os.path.join(ws, "sessions", "session-index.md"),
                  f"{before}\n\n| Global | Project session | Date | Topic | Folder |\n|---|---|---|---|---|\n"
                  "| session-006 | other_session_01 | 2026-01-01 | x | `projects/other/x` |\n")
            proj = os.path.join(ws, "projects", "demo")
            tpl = open(os.path.join(CORE, "assets", "templates", "work-profile.md"), encoding="utf-8").read()
            write(os.path.join(proj, "work-profile.md"),
                  tpl.replace("global_index:", "global_index: ../../sessions/session-index.md", 1))
            r = run(proj)
            idx = open(os.path.join(ws, "sessions", "session-index.md"), encoding="utf-8").read()
            folder = only_session(os.path.join(proj, "work-sessions"))
            title = open(os.path.join(folder, "feature", "WORK_STEPS.md"), encoding="utf-8").readline() if folder else ""
            ok = (r.returncode == 0 and "global: session-007" in r.stdout and after in idx
                  and "| session-007 | demo_session_01 |" in idx and "(global 7)" in title)
            check(f"new_session: global index ({form}) → row added, next number raised", ok, f"exit {r.returncode}: {r.stderr.strip()}")

        # f2) a named index that doesn't exist yet → created, session-001
        ws = os.path.join(tmp, "ws-c")
        proj = os.path.join(ws, "demo")
        write(os.path.join(proj, "work-profile.md"),
              tpl.replace("global_index:", "global_index: " + os.path.join(ws, "sessions", "session-index.md"), 1))
        r = run(proj)
        idx_path = os.path.join(ws, "sessions", "session-index.md")
        idx = open(idx_path, encoding="utf-8").read() if os.path.isfile(idx_path) else ""
        ok = (r.returncode == 0 and "global: session-001" in r.stdout and "| session-001 | demo_session_01 |" in idx
              and "Next global number: session-002" in idx)
        check("new_session: named global index missing → created, session-001", ok, f"exit {r.returncode}: {r.stderr.strip()}")

        # f3) an index in a parent folder the profile doesn't name → left alone (no walk-up)
        ws = os.path.join(tmp, "ws-d")
        write(os.path.join(ws, "sessions", "session-index.md"), "Next global number: session-004\n")
        proj = os.path.join(ws, "projects", "demo")
        write(os.path.join(proj, "work-profile.md"), tpl)
        r = run(proj)
        idx = open(os.path.join(ws, "sessions", "session-index.md"), encoding="utf-8").read()
        check("new_session: unnamed index in a parent folder → not touched, no global number",
              r.returncode == 0 and idx == "Next global number: session-004\n" and "global:" not in r.stdout,
              f"exit {r.returncode}: {r.stdout.strip()}")

        # g) bad slug
        r = run(b, "Bad_Slug")
        check("new_session: bad slug → exit 2", r.returncode == 2, f"exit {r.returncode}")

        # i) switches: profile → account config → default
        config = os.path.join(CONFIG_DIR, "work-sessions-config.md")
        write(config, "---\nconfig_version: 1\nsql_log: yes\nworker_tests: yes\ntechnical_docs: no\n---\n# config\n")
        i = os.path.join(tmp, "i-switches")
        write(os.path.join(i, "work-profile.md"),
              "---\nfeature_docs:\ntechnical_docs: yes   # profile wins over the config\nsql_log:\n---\n# Work profile — i\n")
        r = run(i)
        s = os.path.join(i, "work-sessions")
        folder = only_session(s) if os.path.isdir(s) else None
        ok = (r.returncode == 0 and folder is not None
              and "switches: feature_docs=yes (default) technical_docs=yes (profile) sql_log=yes (account config) "
                  "worker_tests=yes (account config)" in r.stdout
              and os.path.isfile(os.path.join(folder, "tests", "used-sqls", "used-sqls.sql"))
              and os.path.isfile(os.path.join(s, "feature-docs", "technical", "README.md")))
        check("switches: empty profile value → account config; profile value wins; unset → default", ok,
              f"exit {r.returncode}: {r.stdout.strip()} {r.stderr.strip()}")

        write(config, "---\nsql_log: sometimes\n---\n")
        before = sorted(os.listdir(s))
        r = run(i, "second-topic")
        check("switches: bad account config value → exit 2, nothing created",
              r.returncode == 2 and sorted(os.listdir(s)) == before, f"exit {r.returncode}")
        os.remove(config)

        sys.path.insert(0, os.path.dirname(NEW_SESSION))
        import new_session
        tpl = os.path.join(CORE, "assets", "templates", "work-sessions-config.md")
        tpl_text = open(tpl, encoding="utf-8").read()
        head = tpl_text.split("---")[1]
        keys = {l.split(":", 1)[0].strip() for l in head.splitlines() if ":" in l} - {"config_version"}
        rows = set(re.findall(r"^\| `([a-z_]+)` \|", tpl_text, re.MULTILINE))
        profile_head = open(os.path.join(CORE, "assets", "templates", "work-profile.md"), encoding="utf-8").read().split("---")[1]
        profile_keys = {l.split(":", 1)[0].strip() for l in profile_head.splitlines() if ":" in l}
        ok = keys == rows == set(new_session.SWITCHES) and set(new_session.SWITCHES) <= profile_keys
        check("switches: config template header and table, profile template and new_session.py name the same switches", ok,
              f"header {sorted(keys)}, table {sorted(rows)}, script {sorted(new_session.SWITCHES)}, profile {sorted(profile_keys)}")

        # h) each example profile opens a session with the folders its header names
        examples = os.path.join(CORE, "assets", "examples")
        for name in sorted(os.listdir(examples)) if os.path.isdir(examples) else []:
            proj = os.path.join(tmp, "ex-" + name.split(".")[0])
            os.makedirs(proj)
            shutil.copy(os.path.join(examples, name), os.path.join(proj, "work-profile.md"))
            head = open(os.path.join(proj, "work-profile.md"), encoding="utf-8").read().split("---")[1]
            kv = dict((k.strip(), v.split("#")[0].strip()) for k, v in (l.split(":", 1) for l in head.splitlines() if ":" in l))
            r = run(proj)
            s = os.path.join(proj, kv["sessions_dir"])
            folder = only_session(s) if os.path.isdir(s) else None
            ok = (r.returncode == 0 and folder is not None
                  and os.path.isfile(os.path.join(folder, kv["work_dir"], "WORK_STEPS.md"))
                  and os.path.isdir(os.path.join(folder, kv["tests_dir"]))
                  and all(os.path.isdir(os.path.join(folder, d.strip())) for d in kv["handoff_dirs"].split(",") if d.strip())
                  and os.path.exists(os.path.join(folder, kv["tests_dir"], "used-sqls")) == (kv["sql_log"] == "yes"))
            check(f"new_session: example {name} → its folders", ok, f"exit {r.returncode}: {r.stderr.strip()}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # a piped console may use a legacy code page
    check_terms()
    check_encoding()
    check_links()
    check_profile_sections()
    check_new_session()
    passed = sum(RESULTS)
    print(f"\n{passed}/{len(RESULTS)} checks passed")
    sys.exit(0 if passed == len(RESULTS) else 1)


if __name__ == "__main__":
    main()
