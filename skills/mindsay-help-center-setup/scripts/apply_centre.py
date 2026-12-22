#!/usr/bin/env python3
"""Crée (ou reprend) un centre d'aide à partir de out/document.json et out/manifest.json, et sauvegarde son BROUILLON. Ne publie jamais.

    MINDSAY_PROFILE=$HOME/.claude/mindsay/<profil>.env python3 scripts/apply_centre.py --run <slug> --name "Centre d'aide X" \
        --mode hosted|embedded --base <identifiant de la base> --out out/ [--centre <id d'un centre existant>] [--strict] [--production-ok]

Ce qu'il fait (chaque écriture est reprenable grâce au journal ~/.claude/mindsay/runs/<slug>.json, jamais un POST nu) :
  1. POST /core/admin/help-centers {name, mode}           (sauté avec --centre)
  2. PATCH du centre : baseId                              (la base doit avoir des articles diffusés sur le centre d'aide)
  3. envoi de chaque fichier du manifeste (logo, image de bandeau, polices, icônes) -> identifiants fil_
  4. remplacement de <<ARTICLE:titre>> <<SECTION:nom>> <<FILE:stem>> <<FILE_URL:stem>> dans le document
       - un article épinglé introuvable dans la base est RETIRÉ avec un avertissement (--strict : arrêt à la place)
       - une rubrique introuvable de même
  5. GET du brouillon, fusion des clés du document dans celui-ci (garde toutes les clés rendues par Mindsay), PUT avec If-Match
  6. « Nom dans Google » : PATCH /seo avec --seo-name (par défaut --name) dans la langue d'écriture de la base. Sans cela, chaque page
     porte le nom de l'ORGANISATION. Effet immédiat, sans publication.
Affiche l'identifiant du centre, l'adresse du Studio et, en mode intégré, le code d'installation.
Sur la passerelle de production (app.mindsay.io), il refuse d'écrire sans --production-ok : l'utilisateur doit avoir validé « Écrit en PRODUCTION ».
Dépend des skills frères mindsay-help-center-clone (hc_clone.py) et mindsay-api (kb.py) : python3 scripts/preflight.py le vérifie.
"""
import argparse, json, os, re, sys, unicodedata

ap = argparse.ArgumentParser()
ap.add_argument("--run", required=True)
ap.add_argument("--name", required=True)
ap.add_argument("--mode", default="hosted", choices=["hosted", "embedded"])
ap.add_argument("--base", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--centre")
ap.add_argument("--seo-name", help="nom du centre dans Google (60 caractères au plus) ; par défaut : --name")
ap.add_argument("--seo-description", help="une phrase factuelle sur le centre (160 caractères affichés)")
ap.add_argument("--strict", action="store_true")
ap.add_argument("--dry-run", action="store_true", help="lit la base et vérifie les titres/rubriques du document ; n'écrit rien dans Mindsay")
ap.add_argument("--production-ok", action="store_true", help="l'utilisateur a validé l'écriture sur la passerelle de production")
a = ap.parse_args()

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mindsay_paths as P  # noqa: E402
import doc_tools  # noqa: E402
try:  # le nom dans Google se contrôle avant d'écrire quoi que ce soit
    _seo_name = a.seo_name or a.name
    doc_tools.seo_body(_seo_name, a.seo_description, "fr")
except ValueError as e:
    P.die(str(e) + "\nCorriger --seo-name / --seo-description, puis relancer.")

_hc = P.sibling_script("mindsay-help-center-clone", os.path.join("scripts", "hc_clone.py"))
if not _hc:
    P.die("Le skill mindsay-help-center-clone (il fournit hc_clone.py) est introuvable à côté de ce skill.\n"
          "Installer le plugin « mindsay » (il contient ce skill voisin), puis : python3 scripts/preflight.py")
sys.path.insert(0, os.path.dirname(_hc))
for _f, _what in (("document.json", "le document"), ("manifest.json", "le manifeste")):
    P.need_file(os.path.join(a.out, _f), _what, "Le produire : python3 scripts/build_document.py brief.json %s" % a.out)
sys.argv = ["hc_clone.py", "--run", a.run, "noop"]
import hc_clone  # noqa: E402
kb = hc_clone.kb
if "app.mindsay.io" in kb.GATEWAY and not a.production_ok:
    P.die("Écriture refusée : la passerelle (%s) est la PRODUCTION.\n"
          "Annoncer à l'utilisateur « Écrit en PRODUCTION : <organisation> », obtenir son « Lancer », puis relancer avec --production-ok." % kb.GATEWAY)

ORIGIN = re.sub(r"/gw/api/?$", "", kb.GATEWAY.rstrip("/"))  # adresse de l'application, déduite de la passerelle du profil
norm = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s.replace(" ", " "))).strip().lower()

doc = json.load(open(os.path.join(a.out, "document.json"), encoding="utf-8"))
man = json.load(open(os.path.join(a.out, "manifest.json"), encoding="utf-8"))

# 0 droit d'administrer les centres (sans lui, tout échoue plus loin avec un 403 peu parlant)
if not a.dry_run:
    st0, r0 = kb.call("GET", "/core/admin/help-centers")
    if st0 == 403:
        P.die("La clé du profil n'a pas le droit d'administrer les centres d'aide (403 sur GET /core/admin/help-centers).\n"
              "Demander une clé qui porte ce droit (réglages Mindsay, clés d'API), la saisir en masqué dans un profil mindsay-api, puis relancer.\n"
              "En attendant, --dry-run vérifie le document contre la base sans rien écrire.")

