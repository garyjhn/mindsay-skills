#!/usr/bin/env python3
"""Validates draft-document.json against the REAL contract (core.yaml, HelpCenterDocumentDTO) and the
engine's rules, offline, no network. Usage : python3 scripts/validate_document.py out/document.json [--contrat-test]

What it checks
  1. Placeholders: every <<...>> is one of the known kinds; each is replaced by a well-formed value
     (uuid, fil_<32 hex>, https URL) so the document can be checked as if it were final.
  2. The document walks the contract schema: closed objects (additionalProperties: false) refuse an
     unknown key, required keys, enums, patterns, min/max lengths and numbers, maxItems, maxProperties,
     uuid format, nullable.
  3. Rules the contract states in prose / the engine enforces: component keys match ^blc_[A-Za-z0-9]{1,40}$,
     every id a page lists exists in `components`, componentOrder is a permutation of the keys, pins are
     unique per component (<= 50), custom page slugs are unique and not reserved, links point to a page
     that exists, <= 4 fonts, every theme font / hero image / link icon is declared in `files`, sections
     and articles are placeholders only (no raw uuid).
  4. Size: whole document < 1 MB; code.css <= 102 400 characters AND bytes (Mindsay counts bytes).
  5. code.css (same rules as the Studio): no '<', no backslash outside a string, no @import, only the
     at-rules media / supports / container / font-face / keyframes, url() only to /public/assets/<id>,
     every selector starts with .mindsay-centre, balanced braces; plus the project rule: only PUBLIC names
     (.mindsay-* classes and --mindsay-* variables of engine/public-names.ts, or .mindsay-nom-<styleName>
     of a component of this document), no internal `._x` class.
Exit code 0 = all good, 1 = at least one error.
"""
import json, os, re, sys, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mindsay_paths as P  # noqa: E402

args = [x for x in sys.argv[1:] if not x.startswith("--")]
TEST = "--contrat-test" in sys.argv
DOC = args[0] if args else os.path.join(HERE, "draft-document.json")
if not os.path.isfile(DOC):
    P.die("Document introuvable : %s\nLe produire d'abord : python3 scripts/build_document.py brief.json out/  (puis relancer sur out/document.json)." % DOC)
try:
    import yaml  # noqa: F401
except ImportError:
    P.die("PyYAML manque. Installer : python3 -m pip install --user -r %s" % os.path.join(HERE, "requirements.txt"))
# Le dossier du contrat : MINDSAY_CONTRACT_DIR, sinon la copie fournie avec mindsay-api.
_dir = P.TEST_CONTRACT_DIR if TEST else P.find_contract()
if not _dir or not os.path.isdir(_dir):
    P.die(P.CONTRACT_HELP)
if _dir == P.TEST_CONTRACT_DIR:
    print("ATTENTION : contrat de test réduit (réservé aux tests automatiques).")
elif P.contract_kind(_dir) == "fourni":
    print("Contrat utilisé : la copie fournie avec mindsay-api.")
CONTRACT = os.path.join(_dir, P.CONTRACT_REL)
PUBLIC_NAMES = os.path.join(_dir, P.NAMES_REL)

errors, notes = [], []
def err(path, msg): errors.append("%s: %s" % (path or "$", msg))

# ---------------------------------------------------------------------------- 1. placeholders
PH = re.compile(r"<<([A-Z_]+)(?::([^>]*))?>>")
def fake_uuid(kind, key): return str(uuid.uuid5(uuid.NAMESPACE_URL, "hc/%s/%s" % (kind, key)))
def subst(m):
    kind, key = m.group(1), m.group(2) or ""
    if kind in ("ARTICLE", "SECTION"): return fake_uuid(kind, key)
    if kind in ("BASE_ID", "CENTRE_ID"): return fake_uuid(kind, key)
    if kind == "FILE": return "fil_" + fake_uuid("FILE", key).replace("-", "")
    if kind == "FILE_URL": return "https://app.mindsay.io/public/assets/" + fake_uuid("FILE", key)
    return m.group(0)
raw = open(DOC, encoding="utf-8").read()
try:
    json.loads(raw)
except ValueError as e:
    P.die("%s n'est pas du JSON valide (%s). Regénérer : python3 scripts/build_document.py brief.json out/" % (DOC, e))
found = {}
for m in PH.finditer(raw):
    found.setdefault(m.group(1), set()).add(m.group(2) or "")
