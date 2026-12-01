"""Shared API test harness for the work sessions (standard library + psql only). TEMPLATE: fill in "Project settings".

A session's test script starts with:

    import os, sys
    sys.path.insert(0, <path of <project>/common-test-harness>)
    import harness as h
    h.use_session(os.path.dirname(os.path.abspath(__file__)))   # the session's test-run folder

Provides:
- login of the test users listed in TEST_USERS.md (tokens cached outside the project, TOKEN_CACHE);
- call(user, method, path, ...) -> (status, parsed json); waits and retries on a rate-limiter 429;
- a call log: every call appended to <test-run>/logs/calls.jsonl, with password / token / authorization values masked;
- sql() / one(): psql against the local DB (connection never printed);
- check() / save() for per-test results (logs/<name>.json), save_state() / load_state() (logs/state.json);
- parallel() for concurrency tests;
- f(name): path of a shared test file in files/ (TEST_FILES.md).
"""
import json
import os
import ssl
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # the project folder

# ── Project settings: fill these in ────────────────────────────
BASE = "https://localhost:<port>/api"            # API base URL of the locally running backend
LOGIN_PATH = "/auth/login"                       # login endpoint
DATA_KEY, CODE_KEY, MESSAGE_KEY = "data", "code", "message"   # the API's response envelope (None if it has none)
DB_SETTINGS = os.path.join(ROOT, "<backend-repo>", "<api-project>", "<untracked local settings file>")  # or None: use PG* env vars
PSQL = "psql"                                    # full path if psql is not on PATH
TOKEN_CACHE = os.environ.get("PROJECT_TOKEN_CACHE", os.path.join(os.environ.get("TEMP", HERE), "project_test_tokens.json"))
FILES = os.path.join(HERE, "files")              # shared test files, see TEST_FILES.md
USERS_FILE = os.path.join(HERE, "TEST_USERS.md")


def login_body(email, password):
    """Request body of the login call."""
    return {"email": email, "password": password}


def token_from(parsed):
    """Where the access token sits in the login response."""
    return parsed[DATA_KEY]["token"] if DATA_KEY else parsed["token"]


def db_env():
    """Connection for psql, read from the untracked local settings file. Never printed.
    Example: a JSON settings file with a "ConnectionStrings" section holding a PostgreSQL connection string; adjust to the project's stack."""
    if not DB_SETTINGS:
        return dict(os.environ, PGCLIENTENCODING="UTF8")
    cs = list(json.loads(open(DB_SETTINGS, encoding="utf-8-sig").read())["ConnectionStrings"].values())[0]
    p = {k.strip().lower(): v for k, v in (x.split("=", 1) for x in cs.split(";") if "=" in x)}
    return dict(os.environ, PGHOST=p.get("host", "localhost"), PGPORT=p.get("port", "5432"), PGDATABASE=p.get("database", ""),
                PGUSER=p.get("user id", p.get("username", "postgres")), PGPASSWORD=p.get("password", ""), PGCLIENTENCODING="UTF8")
# ────────────────────────────────────────────────────────────────

MASKED_KEYS = {"password", "passwordconfirm", "token", "authorization", "refreshtoken"}

# Set by use_session(); default = this folder (only for a quick manual check).
TEST_RUN = HERE
LOG = os.path.join(HERE, "logs", "calls.jsonl")
RESULTS = []
TEST_ID = "-"

_ctx = ssl._create_unverified_context()  # local dev certificate
_lock = threading.Lock()


def use_session(test_run_dir):
    """Points the call log, results and state to the session's test-run folder."""
    global TEST_RUN, LOG
    TEST_RUN = test_run_dir
    LOG = os.path.join(test_run_dir, "logs", "calls.jsonl")
    os.makedirs(os.path.dirname(LOG), exist_ok=True)


def set_test(test_id):
    global TEST_ID
    TEST_ID = test_id


# ── Test users (TEST_USERS.md) ──────────────────────────────────

def _users():
    """Reads the password line (`- Password: <value in backticks>`) and the `- ALIAS: <e-mail>` lines from TEST_USERS.md."""
    pw, emails = None, {}
    for line in open(USERS_FILE, encoding="utf-8"):
        if line.startswith("- Password"):
            pw = line.split("`")[1]
        elif line.startswith("- ") and ":" in line:
            alias, email = line[2:].split(":", 1)
            if "@" in email:
                emails[alias.strip().strip("`")] = email.strip().strip("`")
    if not pw:
        raise RuntimeError("password not found in TEST_USERS.md")
    return pw, emails


# ── Login and calls ─────────────────────────────────────────────

def _load_tokens():
    try:
        return json.load(open(TOKEN_CACHE, encoding="utf-8"))
    except Exception:
        return {}


TOKENS = _load_tokens()


def login(alias):
    pw, emails = _users()
    body = login_body(emails[alias], pw)
    while True:
        status, data, headers = _send("POST", LOGIN_PATH, None, body=body, token=None, log=False)
        if status == 429:
            time.sleep(int(headers.get("Retry-After", "15")) + 1)
            continue
        if status != 200:
            raise RuntimeError(f"login {alias} failed: {status} {mask(data)}")
        TOKENS[alias] = token_from(data)
        json.dump(TOKENS, open(TOKEN_CACHE, "w", encoding="utf-8"))
        return


