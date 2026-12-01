"""Open a new work session in a project.

Usage:
    python new_session.py <project folder> <topic-slug> ["one-line scope"] [--non-code]

--non-code: a session that changes no code; the handoff folders and the SQL log are left out.

Reads the header of <project>/work-profile.md (plain `key: value` lines between `---` lines):
    sessions_dir   sessions folder, default work-sessions
    work_dir       plan / log / implementation / review folder, default feature
    tests_dir      tests folder, default tests
    handoff_dirs   comma list of handoff folders, default none
    global_index   path of a global sessions/session-index.md (relative to the project or absolute), default none
and the switches (yes / no):
    feature_docs   business-rule docs, default yes
    technical_docs technical doc per feature, default yes
    sql_log        SQL log of the session, default no
    worker_tests   test pattern for background work, default no
A switch the profile leaves empty or out comes from the account config
(<account config folder>/work-sessions-config.md, same header form; the folder is
$CLAUDE_CONFIG_DIR, else ~/.claude), else from the default above.
No profile → exit code 3 and nothing is created: run the walkthrough in references/profile.md first.

Creates <sessions_dir>/session-NN_<YYYY-MM-DD>_<topic-slug>/ with:
    <work_dir>/WORK_STEPS.md                 the log (the plan goes next to it)
    <tests_dir>/                             tests or checks (test-run/ etc. are added when needed)
    <handoff dir>/                           one per handoff_dirs entry (not with --non-code)
    <tests_dir>/used-sqls/used-sqls.sql      only with sql_log: yes (not with --non-code)
creates <sessions_dir>/README.md (the sessions index) and, if missing, <sessions_dir>/feature-docs/README.md
(feature_docs: yes) and <sessions_dir>/feature-docs/technical/README.md (technical_docs: yes),
and adds an "in progress" row to the index.

Global numbering, only when the profile names global_index: takes the next global number from that
file, adds the row "| session-GGG | <project>_session_NN | date | topic | folder |" (folder relative
to the folder that holds sessions/) and raises the "Next global number" line. A named file that
doesn't exist yet is created. No global_index → only the project number is used; parent folders are
never searched.

Prints the new folder path, then "global: session-GGG" when the profile names a global index, then
"account config: <path> (read|none)", then "switches: name=yes|no (profile|account config|default) …".
Exit codes: 0 ok, 2 usage, profile or account-config error, 3 no profile.
"""
import datetime
import os
import re
import sys

PROFILE = "work-profile.md"
CONFIG = "work-sessions-config.md"
DEFAULTS = {"sessions_dir": "work-sessions", "work_dir": "feature", "tests_dir": "tests", "handoff_dirs": "",
            "global_index": ""}
SWITCHES = {"feature_docs": True, "technical_docs": True, "sql_log": False, "worker_tests": False}
KNOWN = set(DEFAULTS) | set(SWITCHES) | {"profile_version"}
CONFIG_KNOWN = set(SWITCHES) | {"config_version"}
INDEX_HEADER = "| # | Folder | Dates | Scope | Outcome |"
README_TEMPLATE = """# Work sessions

One folder per work session: `session-NN_<start date>_<topic>`. Each folder holds the documents and test assets produced in that session.
The project's repos and other folders are listed in `work-profile.md` (`Repos`, `Other folders`).

{header}
|---|---|---|---|---|
"""
TEMPLATES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "templates")


