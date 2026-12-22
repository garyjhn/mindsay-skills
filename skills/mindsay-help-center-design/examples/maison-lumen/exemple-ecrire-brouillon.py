#!/usr/bin/env python3
"""EXEMPLE : assembler le centre « Maison Lumen » (document + CSS + icônes), le contrôler, puis, SEULEMENT avec --ecrire, l'enregistrer en BROUILLON.
Deux directions complètes, mêmes composants : `clair` (clair éditorial, par défaut) et `nuit`.

    python3 exemple-ecrire-brouillon.py [--direction clair|nuit]   # essai : assemble, contrôle, écrit sortie-maison-lumen/ en local. Rien n'est envoyé.
    python3 exemple-ecrire-brouillon.py --ecrire --centre <id>  # enregistre le brouillon d'un centre qui existe
    python3 exemple-ecrire-brouillon.py --ecrire --creer-test   # crée un centre HÉBERGÉ de test, y écrit le brouillon
    ... --base <id de base>      résout <<ARTICLE:…>> et <<SECTION:…>> dans cette base (une référence introuvable est retirée, avec un avertissement)
    ... --supprimer              supprime le centre créé par cette exécution (jamais un centre qui existait)
    ... --oui                    obligatoire quand la passerelle est app.mindsay.io (production) : vous avez lu « Écrit en PRODUCTION »

Ce script ne publie JAMAIS : il n'appelle pas la route de publication. Il n'écrit que sur l'organisation du profil choisi
(MINDSAY_PROFILE=$HOME/.claude/mindsay/<nom>.env, ou MINDSAY_KEY / MINDSAY_TENANT / MINDSAY_GATEWAY dans l'environnement).
Dépend des skills frères mindsay-api et mindsay-help-center-clone (voir scripts/preflight.py --ecriture).
"""
import argparse
import json
import os
import re
import sys
import unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(os.path.dirname(ICI))
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import controler_document  # noqa: E402
import preparer_css  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--direction", choices=("clair", "nuit"), default="clair")
ap.add_argument("--ecrire", action="store_true")
ap.add_argument("--centre")
ap.add_argument("--creer-test", action="store_true")
ap.add_argument("--base")
ap.add_argument("--supprimer", action="store_true")
ap.add_argument("--oui", action="store_true")
ap.add_argument("--sortie", default=os.path.join(os.getcwd(), "sortie-maison-lumen"))
ap.add_argument("--nom", default="Maison Lumen (test)")
a = ap.parse_args()


def die(msg, code=2):
    print("exemple-ecrire-brouillon : " + msg, file=sys.stderr)
    sys.exit(code)


# 1. Assembler : le document et la feuille de style de la direction choisie
DIR = os.path.join(ICI, a.direction)
for f in ("document.json", "style.css"):
    if not os.path.isfile(os.path.join(DIR, f)):
        die("fichier manquant : %s (réinstaller le skill)" % os.path.join(a.direction, f))
doc = json.load(open(os.path.join(DIR, "document.json"), encoding="utf-8"))
css_brut = open(os.path.join(DIR, "style.css"), encoding="utf-8").read()
css = preparer_css.substituer(css_brut)           # identifiants de fichiers fictifs : contrôle hors ligne
fr = controler_document.trouver_contrat()
err, notes = controler_document.controler(doc, css, fr)
if not fr:
    print("avertissement : contrat non trouvé : contrôle partiel (voir python3 scripts/preflight.py)")
for n in notes:
    print("  · " + n)
if err:
    for x in err:
        print("  ✗ " + x)
    die("le document ne passe pas le contrôle : corriger avant d'écrire", 1)
