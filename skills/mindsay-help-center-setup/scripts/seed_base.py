#!/usr/bin/env python3
"""FACULTATIF : crée une base d'exemple (rubriques et articles publiés, diffusés sur le centre d'aide) pour qu'un nouveau centre ait du contenu à montrer.

    MINDSAY_PROFILE=$HOME/.claude/mindsay/<profil>.env python3 scripts/seed_base.py --run <slug> --name "Aide X" --seed seed.json [--production-ok]

seed.json : {"sections": [{"name": "Commandes", "icon": "Folder", "articles": [{"title": "...", "paragraphs": ["...", "..."]}]}]}
Écrit de VRAIS articles et les PUBLIE dans l'organisation du profil : seulement sur une organisation de démonstration, ou avec l'accord de son propriétaire ; dire que le texte est un texte d'exemple.
Reprenable (kb.step). Affiche l'identifiant de la base.
"""
import argparse, json, os, sys
ap = argparse.ArgumentParser()
ap.add_argument("--run", required=True); ap.add_argument("--name", required=True); ap.add_argument("--seed", required=True)
ap.add_argument("--lang", default="fr")
ap.add_argument("--production-ok", action="store_true")
a = ap.parse_args()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mindsay_paths as P  # noqa: E402
_hc = P.sibling_script("mindsay-help-center-clone", os.path.join("scripts", "hc_clone.py"))
if not _hc:
    P.die("Le skill mindsay-help-center-clone (hc_clone.py) est introuvable à côté de ce skill : python3 scripts/preflight.py")
sys.path.insert(0, os.path.dirname(_hc))
P.need_file(a.seed, "le fichier d'exemple", "Format : voir l'en-tête de ce script ou examples/maison-lumen/seed.json")
sys.argv = ["hc_clone.py", "--run", "seed-" + a.run, "noop"]
import hc_clone  # noqa: E402
kb = hc_clone.kb
if "app.mindsay.io" in kb.GATEWAY and not a.production_ok:
    P.die("Écriture refusée : la passerelle (%s) est la PRODUCTION. Ce script PUBLIE des articles : obtenir l'accord de l'utilisateur, puis relancer avec --production-ok." % kb.GATEWAY)
seed = json.load(open(a.seed, encoding="utf-8"))
doc = lambda ps: {"type": "doc", "content": [{"type": "paragraph", "content": [{"type": "text", "text": p}]} for p in ps]}
base = kb.step("base", "POST", "/core/bases", {"name": a.name, "icon": "BookOpen", "defaultLanguage": a.lang, "description": "Base d'exemple."})
kb.step("langs", "PUT", "/core/bases/%s/languages" % base, {"languages": [a.lang], "defaultLanguageMode": "INDEPENDENT", "defaultTranslationMode": "MANUAL"})
ids = []
for sec in seed["sections"]:
    sid = kb.step("section:" + sec["name"], "POST", "/core/bases/%s/sections" % base, {"name": sec["name"], "icon": sec.get("icon", "Folder")})
    for art in sec["articles"]:
        aid = kb.step("article:" + art["title"], "POST", "/core/articles", {"baseId": base, "sourceLocale": a.lang, "sectionId": sid, "title": art["title"], "description": "", "content": doc(art["paragraphs"])})
        ids.append((art["title"], aid))
for t, aid in ids:
    r = hc_clone._publish("publish:" + t, aid, ["HELP_CENTER", "INTERNAL_AGENTS", "EXTERNAL_CONNECTORS"], [a.lang])
    if r.get("offline"):
        print("OFFLINE", t, r["offline"])
print("base id:", base)