# 1-3 centre, base, fichiers (rien de tout cela en --dry-run)
def _resolve(path):
    """Le manifeste donne un chemin relatif au dossier de travail ; essayer aussi à côté de out/."""
    p = os.path.expanduser(path)
    for c in ([p] if os.path.isabs(p) else [p, os.path.join(a.out, p), os.path.join(os.path.dirname(os.path.abspath(a.out)), p)]):
        if os.path.isfile(c):
            return c
    P.die("Fichier du manifeste introuvable : %s. Le récupérer : python3 scripts/fetch_assets.py assets.json assets/ (voir references/marque.md)." % path)


up = {}
if a.dry_run:
    centre = "(essai)"
    for f in man["files"]:
        up[f["stem"]] = {"id": "00000000-0000-0000-0000-000000000000", "url": "/public/assets/essai"}
else:
    centre = a.centre or kb.step("centre", "POST", "/core/admin/help-centers", {"name": a.name, "mode": a.mode.upper()})
    kb.step("centre-patch", "PATCH", "/core/admin/help-centers/%s" % centre, {"baseId": a.base})
    for f in man["files"]:
        up[f["stem"]] = hc_clone._upload_once(hc_clone._key("centre-file", centre, f["kind"], f["path"]),
                                              "/core/admin/help-centers/%s/files" % centre, {"kind": f["kind"]}, _resolve(f["path"]))

# 4 placeholders
st, secs = kb.call("GET", "/core/bases/%s/sections" % a.base)
sections = {norm(s["name"]): s["id"] for s in (secs if isinstance(secs, list) else secs.get("content", []))}
arts, page = {}, 0
while True:
    st, r = kb.call("GET", "/core/articles?baseId=%s&status=PUBLISHED&size=100&page=%d" % (a.base, page))
    for x in r["content"]:
        arts[norm(x["title"])] = x["id"]
    page += 1
    if page >= r.get("totalPages", 1):
        break
missing = []
ARTS_USED, SECS_USED = [], []


def sub_ph(node):
    if isinstance(node, dict):
        out = {}
        for k, v in node.items():
            r = sub_ph(v)
            if r is not DROP:
                out[k] = r
        # a link item whose target vanished is dropped by the parent list filter
        return out
    if isinstance(node, list):
        res = []
        for x in node:
            r = sub_ph(x)
            if r is not DROP:
                res.append(r)
        return res
    if isinstance(node, str):
        m = re.fullmatch(r"<<([A-Z_]+):([^>]*)>>", node)
        if not m:
            return node
        kind, key = m.groups()
        if kind == "ARTICLE":
            v = arts.get(norm(key))
            ARTS_USED.append(v)
        elif kind == "SECTION":
            v = sections.get(norm(key))
            SECS_USED.append(v)
        elif kind == "FILE":
            v = "fil_" + up[key]["id"].replace("-", "")
        elif kind == "FILE_URL":
            v = ORIGIN + "/gw" + up[key]["url"]
        else:
            v = None
        if v is None:
            missing.append("%s:%s" % (kind, key))
            return DROP
        return v
    return node


DROP = object()
doc = sub_ph(doc)
if missing:
    print("WARNING not found in the base (dropped):", sorted(set(missing)))
    if a.strict:
        sys.exit("--strict: fix titles/sections first")
# remove link items / pins left without a target
for c in doc.get("components", {}).values():
    s = c.get("settings", {})
    if "pins" in s:
        s["pins"] = [p for p in s["pins"] if p.get("articleId")]
    if "items" in s:
        s["items"] = [i for i in s["items"] if i.get("title") and (i.get("kind") != "article" or i.get("article")) and (i.get("kind") != "section" or i.get("section"))]

if a.dry_run:
    print("ESSAI (rien n'a été écrit) : %d article(s) et %d rubrique(s) du document résolus dans la base %s ; %d introuvable(s)."
          % (sum(1 for k in ARTS_USED if k), sum(1 for k in SECS_USED if k), a.base, len(set(missing))))
    sys.exit(1 if missing else 0)

_gone = doc_tools.prune_empty(doc)
if _gone:
    print("WARNING blocs retirés faute de contenu dans la base :", ", ".join(_gone))

# 5 draft
st, draft = kb.call("GET", "/core/admin/help-centers/%s/draft" % centre)
if st != 200:
    sys.exit("GET draft failed: %s %s" % (st, draft))
merged = draft["document"]
for k in ("theme", "components", "componentOrder", "pages", "files", "code", "embed", "chrome"):
    if k in doc:
        merged[k] = doc[k]
merged["schemaVersion"] = 2
code, payload = hc_clone._call_if_match("PUT", "/core/admin/help-centers/%s/draft" % centre, draft["revision"], merged)
if code != 200:
    sys.exit("save failed: HTTP %s %s" % (code, json.dumps(payload)[:600]))
print("DRAFT SAVED. centre:", centre)
print("Studio:", "%s/fr/help-center-studio/%s/general" % (ORIGIN, centre))
if a.mode == "embedded":
    print('install code:\n<div data-mindsay-aide="%s"></div>\n<script async src="%s/aide/v1/aide.js"></script>' % (centre, ORIGIN))

# 6 nom dans Google (langue d'écriture de la base ; les autres langues sont traduites par Mindsay)
st, langs = kb.call("GET", "/core/bases/%s/languages" % a.base)
_lang = (langs.get("defaultLanguage") if st == 200 and isinstance(langs, dict) else None) or "fr"
kb.step("centre-seo", "PATCH", "/core/admin/help-centers/%s/seo" % centre, doc_tools.seo_body(_seo_name, a.seo_description, _lang))
print("Nom dans Google réglé (%s) : %s" % (_lang, _seo_name))