doc = {k: v for k, v in doc.items() if not k.startswith("_")}
doc["code"] = {"css": css}
os.makedirs(a.sortie, exist_ok=True)
json.dump(doc, open(os.path.join(a.sortie, "document.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Contrôle : PASS (direction %s). Document assemblé : %s (CSS %d octets)" % (a.direction, os.path.join(a.sortie, "document.json"), len(css.encode())))
if not a.ecrire:
    print("Essai sans écriture : rien n'a été envoyé à Mindsay. Ajouter --ecrire pour enregistrer un brouillon.")
    sys.exit(0)

# 2. Écrire (brouillon seulement)
if not a.centre and not a.creer_test:
    die("--ecrire demande --centre <id> (centre existant) ou --creer-test (centre de test neuf)")
hc_dir = os.path.join(SKILL, "..", "mindsay-help-center-clone", "scripts")
if not os.path.isfile(os.path.join(hc_dir, "hc_clone.py")):
    die("skill frère introuvable : %s\n  → installer le plugin « mindsay » (il apporte mindsay-help-center-clone et mindsay-api)" % os.path.normpath(hc_dir))
sys.path.insert(0, hc_dir)
sys.argv = ["hc_clone.py", "--run", "maison-lumen-exemple", "noop"]
import hc_clone  # noqa: E402
kb = hc_clone.kb
prod = "app.mindsay.io" in kb.GATEWAY
print("Passerelle : %s%s" % (kb.GATEWAY, "  → Écrit en PRODUCTION (organisation du profil)" if prod else ""))
if prod and not a.oui:
    die("passerelle de production : relancer avec --oui après avoir vérifié l'organisation visée", 1)

cree = False
if a.centre:
    centre = a.centre
else:
    st, r = kb.call("POST", "/core/admin/help-centers", {"name": a.nom, "mode": "HOSTED"})
    if st == 403:
        die("403 : la clé n'a pas le droit « centre d'aide » (routes /core/admin/help-centers).\n  → demander à l'administrateur de l'organisation d'ajouter ce droit à la clé, ou utiliser un autre profil (python3 scripts/preflight.py --ecriture)", 1)
    if st not in (200, 201):
        die("création du centre refusée : HTTP %s %s" % (st, json.dumps(r)[:300]), 1)
    centre, cree = r["id"], True
    print("Centre de test créé :", centre)
try:
    if a.base:
        kb.call("PATCH", "/core/admin/help-centers/%s" % centre, {"baseId": a.base})
    # icônes : un envoi par fichier (idempotent)
    up = {}
    for fichier in sorted(os.listdir(os.path.join(DIR, "icons"))):
        stem = fichier[:-4]
        up[stem] = hc_clone._upload_once("maison-lumen:%s:%s:%s" % (centre, a.direction, stem), "/core/admin/help-centers/%s/files" % centre,
                                         {"kind": "icon"}, os.path.join(DIR, "icons", fichier))
    css = preparer_css.substituer(css_brut, {k: v["id"] for k, v in up.items()})   # les vrais identifiants des icônes
    origine = "https://app.mindsay.io" if prod else kb.GATEWAY.split("/gw")[0]
    norm = lambda s: re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s)).strip().lower()
    arts, secs = {}, {}
    if a.base:
        st, r = kb.call("GET", "/core/bases/%s/sections" % a.base)
        secs = {norm(s["name"]): s["id"] for s in (r if isinstance(r, list) else r.get("content", []))}
        page = 0
        while True:
            st, r = kb.call("GET", "/core/articles?baseId=%s&status=PUBLISHED&size=100&page=%d" % (a.base, page))
            arts.update({norm(x["title"]): x["id"] for x in r["content"]})
            page += 1
            if page >= r.get("totalPages", 1):
                break
    manque = []
    DROP = object()

    def resoudre(n):
        if isinstance(n, dict):
            return {k: v for k, v in ((k, resoudre(v)) for k, v in n.items()) if v is not DROP}
        if isinstance(n, list):
            return [v for v in (resoudre(x) for x in n) if v is not DROP]
        m = re.fullmatch(r"<<([A-Z_]+):([^>]*)>>", n) if isinstance(n, str) else None
        if not m:
            return n
        kind, cle = m.groups()
        v = {"ARTICLE": arts.get(norm(cle)), "SECTION": secs.get(norm(cle)),
             "FILE": "fil_" + up[cle]["id"].replace("-", "") if cle in up else None,
             "FILE_URL": origine + "/gw" + up[cle]["url"] if cle in up else None}.get(kind)
        if v is None:
            manque.append("%s:%s" % (kind, cle))
            return DROP
        return v
    final = resoudre(doc)
    final["code"] = {"css": css}   # la feuille avec les vrais identifiants d'icônes
    if manque:
        print("Avertissement : introuvable dans la base (retiré) :", sorted(set(manque)))
    for c in final["components"].values():
        s = c.get("settings", {})
        if "pins" in s:
            s["pins"] = [p for p in s["pins"] if p.get("articleId")]
        if "items" in s:
            s["items"] = [i for i in s["items"] if i.get("title") and (i.get("kind") not in ("article", "section", "url", "page") or i.get(i.get("kind")))]
    # un bloc qui n'affiche plus rien (tous ses articles introuvables) est retiré, avec sa place dans les pages
    vides = [cid for cid, c in final["components"].items() if (
        (c["type"] == "articles" and c["settings"].get("mode") == "manual" and not c["settings"].get("pins"))
        or (c["type"] == "sections" and not c["settings"].get("sectionIds"))
        or (c["type"] == "links" and not c["settings"].get("items")))]
    for cid in vides:
        del final["components"][cid]
    if vides:
        print("Blocs retirés faute de contenu dans la base :", vides)
        final["componentOrder"] = [i for i in final["componentOrder"] if i in final["components"]]
        final["pages"]["home"]["components"] = [i for i in final["pages"]["home"]["components"] if i in final["components"]]
        for pg in final["pages"].get("custom", []):
            pg["components"] = [i for i in pg["components"] if i in final["components"]]
    st, draft = kb.call("GET", "/core/admin/help-centers/%s/draft" % centre)
    if st != 200:
        die("lecture du brouillon impossible : HTTP %s %s" % (st, draft), 1)
    fusion = draft["document"]
    for k in ("theme", "components", "componentOrder", "pages", "files", "code", "embed", "chrome", "texts"):
        if k in final:
            fusion[k] = final[k]
    fusion["schemaVersion"] = 2
    code, p = hc_clone._call_if_match("PUT", "/core/admin/help-centers/%s/draft" % centre, draft["revision"], fusion)
    if code != 200:
        die("enregistrement du brouillon refusé : HTTP %s %s\n  409/412 = le brouillon a changé : relire, ne pas renvoyer tel quel" % (code, json.dumps(p)[:400]), 1)
    st, relu = kb.call("GET", "/core/admin/help-centers/%s/draft" % centre)
    ok = relu["document"].get("code", {}).get("css", "") == css and sorted(relu["document"].get("componentOrder", [])) == sorted(final["componentOrder"])
    print("Brouillon enregistré (révision %s), relu : %s. NON publié." % (p.get("revision"), "identique" if ok else "DIFFÉRENT"))
    # Nom dans Google : vide, le centre porterait le nom de l'organisation dans le titre de chaque page
    st, r = kb.call("PATCH", "/core/admin/help-centers/%s/seo" % centre,
                    {"seo": {"byLocale": {"fr": {"title": "Aide Maison Lumen", "description": "Livraison, retours et entretien : les réponses de Maison Lumen."}}}})
    print("Nom dans Google réglé." if st == 200 else "Nom dans Google : réglage refusé (HTTP %s), à faire à la main avant de montrer." % st)
finally:
    if a.supprimer and cree:
        st, _ = kb.call("DELETE", "/core/admin/help-centers/%s" % centre)
        print("Centre de test supprimé : HTTP", st)