for k in found:
    if k not in ("ARTICLE", "SECTION", "FILE", "FILE_URL", "BASE_ID", "CENTRE_ID"):
        err("placeholders", "unknown placeholder kind <<%s>>" % k)
notes.append("placeholders: " + ", ".join("%s x%d" % (k, len(v)) for k, v in sorted(found.items())))
doc = json.loads(PH.sub(subst, raw))
if PH.search(json.dumps(doc)): err("placeholders", "a placeholder is left after substitution")

# ---------------------------------------------------------------------------- 2. contract walk
import yaml
spec = yaml.safe_load(open(CONTRACT, encoding="utf-8"))
SCHEMAS = spec["components"]["schemas"]
def resolve(s):
    while isinstance(s, dict) and "$ref" in s:
        s = SCHEMAS[s["$ref"].rsplit("/", 1)[1]]
    return s
UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
def walk(v, s, path):
    s = resolve(s)
    if s is None: return
    if v is None:
        if not s.get("nullable"): err(path, "null not allowed")
        return
    t = s.get("type")
    if "enum" in s and v not in s["enum"]: err(path, "%r not in enum %s" % (v, s["enum"]))
    if t == "object":
        if not isinstance(v, dict): return err(path, "expected object")
        for r in s.get("required", []):
            if r not in v: err(path, "missing required key %r" % r)
        props = s.get("properties", {})
        ap = s.get("additionalProperties", True)
        if "maxProperties" in s and len(v) > s["maxProperties"]: err(path, "%d properties > maxProperties %d" % (len(v), s["maxProperties"]))
        for k, x in v.items():
            if k in props: walk(x, props[k], path + "." + k)
            elif ap is False: err(path, "unknown key %r in a closed object" % k)
            elif isinstance(ap, dict): walk(x, ap, path + "." + k)
    elif t == "array":
        if not isinstance(v, list): return err(path, "expected array")
        if "maxItems" in s and len(v) > s["maxItems"]: err(path, "%d items > maxItems %d" % (len(v), s["maxItems"]))
        if "minItems" in s and len(v) < s["minItems"]: err(path, "%d items < minItems %d" % (len(v), s["minItems"]))
        for i, x in enumerate(v): walk(x, s.get("items", {}), "%s[%d]" % (path, i))
    elif t == "string":
        if not isinstance(v, str): return err(path, "expected string")
        if "maxLength" in s and len(v) > s["maxLength"]: err(path, "length %d > maxLength %d" % (len(v), s["maxLength"]))
        if "minLength" in s and len(v) < s["minLength"]: err(path, "length %d < minLength %d" % (len(v), s["minLength"]))
        if "pattern" in s and not re.search(s["pattern"], v): err(path, "%r does not match %s" % (v[:60], s["pattern"]))
        if s.get("format") == "uuid" and not UUID_RE.match(v): err(path, "%r is not a uuid" % v[:40])
    elif t == "integer":
        if isinstance(v, bool) or not isinstance(v, int): return err(path, "expected integer")
        if "minimum" in s and v < s["minimum"]: err(path, "%d < minimum %d" % (v, s["minimum"]))
        if "maximum" in s and v > s["maximum"]: err(path, "%d > maximum %d" % (v, s["maximum"]))
    elif t == "boolean":
        if not isinstance(v, bool): err(path, "expected boolean")
walk(doc, SCHEMAS["HelpCenterDocumentDTO"], "$")

# ---------------------------------------------------------------------------- 3. prose / engine rules
BLC = re.compile(r"^blc_[A-Za-z0-9]{1,40}$")
comps = doc.get("components", {})
for k in comps:
    if not BLC.match(k): err("components", "key %r does not match ^blc_[A-Za-z0-9]{1,40}$" % k)
if len(comps) > 200: err("components", "more than 200 components")
order = doc.get("componentOrder")
if order is not None and (sorted(order) != sorted(comps) or len(set(order)) != len(order)):
    err("componentOrder", "must list every component key exactly once")
pages = doc.get("pages", {})
def listed(ids, where):
    for i in ids or []:
        if i not in comps: err(where, "lists %r which is not in `components`" % i)
