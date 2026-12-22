"""Auto-test hors ligne de hc_clone.py : ni réseau ni clé, une passerelle simulée.

    python3 scripts/selftest.py      (python sous Windows)

À lancer après un pull : chaque ligne doit afficher PASS (6 lignes).
"""
import importlib.util
import io
import json
import os
import sys
import tempfile
import urllib.request

SKILL = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tmp = tempfile.mkdtemp()
os.environ["HOME"] = tmp
os.environ["USERPROFILE"] = tmp
os.environ["MINDSAY_KEY"] = "test-key"
os.environ["MINDSAY_TENANT"] = "tenant-1"
os.environ["MINDSAY_GATEWAY"] = "https://gw.example/gw/api"
sys.argv = ["hc_clone.py", "--run", "selftest", "run-log"]

spec = importlib.util.spec_from_file_location("hc", os.path.join(SKILL, "scripts", "hc_clone.py"))
hc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hc)
kb = hc.kb
assert kb.MANIFEST_PATH.endswith(os.path.join("runs", "selftest.json")), kb.MANIFEST_PATH
ok = []

# ── publish: en SKIPPED/INVALID_STATUS → retried on its own route; de NO_CONTENT → offline
calls = []
def fake_call(method, path, body=None, tries=4, with_tenant=True):
    calls.append((method, path, body))
    if method == "GET":
        return 200, {"sourceLocale": "fr"}
    if path.endswith("/articles/A1/publish"):
        return 207, {"results": [
            {"locale": "fr", "status": "PUBLISHED"},
            {"locale": "en", "status": "SKIPPED", "reason": "INVALID_STATUS"},
            {"locale": "de", "status": "SKIPPED", "reason": "NO_CONTENT"},
        ]}
    if path.endswith("/translations/en/publish"):
        return 207, {"results": [{"locale": "en", "status": "PUBLISHED"}]}
    return 204, None
kb.call = fake_call
r = hc._publish("publish:u1", "A1", ["HELP_CENTER", "INTERNAL_AGENTS", "EXTERNAL_CONNECTORS"], ["fr", "en", "de"])
assert r["live"] == ["fr", "en"], r
assert r["offline"] == [{"locale": "de", "reason": "NO_CONTENT"}], r
assert ("PUT", "/core/articles/A1/publish", {"locales": ["fr", "en", "de"]}) in calls
assert any(p.endswith("/translations/en/submit-review") for _, p, _ in calls)
assert ("PUT", "/core/articles/A1/channels", {"channels": ["HELP_CENTER", "INTERNAL_AGENTS", "EXTERNAL_CONNECTORS"]}) in calls
assert "publish:u1" not in kb._load(), "offline language must not be logged as done"
ok.append("publish: SKIPPED retried, NO_CONTENT reported, not logged as done")

# ── publish: all live → logged; rerun makes no call
calls.clear()
def all_live(method, path, body=None, tries=4, with_tenant=True):
    calls.append((method, path, body))
    if method == "GET":
        return 200, {"sourceLocale": "fr"}
    if path.endswith("/publish"):
        return 207, {"results": [{"locale": "fr", "status": "PUBLISHED"}, {"locale": "en", "status": "SKIPPED", "reason": "NOTHING_TO_PUBLISH"}]}
    return 204, None
kb.call = all_live
r = hc._publish("publish:u2", "A2", ["HELP_CENTER"], ["fr", "en"])
assert r["live"] == ["fr", "en"] and not r["offline"], r
assert kb._load()["publish:u2"]["live"] == ["fr", "en"]
n = len(calls); hc._publish("publish:u2", "A2", ["HELP_CENTER"], ["fr", "en"])
assert len(calls) == n, "rerun must not call the gateway"
ok.append("publish: complete run logged, rerun is free")

# ── step: once per key
seen = []
def creating(method, path, body=None, tries=4, with_tenant=True):
    seen.append(path); return 201, {"id": "B1"}
kb.call = creating
assert kb.step("base", "POST", "/core/bases", {"name": "X", "icon": "BookOpen"}) == "B1"
assert kb.step("base", "POST", "/core/bases", {"name": "X", "icon": "BookOpen"}) == "B1"
assert seen == ["/core/bases"], seen
ok.append("step: second call returns the stored id, no duplicate")

# ── real HTTP layer: capture requests instead of sending them
sent = []
class FakeResp(io.BytesIO):
    status = 200
    def __enter__(self): return self
    def __exit__(self, *a): return False
def fake_urlopen(req, timeout=0):
    sent.append(req)
    return FakeResp(json.dumps({"id": "F1", "url": "https://gw.example/f1.png", "revision": 4}).encode())
urllib.request.urlopen = fake_urlopen

img = os.path.join(tmp, 'logo.png'); open(img, "wb").write(b"\x89PNG fake")
out = hc._upload_once("upload:k1", "/core/admin/help-centers/C1/files", {"kind": "image"}, img)
req = sent[-1]
assert req.full_url == "https://gw.example/gw/api/core/admin/help-centers/C1/files", req.full_url
assert req.get_header("X-api-key") == "test-key" and req.get_header("X-tenant-id") == "tenant-1"
ctype = req.get_header("Content-type"); assert ctype.startswith("multipart/form-data; boundary=")
b = req.data; boundary = ctype.split("boundary=")[1].encode()
assert b'name="kind"\r\n\r\nimage\r\n' in b and b'filename="logo.png"' in b and b"\x89PNG fake" in b
assert b.endswith(b"--" + boundary + b"--\r\n")
n = len(sent); hc._upload_once("upload:k1", "/core/admin/help-centers/C1/files", {"kind": "image"}, img)
assert len(sent) == n and out["id"] == "F1"
ok.append("upload: multipart well formed, rerun free")

s, body = hc._call_if_match("PUT", "/core/admin/help-centers/C1/draft", "3", {"schemaVersion": 2})
req = sent[-1]
assert req.get_header("If-match") == '"3"' and req.get_method() == "PUT" and s == 200
assert json.loads(req.data) == {"schemaVersion": 2}
ok.append("if-match: quoted revision header, JSON body")

try:
    kb._url("https://evil.example/core/bases"); raise AssertionError("foreign host accepted")
except SystemExit:
    ok.append("gateway guard: key never sent to another host")

print("\n".join("PASS " + o for o in ok))
