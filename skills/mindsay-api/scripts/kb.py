"""
Mindsay Knowledge API client: the transport layer shared by the Mindsay skills.

The key comes from a private file, never from the command line. First match wins:
    1. MINDSAY_KEY already in the environment
    2. the profile named by MINDSAY_PROFILE
    3. ~/.claude/mindsay/default.env
    4. ~/.config/mindsay/.env   (shared with the mindsay-knowledge-base skill)

    python kb.py whoami
    python kb.py get  /core/bases
    python kb.py post /core/bases '{"name":"X","icon":"BookOpen"}'
    python kb.py put  /core/articles/<id>/publish
    python kb.py diffuse <articleId> [CHANNEL ...]     # review -> publish -> channels
    python kb.py md2tiptap article.md                  # markdown -> Tiptap doc JSON

Import it instead when scripting a batch:

    from kb import call, step, md_to_tiptap
"""

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request



def _load_profile():
    """Fill the environment from the default profile when no key was exported.

    All-or-nothing: an exported MINDSAY_KEY means "another key", and borrowing the
    profile's tenant or gateway for it would aim a foreign key at the wrong org.
    """
    if os.environ.get("MINDSAY_KEY"):
        return
    home = os.path.expanduser("~")
    path = os.environ.get("MINDSAY_PROFILE")
    if not path:
        candidates = (os.path.join(home, ".claude", "mindsay", "default.env"),
                      os.path.join(home, ".config", "mindsay", ".env"))
        path = next((p for p in candidates if os.path.exists(p)), "")
    if not os.path.exists(path):
        return
    alias = {"MINDSAY_API_KEY": "MINDSAY_KEY", "MINDSAY_TENANT_ID": "MINDSAY_TENANT"}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                name, value = line.split("=", 1)
                name = name.strip()
                os.environ[alias.get(name, name)] = value.strip().strip("\"'")


_load_profile()
GATEWAY = os.environ.get("MINDSAY_GATEWAY", "https://app.mindsay.io/gw/api")
MANIFEST_PATH = os.environ.get("MINDSAY_MANIFEST", "manifest.json")

# Transient only. A 400/403/409 is a business answer — retrying it just repeats the
# mistake, and retrying a POST that actually succeeded creates duplicates.
RETRYABLE = (429, 502, 503, 504)


def _headers(req, with_tenant=True):
    key = os.environ.get("MINDSAY_KEY")
    if not key:
        sys.exit("Aucune clé d'API trouvée. Créez-la dans Mindsay (Paramètres › Intégrations › Clés API), puis "
                 "écrivez MINDSAY_API_KEY=msk_… dans ~/.config/mindsay/.env")
    req.add_header("X-Api-Key", key)
    tenant = os.environ.get("MINDSAY_TENANT")
    if with_tenant and not tenant:
        # The key alone resolves its organisation, so nobody has to look the id up.
        status, company = call("GET", "/rbac/company", with_tenant=False)
        if status == 200 and isinstance(company, dict) and company.get("id"):
            tenant = os.environ["MINDSAY_TENANT"] = company["id"]
    if with_tenant and tenant:
        req.add_header("X-Tenant-Id", tenant)


_ALLOWED_HOST = urllib.parse.urlparse(GATEWAY).netloc


def _url(path):
    """Build the absolute URL, surviving Git Bash's POSIX-path mangling.

    On Windows, MSYS rewrites any argument starting with `/` into a Windows path, so
    `/core/bases` reaches us as `C:/Program Files/Git/core/bases`. Anchoring on the
    service segment recovers the intent and also accepts `core/bases` unprefixed.

    An absolute URL is accepted only when it points at the configured gateway. `call()`
    attaches `X-Api-Key` to whatever comes back from here, so returning an arbitrary URL
    unchecked sent a live tenant key, in cleartext headers, to any host that reached this
    function — a `next`/`self` link followed out of a response body, or a path pasted from
    a doc. The docstring's promise that the key never lands in shell history is worth
    nothing if the transport will hand it to a third party.
    """
    if re.match(r"^https?://", path):
        host = urllib.parse.urlparse(path).netloc
        if host != _ALLOWED_HOST:
            sys.exit(f"refusing to send MINDSAY_KEY to {host} (gateway is {_ALLOWED_HOST})")
        return path
    for service in ("core/", "rbac/", "public/", "auth/"):
        idx = path.find("/" + service)
        if idx != -1:
            return f"{GATEWAY}{path[idx:]}"
        if path.startswith(service):
            return f"{GATEWAY}/{path}"
    return f"{GATEWAY}{path if path.startswith('/') else '/' + path}"