listed(pages.get("home", {}).get("components"), "pages.home.components")
custom = pages.get("custom", [])
if 1 + len(custom) > 50: err("pages", "more than 50 pages")
slugs, ids = set(), set()
RESERVED = re.compile(r"^(s|section|article|search|md|share-card|home|sitemaps|section-.*|article-.*|\d+(-.*)?)$")
for i, p in enumerate(custom):
    listed(p.get("components"), "pages.custom[%d].components" % i)
    if p["slug"] in slugs: err("pages.custom[%d]" % i, "duplicate slug %r" % p["slug"])
    if RESERVED.match(p["slug"]): err("pages.custom[%d]" % i, "reserved slug %r" % p["slug"])
    slugs.add(p["slug"]); ids.add(p["id"])
inner = pages.get("internal", {})
listed(inner.get("top"), "pages.internal.top")
listed(inner.get("article", {}).get("slots", {}).get("below"), "pages.internal.article.slots.below")
listed(inner.get("article", {}).get("slots", {}).get("aside"), "pages.internal.article.slots.aside")
ml = inner.get("menuLink")
if ml and ml["page"] != "home" and ml["page"] not in ids: err("pages.internal.menuLink", "page %r is not a custom page of the document" % ml["page"])
files = {f["id"]: f for f in doc.get("files", [])}
if len(doc.get("theme", {}).get("fonts", [])) > 4: err("theme.fonts", "more than 4 fonts")
def need_file(ref, kinds, where):
    f = ref[len("file:"):] if isinstance(ref, str) and ref.startswith("file:") else ref
    if f not in files: err(where, "%r is not declared in files[]" % f)
    elif files[f]["kind"] not in kinds: err(where, "%r is a %s, expected %s" % (f, files[f]["kind"], "/".join(kinds)))
for i, f in enumerate(doc.get("theme", {}).get("fonts", [])): need_file(f["file"], ("font",), "theme.fonts[%d].file" % i)
for tk in ("fontHeading", "fontBody"):
    v = doc.get("theme", {}).get("tokens", {}).get(tk)
    if v and str(v).startswith("file:"): need_file(v, ("font",), "theme.tokens." + tk)  # a plain family name (list font) is allowed
def check_hero(h, where):
    if h and h.get("bgType") == "image": need_file(h.get("bgImage"), ("image",), where + ".bgImage")
check_hero(pages.get("home", {}).get("hero"), "pages.home.hero")
for i, p in enumerate(custom): check_hero(p.get("hero"), "pages.custom[%d].hero" % i)
for cid, c in comps.items():
    s = c.get("settings", {})
    if c["type"] == "articles":
        pins = s.get("pins", [])
        if len(pins) > 50: err(cid, "more than 50 pins")
        if len({p["articleId"] for p in pins}) != len(pins): err(cid, "an article is pinned twice")
        if s.get("mode") == "manual" and not pins: err(cid, "manual mode without pins draws nothing")
    if c["type"] == "sections":
        sid = s.get("sectionIds", [])
        if len(set(sid)) != len(sid): err(cid, "a section is listed twice")
        if not 1 <= s.get("columns", 2) <= 4: err(cid, "columns must be 1..4")
    if c["type"] == "links":
        for j, it in enumerate(s.get("items", [])):
            if it.get("kind") in ("article", "section") and not it.get(it["kind"]): err("%s.items[%d]" % (cid, j), "a %s link must carry its target under the key %r (not %sId), otherwise it is drawn as plain text" % (it["kind"], it["kind"], it["kind"]))
            if it.get("kind") == "page" and it["page"] != "home" and it["page"] not in ids: err("%s.items[%d]" % (cid, j), "page %r does not exist" % it["page"])
            for ik in ("icon", "iconHover"):
                if it.get(ik): need_file(it[ik], ("image", "icon"), "%s.items[%d].%s" % (cid, j, ik))
    if c["type"] == "contact":
        for ch in s.get("channels", []):
            if not re.match(r"^(https://\S+|mailto:\S+|tel:[+\d ().-]{3,25})?$", ch.get("href", "")) or len(ch.get("href", "")) > 2048: err(cid, "channel href refused by Mindsay")
for f in files.values():
    if f.get("size") is not None and f["size"] <= 0: err("files", "size must be > 0")