def mask(value):
    """Copy of a body / query / response with secret values replaced by ***."""
    if isinstance(value, dict):
        return {k: ("***" if k.lower() in MASKED_KEYS and v else mask(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [mask(x) for x in value]
    return value


def _multipart(fields, files):
    boundary = "----harness" + uuid.uuid4().hex
    out = bytearray()
    for k, v in (fields or {}).items():
        out += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode()
    for k, path in (files or {}).items():
        name = os.path.basename(path)
        out += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{name}\"\r\nContent-Type: application/octet-stream\r\n\r\n".encode()
        out += open(path, "rb").read() + b"\r\n"
    out += f"--{boundary}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={boundary}"


def _field(parsed, key):
    return parsed.get(key) if key and isinstance(parsed, dict) else None


def _send(method, path, query, body=None, form=None, files=None, token=None, log=True, user="-", raw=False):
    url = BASE + path + ("?" + urllib.parse.urlencode(query, doseq=True) if query else "")
    headers = {}
    data = None
    if files is not None or form is not None:
        data, ctype = _multipart(form, files)
        headers["Content-Type"] = ctype
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    started = time.time()
    try:
        with urllib.request.urlopen(req, context=_ctx, timeout=120) as r:
            status, content, rh = r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        status, content, rh = e.code, e.read(), dict(e.headers)
    except Exception as e:  # connection closed etc.
        status, content, rh = 0, repr(e).encode(), {}
    ms = int((time.time() - started) * 1000)
    ctype = rh.get("Content-Type", "")
    if raw or ("json" not in ctype and content[:1] not in (b"{", b"[")):
        parsed = {"_binary": len(content), "_contentType": ctype, "_disposition": rh.get("Content-Disposition")}
    else:
        try:
            parsed = json.loads(content.decode("utf-8")) if content else None
        except Exception:
            parsed = {"_text": content.decode("utf-8", "replace")[:500]}
    if log:
        entry = {"test": TEST_ID, "user": user, "method": method, "path": path, "query": mask(query),
                 "body": mask(body), "form": mask(form), "files": {k: os.path.basename(v) for k, v in (files or {}).items()},
                 "status": status, "ms": ms,
                 "code": _field(parsed, CODE_KEY), "message": _field(parsed, MESSAGE_KEY),
                 "response": json.dumps(mask(parsed), ensure_ascii=False)[:3000]}
        with _lock:
            with open(LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return status, parsed, rh


def _call_once(user, method, path, query, body, form, files, raw):
    if user and user not in TOKENS:
        login(user)
    status, parsed, rh = _send(method, path, query, body, form, files, TOKENS.get(user) if user else None, user=user or "-", raw=raw)
    if status == 401 and user:
        login(user)
        status, parsed, rh = _send(method, path, query, body, form, files, TOKENS[user], user=user, raw=raw)
    return status, parsed


def call(user, method, path, query=None, body=None, form=None, files=None, raw=False):
    """Calls the API as a test user (None = anonymous). Returns (status, parsed json).
    A rate-limiter 429 (no error code in the body) is waited out and retried; a handler 429 with a code is returned as is."""
    while True:
        r = _call_once(user, method, path, query, body, form, files, raw)
        if r[0] == 429 and not _field(r[1], CODE_KEY):
            time.sleep(15)
            continue
        return r


def code(r):
    """'<status> <error code>' for compact checks, e.g. '404 NotFound'."""
    s, p = r
    return f"{s} {_field(p, CODE_KEY) or ''}".strip()


def is_code(r, status, c=None):
    s, p = r
    return s == status and (c is None or _field(p, CODE_KEY) == c)


def data(r):
    return _field(r[1], DATA_KEY) if DATA_KEY else r[1]


def f(name):
    """Path of a shared test file (files/, described in TEST_FILES.md)."""
    path = os.path.join(FILES, name)
    if not os.path.isfile(path):
        raise FileNotFoundError(f"test file {name} not in {FILES}")
    return path


def parallel(fns):
    """Runs the callables at the same time; returns their results in order."""
    results = [None] * len(fns)
    barrier = threading.Barrier(len(fns))

    def run(i, fn):
        barrier.wait()
        results[i] = fn()

    threads = [threading.Thread(target=run, args=(i, fn)) for i, fn in enumerate(fns)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    return results


# ── SQL (local DB) ──────────────────────────────────────────────

_PG = None


def sql(query):
    """Runs a statement; returns rows as lists of strings ('' = NULL)."""
    global _PG
    if _PG is None:
        _PG = db_env()
    out = subprocess.run([PSQL, "-w", "-X", "-t", "-A", "-F", "|", "-c", query], capture_output=True, text=True, encoding="utf-8", env=_PG)
    if out.returncode != 0:
        raise RuntimeError(out.stderr)
    return [line.split("|") for line in out.stdout.strip().splitlines() if line]


def one(query):
    rows = sql(query)
    return rows[0][0] if rows else None


# ── Results and state ───────────────────────────────────────────

def check(test_id, description, actual, expected, ok):
    RESULTS.append({"id": test_id, "description": description, "actual": str(actual), "expected": str(expected),
                    "result": "PASS" if ok else "FAIL"})
    print(f"{'PASS' if ok else 'FAIL'} {test_id:6} {description} -> {actual}" + ("" if ok else f"   (expected {expected})"), flush=True)


def save(name):
    path = os.path.join(TEST_RUN, "logs", f"{name}.json")
    json.dump(RESULTS, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{name}: {sum(r['result'] == 'PASS' for r in RESULTS)}/{len(RESULTS)} passed")


def save_state(state):
    json.dump(state, open(os.path.join(TEST_RUN, "logs", "state.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def load_state():
    try:
        return json.load(open(os.path.join(TEST_RUN, "logs", "state.json"), encoding="utf-8"))
    except Exception:
        return {}
