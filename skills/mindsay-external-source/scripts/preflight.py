#!/usr/bin/env python3
"""Étape 0 du skill mindsay-external-source : vérifie chaque prérequis et dit quoi faire s'il manque.

    python3 scripts/preflight.py          # contrôle
    python3 scripts/preflight.py --json   # sortie lisible par un programme

Une ligne par prérequis :  ✅ prêt · ❌ « manque X → la commande » (bloquant) · ℹ️ conseil (jamais bloquant).
Code de sortie : 0 si rien ne bloque, 1 sinon. Ne contacte aucun serveur, n'écrit rien, n'affiche jamais une clé.
Bibliothèque standard seulement, Python 3.9 ou plus.
"""
import glob
import json
import os
import sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")


def profil_ok(path):
    d = {}
    try:
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                d["MINDSAY_KEY" if k.strip() == "MINDSAY_API_KEY" else k.strip()] = v.strip()
    except OSError:
        return None
    return d if d.get("MINDSAY_KEY") else None


def check_python():
    v = sys.version_info
    return ("ok", "Python %d.%d" % v[:2], None) if v >= (3, 9) else ("bloquant", "Python %d.%d trop ancien (3.9 ou plus)" % v[:2], "brew install python")


def check_kb():
    for c in (os.environ.get("MINDSAY_API_DIR"), os.path.join(SKILL, "..", "mindsay-api", "scripts"), os.path.join(HOME, ".claude", "skills", "mindsay-api", "scripts")):
        if c and os.path.isfile(os.path.join(c, "kb.py")):
            return "ok", "mindsay-api trouvé (%s)" % os.path.normpath(c), None
    return "bloquant", "manque le skill mindsay-api", "installer le plugin « mindsay » : il contient mindsay-api et ce skill côte à côte"


def check_profil():
    if os.environ.get("MINDSAY_KEY"):
        gw = os.environ.get("MINDSAY_GATEWAY", "https://app.mindsay.io/gw/api")
        return "ok", "clé d'API dans l'environnement (%s)" % ("PRODUCTION" if "app.mindsay.io" in gw else "passerelle de test"), None
    chosen = os.environ.get("MINDSAY_PROFILE")
    if chosen and not os.path.isfile(os.path.expanduser(chosen)):
        return "bloquant", "MINDSAY_PROFILE pointe vers un fichier absent (%s)" % chosen, "unset MINDSAY_PROFILE, ou créer le fichier de profil"
    trouves = []
    for f in [os.path.join(HOME, ".config", "mindsay", ".env")] + sorted(glob.glob(os.path.join(HOME, ".claude", "mindsay", "*.env"))):
        d = profil_ok(f)
        if d:
            env = "PRODUCTION" if "app.mindsay.io" in d.get("MINDSAY_GATEWAY", "app.mindsay.io") else "passerelle de test"
            trouves.append(" · ".join(x for x in (os.path.basename(f)[:-4] or "clé par défaut", d.get("MINDSAY_ORG_NAME"), env) if x))
    if trouves:
        return "ok", "clé d'API : " + " | ".join(trouves), None
    return "bloquant", "aucune clé d'API Mindsay", "créez la clé dans Mindsay (Paramètres › Intégrations › Clés API), puis écrivez vous-même MINDSAY_API_KEY=msk_… dans ~/.config/mindsay/.env (jamais dans la conversation)"


def check_contrat():
    c = os.path.join(SKILL, "..", "mindsay-api", "references", "contract", "core.yaml")
    if os.environ.get("MINDSAY_CONTRACT_DIR") and os.path.isfile(os.path.join(os.path.expanduser(os.environ["MINDSAY_CONTRACT_DIR"]), "core.yaml")):
        return "ok", "contrat de l'API lu dans MINDSAY_CONTRACT_DIR", None
    if os.path.isfile(c):
        try:
            if "/external-sources" in open(c, encoding="utf-8").read():
                return "ok", "contrat de l'API : copie fournie avec mindsay-api (sources externes comprises)", None
        except OSError:
            pass
        return "info", "le contrat de mindsay-api ne contient pas les sources externes (version ancienne)", "mettre à jour le plugin"
    return "info", "contrat de l'API introuvable (le skill marche sans, les règles sont dans references/reglages.md)", None


def check_navigateur():
    return "info", "pour trouver le sélecteur d'un bandeau ou d'un menu : Chrome et l'extension Claude (ou le navigateur intégré) ouvrent la page et montrent l'élément", None


def run():
    checks = [("python", check_python()), ("mindsay-api", check_kb()), ("profil", check_profil()), ("contrat", check_contrat()), ("navigateur", check_navigateur())]
    return [{"nom": n, "etat": s, "message": m, "commande": c} for n, (s, m, c) in checks]


def main(argv):
    res = run()
    if "--json" in argv:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for r in res:
            print("%s %s : %s" % ({"ok": "✅", "bloquant": "❌", "info": "ℹ️ "}[r["etat"]], r["nom"], r["message"]))
            if r["commande"] and r["etat"] != "ok":
                print("     → %s" % r["commande"])
    return 1 if any(r["etat"] == "bloquant" for r in res) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