# ---------------------------------------------------------------------------- 4. size
size = len(raw.encode("utf-8"))
if size >= 1024 * 1024: err("$", "document is %d bytes, must stay under 1 MB" % size)
css = doc.get("code", {}).get("css", "")
if len(css) > 102400 or len(css.encode("utf-8")) > 102400: err("code.css", "%d chars / %d bytes > 102400" % (len(css), len(css.encode("utf-8"))))
if doc.get("code", {}).get("js"): err("code.js", "JavaScript is refused at publication in V1 (HELP_CENTER_CODE_JS_NOT_ALLOWED)")
notes.append("size: document %d bytes, code.css %d chars / %d bytes" % (size, len(css), len(css.encode("utf-8"))))

# ---------------------------------------------------------------------------- 5. code.css
def check_css(css):
    if "<" in re.sub(r"/\*.*?\*/", "", css, flags=re.S): err("code.css", "a '<' outside a comment (closes the <style> tag)")
    body = re.sub(r"/\*.*?\*/", " ", css, flags=re.S)
    # backslash outside strings
    no_str = re.sub(r'"(?:[^"\\\n]|\\.)*"|\'(?:[^\'\\\n]|\\.)*\'', '""', body)
    if "\\" in no_str: err("code.css", "a backslash outside a quoted string")
    if re.search(r"@import", body, re.I): err("code.css", "@import is refused")
    for at in re.findall(r"@([\w-]+)", no_str):
        if at.lower() not in ("media", "supports", "container", "font-face", "keyframes", "-webkit-keyframes"):
            err("code.css", "at-rule @%s is refused by Mindsay" % at)
    for u in re.findall(r"url\(\s*([\"']?)(.*?)\1\s*\)", body, re.I):
        if not re.match(r"^(?:https?:)?(?://[^/\s\"'()\\]+)?/public/assets/[A-Za-z0-9-]+$", u[1].strip()):
            err("code.css", "url(%s) is not a centre file (/public/assets/<id>)" % u[1][:60])
    depth = 0
    for ch in no_str:
        depth += (ch == "{") - (ch == "}")
        if depth < 0: break
    if depth != 0: err("code.css", "unbalanced braces")
    # selectors: every style rule's selector list starts with .mindsay-centre
    selectors = []
    stack = []; buf = ""
    for ch in no_str:
        if ch == "{":
            prelude = buf.strip(); buf = ""
            stack.append(prelude)
            if not prelude.startswith("@") and (len(stack) == 1 or stack[-2].startswith("@")) : selectors.append(prelude)
        elif ch == "}":
            if stack: stack.pop()
            buf = ""
        elif ch == ";" and not stack: buf = ""
        else: buf += ch
    def split_top(s):
        out, d, cur = [], 0, ""
        for c in s:
            d += (c in "([") - (c in ")]")
            if c == "," and d == 0: out.append(cur.strip()); cur = ""
            else: cur += c
        out.append(cur.strip()); return out
    n_sel = 0
    for lst in selectors:
        for sel in split_top(lst):
            n_sel += 1
            if not re.match(r"^\.mindsay-centre(?![\w-])", sel): err("code.css", "selector does not start with .mindsay-centre: %s" % sel[:80])
    # public names only
    pub = open(PUBLIC_NAMES, encoding="utf-8").read()
    public = set(re.findall(r"mindsay-[a-z0-9-]+", pub))
    named = {"mindsay-nom-" + c["styleName"] for c in comps.values() if c.get("styleName")}
    for m in sorted(set(re.findall(r"\.(mindsay-[a-z0-9-]+)", no_str))):
        if m not in public and m not in named and not m.startswith("mindsay-bloc--"): err("code.css", "class .%s is not a public name" % m)
    for m in sorted(set(re.findall(r"(--[a-z0-9-]+)", no_str))):
        if not m.startswith("--mindsay-") or m[2:] not in public: err("code.css", "custom property %s is not a public variable" % m)
    for m in sorted(set(re.findall(r"\.(_[A-Za-z0-9_-]+)", no_str))): err("code.css", "internal class .%s must not be used" % m)
    notes.append("code.css: %d rules, %d selectors, all on public names" % (len(selectors), n_sel))
check_css(css)

# ---------------------------------------------------------------------------- report
for n in notes: print("  ok  " + n)
if errors:
    print("\nÉCHEC : %d erreur(s)" % len(errors))
    for e in errors: print("  - " + e)
    sys.exit(1)
print("\nPASS : le document est valide contre le contrat (HelpCenterDocumentDTO, schemaVersion 2) et les règles du moteur ci-dessus.")