def fail(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def read_header(path, known, label):
    """Plain `key: value` lines between the first two `---` lines; `# comments` allowed; unknown keys warned."""
    lines = open(path, encoding="utf-8-sig").read().splitlines()
    if not lines or lines[0].strip() != "---":
        fail(f"{label}: the header must start with a '---' line")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        fail(f"{label}: the header has no closing '---' line")
    values = {}
    for line in lines[1:end]:
        line = re.sub(r"(^|\s+)#.*$", "", line).strip()
        if not line:
            continue
        if ":" not in line:
            fail(f"{label}: header line is not 'key: value': {line}")
        key, value = (x.strip() for x in line.split(":", 1))
        if key not in known:
            print(f"warning: {label}: unknown header key '{key}' ignored", file=sys.stderr)
            continue
        values[key] = value
    return values


def yes_no(value, key, label):
    v = value.lower()
    if v not in ("yes", "no", "true", "false"):
        fail(f"{label}: {key} must be yes or no, not '{value}'")
    return v in ("yes", "true")


def config_path():
    """The account config: <account config folder>/work-sessions-config.md."""
    folder = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    return os.path.join(folder, CONFIG)


def read_profile(project):
    """Returns the settings; each switch from the profile, else the account config, else its default.
    Exits with 3 when there is no profile."""
    path = os.path.join(project, PROFILE)
    if not os.path.isfile(path):
        fail(f"no {PROFILE} in {project}: run the walkthrough (references/profile.md, 'No profile yet') first", 3)
    profile = read_header(path, KNOWN, PROFILE)
    cfg = config_path()
    config = read_header(cfg, CONFIG_KNOWN, cfg) if os.path.isfile(cfg) else {}

    settings = dict(DEFAULTS)
    settings.update({k: v for k, v in profile.items() if k in DEFAULTS})
    settings["source"] = {}
    for key, default in SWITCHES.items():
        if profile.get(key):
            settings[key], settings["source"][key] = yes_no(profile[key], key, PROFILE), "profile"
        elif config.get(key):
            settings[key], settings["source"][key] = yes_no(config[key], key, cfg), "account config"
        else:
            settings[key], settings["source"][key] = default, "default"
    settings["handoff_dirs"] = [d.strip() for d in settings["handoff_dirs"].split(",") if d.strip()]
    for key in ("sessions_dir", "work_dir", "tests_dir"):
        if not settings[key]:
            settings[key] = DEFAULTS[key]
    for d in [settings["sessions_dir"], settings["work_dir"], settings["tests_dir"], *settings["handoff_dirs"]]:
        if os.path.isabs(d) or ".." in re.split(r"[\\/]", d):
            fail(f"{PROFILE}: folder '{d}' must be a relative path inside the project")
    return settings


def next_number(root):
    nums = [int(m.group(1)) for name in os.listdir(root)
            if (m := re.match(r"session-(\d+)_", name)) and os.path.isdir(os.path.join(root, name))]
    return max(nums, default=0) + 1


def read_keep_eol(path):
    text = open(path, encoding="utf-8", newline="").read()
    return text, ("\r\n" if "\r\n" in text else "\n")


def add_index_row(readme, row):
    text, eol = read_keep_eol(readme)          # keep the file's own line endings
    lines = text.split(eol)
    try:
        start = next(i for i, l in enumerate(lines) if l.strip().startswith("| # | Folder"))
    except StopIteration:
        lines += ["", INDEX_HEADER, "|---|---|---|---|---|"]
        start = len(lines) - 2
    end = start + 1
    while end < len(lines) and lines[end].strip().startswith("|"):
        end += 1
    lines.insert(end, row)
    open(readme, "w", encoding="utf-8", newline="").write(eol.join(lines))


GLOBAL_TEMPLATE = """# Session index

Global numbers for work sessions across all projects of this workspace.

Next global number: session-001

| Global | Project session | Date | Topic | Folder |
|---|---|---|---|---|
"""


def global_index(project, value):
    """The global index the profile names (created when missing), and the folder its paths are relative to."""
    if not value:
        return None, None
    path = os.path.normpath(value if os.path.isabs(value) else os.path.join(os.path.abspath(project), value))
    if not os.path.isfile(path):
        write(path, GLOBAL_TEMPLATE)
    return os.path.dirname(os.path.dirname(path)), path


def add_global_row(workspace, index, project, n, folder, today, slug):
    text, eol = read_keep_eol(index)
    lines = text.split(eol)
    nums = [int(m.group(1)) for l in lines if (m := re.match(r"\|\s*session-(\d+)\s*\|", l))]
    g = max(nums, default=0) + 1
    rel = os.path.relpath(folder, workspace).replace(os.sep, "/")
    row = f"| session-{g:03d} | {os.path.basename(os.path.abspath(project))}_session_{n:02d} | {today} | {slug} | `{rel}` |"
    last = max((i for i, l in enumerate(lines) if l.strip().startswith("|")), default=None)
    if last is None:
        lines += ["", "| Global | Project session | Date | Topic | Folder |", "|---|---|---|---|---|"]
        last = len(lines) - 1
    lines.insert(last + 1, row)
    # "Next global number" in either form: **N** or session-NNN
    lines = [re.sub(r"(Next global number:\s*)(\*\*\d+\*\*|session-\d+)",
                    lambda m: m.group(1) + (f"**{g + 1}**" if m.group(2).startswith("**") else f"session-{g + 1:03d}"), l)
             for l in lines]
    open(index, "w", encoding="utf-8", newline="").write(eol.join(lines))
    return g


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    args = [a for a in sys.argv[1:] if a != "--non-code"]
    non_code = len(args) < len(sys.argv) - 1
    if len(args) < 2 or any(a.startswith("--") for a in args):
        fail(__doc__)
    project, slug = args[0], args[1]
    scope = args[2] if len(args) > 2 else "(scope)"
    if not os.path.isdir(project):
        fail(f"project folder not found: {project}")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        fail("topic-slug must be kebab-case: lower-case letters, digits and dashes")
    p = read_profile(project)

    root = os.path.join(project, p["sessions_dir"])
    os.makedirs(root, exist_ok=True)
    readme = os.path.join(root, "README.md")
    if not os.path.exists(readme):
        write(readme, README_TEMPLATE.format(header=INDEX_HEADER))
    for switch, parts, template in (("feature_docs", ("feature-docs", "README.md"), "feature-docs-README.md"),
                                    ("technical_docs", ("feature-docs", "technical", "README.md"), "technical-docs-README.md")):
        index = os.path.join(root, *parts)
        if p[switch] and not os.path.exists(index):
            write(index, open(os.path.join(TEMPLATES, template), encoding="utf-8-sig").read())

    n = next_number(root)
    today = datetime.date.today().isoformat()
    name = f"session-{n:02d}_{today}_{slug}"
    folder = os.path.join(root, name)
    os.makedirs(folder)
    for sub in (p["tests_dir"], *([] if non_code else p["handoff_dirs"])):
        os.makedirs(os.path.join(folder, sub), exist_ok=True)

    title = slug.replace("-", " ").capitalize()
    ws_path = os.path.join(folder, p["work_dir"], "WORK_STEPS.md")
    write(ws_path, f"# Session {n} — {title} (work steps)\n\n## Step 1 — Request and decisions ({today})\n- \n")
    if p["sql_log"] and not non_code:
        write(os.path.join(folder, p["tests_dir"], "used-sqls", "used-sqls.sql"),
              f"-- SQL used in session {n} ({slug})\n"
              "-- Every statement run against the database in this session (by test scripts, shared helpers or by hand), as it was run.\n"
              "-- One numbered block each:  -- [n] READ | WRITE · tests … / purpose. Ids as client variables, e.g. for psql:\n"
              "--   psql -v record_id=<id> -c \"<statement>\"\n"
              "-- Ids of the final run: ../test-run/logs/state.json\n")

    add_index_row(readme, f"| {n} | `{name}` | {today} | {scope} | In progress |")
    print(os.path.abspath(folder))
    workspace, index = global_index(project, p["global_index"])
    if index:
        g = add_global_row(workspace, index, project, n, folder, today, slug)
        text = open(ws_path, encoding="utf-8").read().replace(f"# Session {n} — ", f"# Session {n} (global {g}) — ", 1)
        write(ws_path, text)
        print(f"global: session-{g:03d}")
    cfg = config_path()
    print(f"account config: {cfg} ({'read' if os.path.isfile(cfg) else 'none'})")
    print("switches: " + " ".join(f"{k}={'yes' if p[k] else 'no'} ({p['source'][k]})" for k in SWITCHES))
    if non_code:
        print("non-code: no handoff folders, no SQL log")


if __name__ == "__main__":
    main()