# Ceiling on an upstream-supplied `Retry-After`. Same reasoning as MAX_RATE_LIMIT_WAIT_MS
# in api-client.ts: the header is not ours, and honouring `Retry-After: 86400` literally
# parks the process for a day mid-batch.
MAX_RETRY_WAIT = 60


def _retry_after(header, attempt):
    """Seconds to wait, from `Retry-After` when it is usable and sane.

    RFC 9110 §10.2.3 allows an HTTP-date as well as delta-seconds, and `int()` on
    `Wed, 21 Oct 2026 07:28:00 GMT` raises straight out of `call()` — contradicting its
    "never raises on an HTTP error" contract and aborting a `step()` batch part-way. An
    unparseable value falls back to the exponential backoff rather than killing the run.
    """
    fallback = 2 ** (attempt + 1)
    try:
        wait = int(header)
    except (TypeError, ValueError):
        return fallback
    return min(max(wait, 0), MAX_RETRY_WAIT)


def call(method, path, body=None, tries=4, with_tenant=True):
    """One gateway call. `path` starts at the service: /core/... or /rbac/...

    Returns (status, parsed_body_or_text). Never raises on an HTTP error — the caller
    decides what a 403 or 409 means, which differs per endpoint.
    """
    url = _url(path)
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, method=method)
        _headers(req, with_tenant)
        if data:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read().decode()
                return resp.status, (json.loads(raw) if raw.strip() else None)
        except urllib.error.HTTPError as err:
            raw = err.read().decode()
            if err.code in RETRYABLE and attempt < tries - 1:
                wait = _retry_after(err.headers.get("Retry-After"), attempt)
                print(f"  {err.code} on {path} — retry in {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            try:
                return err.code, json.loads(raw)
            except ValueError:
                return err.code, raw
        except urllib.error.URLError as err:
            if attempt < tries - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            return 0, str(err)
        except Exception as err:  # malformed URL, bad JSON in the response, …
            return 0, f"{type(err).__name__}: {err}"
    return 0, "retries exhausted"


# ── Idempotency ───────────────────────────────────────────────────
def _load():
    if os.path.exists(MANIFEST_PATH):
        with open(MANIFEST_PATH, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def step(key, method, path, body=None, expect=(200, 201, 204)):
    """Run a call at most once per `key`, ever. Re-running the script is free.

    A network timeout after a successful POST is the failure mode this exists for:
    without the manifest, the retry creates a second base.
    """
    manifest = _load()
    if key in manifest:
        return manifest[key]
    status, payload = call(method, path, body)
    if status not in expect:
        sys.exit(f"FAIL {key}: HTTP {status} {json.dumps(payload)[:400]}")
    value = payload.get("id") if isinstance(payload, dict) and "id" in payload else True
    manifest = _load()
    manifest[key] = value
    with open(MANIFEST_PATH, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
    time.sleep(0.3)
    return value


# ── Publication ───────────────────────────────────────────────────
def diffuse(article_id, channels=("INTERNAL_AGENTS",), label=None, locales=None):
    """DRAFT -> IN_REVIEW -> PUBLISHED -> diffused.

    `publish` alone is not enough. Both other calls are mandatory:
    `publish` rejects a DRAFT with INVALID_STATUS_TRANSITION, and an article with no
    channel is published but renders nowhere. Channels are also wiped whenever the
    article leaves PUBLISHED, so republishing means re-running this whole function.
    """
    label = label or f"article:{article_id}"
    # publish needs a JSON body (no body → 415, `{}` → 400 "locales: size must be
    # between 1 and 50"), so name the locales: the writing language plus `locales`.
    status, art = call("GET", f"/core/articles/{article_id}")
    if status != 200:
        sys.exit(f"FAIL {label}: GET article HTTP {status}")
    langs = [art["sourceLocale"]] + [l for l in (locales or ()) if l != art["sourceLocale"]]
    for suffix, method, path, body in (
        ("review", "PUT", f"/core/articles/{article_id}/submit-review", None),
        ("publish", "PUT", f"/core/articles/{article_id}/publish", {"locales": langs}),
        ("channels", "PUT", f"/core/articles/{article_id}/channels", {"channels": list(channels)}),
    ):
        # publish answers 200, or 207 with one result per locale; the others 204.
        step(f"{label}:{suffix}", method, path, body, expect=(200, 204, 207))
    # A 207 can carry a skipped locale: say what is still offline instead of assuming.
    status, live = call("GET", f"/core/articles/{article_id}")
    if status == 200 and live.get("status") != "PUBLISHED":
        sys.exit(f"FAIL {label}: the article is still {live.get('status')}")


# ── Markdown -> Tiptap ────────────────────────────────────────────
_INLINE = re.compile(
    r"(\*\*.+?\*\*|__.+?__|\*.+?\*|(?<!\w)_[^_]+_(?!\w)|`[^`]+`|\[[^\]]+\]\([^)]+\))", re.S
)


def _inline(text):
    """Split a line into Tiptap text nodes, honouring bold / italic / code / link."""
    out = []
    for part in _INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") or part.startswith("__"):
            out.append({"type": "text", "text": part[2:-2], "marks": [{"type": "bold"}]})
        elif part.startswith("`"):
            out.append({"type": "text", "text": part[1:-1], "marks": [{"type": "code"}]})
        elif part.startswith("["):
            label, href = re.match(r"\[([^\]]+)\]\(([^)]+)\)", part).groups()
            out.append({
                "type": "text", "text": label,
                "marks": [{"type": "link", "attrs": {"href": href}}],
            })
        elif part.startswith(("*", "_")) and len(part) > 2:
            out.append({"type": "text", "text": part[1:-1], "marks": [{"type": "italic"}]})
        else:
            out.append({"type": "text", "text": part})
    return out or [{"type": "text", "text": text}]


def md_to_tiptap(md):
    """Markdown subset -> Tiptap `doc`. Covers what a KB article actually uses:
    headings, paragraphs, bullet/ordered lists, blockquote, fenced code, hr."""
    nodes, lines, i = [], md.splitlines(), 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
        elif line.startswith("```"):
            lang, buf = line[3:].strip(), []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            node = {"type": "codeBlock", "content": [{"type": "text", "text": "\n".join(buf)}]}
            if lang:
                node["attrs"] = {"language": lang}
            nodes.append(node)
        elif re.match(r"^#{1,6} ", line):
            level = len(line) - len(line.lstrip("#"))
            nodes.append({
                "type": "heading", "attrs": {"level": level},
                "content": _inline(line[level:].strip()),
            })
            i += 1
        elif re.match(r"^(-{3,}|\*{3,})$", line.strip()):
            nodes.append({"type": "horizontalRule"})
            i += 1
        elif re.match(r"^\s*[-*+] ", line) or re.match(r"^\s*\d+[.)] ", line):
            ordered = bool(re.match(r"^\s*\d+[.)] ", line))
            entries = []
            while i < len(lines) and lines[i].strip():
                m = re.match(r"^\s*(?:[-*+]|\d+[.)]) (.*)$", lines[i])
                if not m:
                    break
                entries.append(m.group(1))
                i += 1
            nodes.append({
                "type": "orderedList" if ordered else "bulletList",
                "content": [
                    {"type": "listItem", "content": [{"type": "paragraph", "content": _inline(e)}]}
                    for e in entries
                ],
            })
        elif line.startswith("> "):
            buf = []
            while i < len(lines) and lines[i].startswith("> "):
                buf.append(lines[i][2:])
                i += 1
            nodes.append({
                "type": "blockquote",
                "content": [{"type": "paragraph", "content": _inline(" ".join(buf))}],
            })
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not re.match(
                r"^(#{1,6} |```|> |\s*[-*+] |\s*\d+[.)] )", lines[i]
            ):
                buf.append(lines[i].strip())
                i += 1
            nodes.append({"type": "paragraph", "content": _inline(" ".join(buf))})
    return {"type": "doc", "content": nodes}


# ── CLI ───────────────────────────────────────────────────────────
def _out(status, payload):
    print(f"HTTP {status}")
    if payload is not None:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    sys.exit(0 if 200 <= status < 300 else 1)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]

    if cmd == "whoami":
        # /rbac/company resolves the tenant from the key alone — the documented way
        # to discover X-Tenant-Id when you only hold the token.
        s1, company = call("GET", "/rbac/company", with_tenant=False)
        s2, keys = call("GET", "/rbac/api-keys/me", with_tenant=False)
        print(json.dumps({"company": company, "keys": keys}, indent=2, ensure_ascii=False))
        sys.exit(0 if s1 == 200 and s2 == 200 else 1)

    if cmd == "diffuse":
        article_id = sys.argv[2]
        channels = sys.argv[3:] or ["INTERNAL_AGENTS"]
        diffuse(article_id, channels)
        print(f"{article_id} published on {', '.join(channels)}")
        sys.exit(0)

    if cmd == "md2tiptap":
        with open(sys.argv[2], encoding="utf-8") as fh:
            print(json.dumps(md_to_tiptap(fh.read()), indent=2, ensure_ascii=False))
        sys.exit(0)

    if cmd in ("get", "post", "put", "delete"):
        path = sys.argv[2]
        body = json.loads(sys.argv[3]) if len(sys.argv) > 3 else None
        _out(*call(cmd.upper(), path, body))

    sys.exit(f"unknown command: {cmd}\n{__doc__}")


if __name__ == "__main__":
    main()
