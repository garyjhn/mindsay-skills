#!/usr/bin/env python3
"""Étape 0 : vérifie ce dont le skill a besoin et dit, pour chaque manque, la commande qui le règle.

    python3 scripts/preflight.py            # lisible
    python3 scripts/preflight.py --json     # pour un autre script
    python3 scripts/preflight.py --hors-ligne   # essai sans écriture : ne demande ni clé ni skill frère

Code de sortie : 0 = prêt, 1 = il manque au moins un prérequis bloquant. Les conseils (Chrome, gh) ne bloquent jamais.
Ne lit aucune clé : un profil est listé par son nom et son environnement, jamais par sa valeur.
"""
import argparse
import glob
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mindsay_paths as P  # noqa: E402


def check(hors_ligne):
    res = []  # (statut, nom, détail, commande)

    def add(ok, name, detail="", cmd="", blocking=True):
        res.append({"ok": bool(ok), "blocking": blocking, "name": name, "detail": detail, "cmd": cmd})

    v = sys.version_info
    add(v >= (3, 9), "Python 3.9 ou plus", "%d.%d.%d" % v[:3], "brew install python  (ou https://www.python.org/downloads/)")

    try:
        import yaml  # noqa: F401
        add(True, "PyYAML (lecture du contrat)", "installé")
    except ImportError:
        add(False, "PyYAML (lecture du contrat)", "manque", "python3 -m pip install --user -r %s" % os.path.join(P.HERE, "requirements.txt"))

    dossier = P.find_contract()
    if dossier and P.contract_kind(dossier) == "choisi":
        add(True, "Contrat du Studio", "lu dans " + dossier)
    elif dossier:
        add(True, "Contrat du Studio", "copie fournie avec mindsay-api")
    else:
        add(False, "Contrat du Studio", "introuvable", "installer le skill mindsay-api à côté de celui-ci (il fournit le contrat)", blocking=True)

    for skill, rel, why, cmd in (
        ("mindsay-api", os.path.join("scripts", "kb.py"), "lire et écrire la base", "installer ou mettre à jour les skills du plugin « mindsay »"),
        ("mindsay-help-center-clone", os.path.join("scripts", "hc_clone.py"), "écritures reprenables", "installer ou mettre à jour les skills du plugin « mindsay »"),
    ):
        p = P.sibling_script(skill, rel)
        add(p, "Skill frère %s (%s)" % (skill, why), p or "introuvable à côté de ce skill", cmd, blocking=not hors_ligne)

    home = os.path.expanduser("~")
    profils = []
    defaut = os.path.join(home, ".config", "mindsay", ".env")
    for f in ([defaut] if os.path.isfile(defaut) else []) + sorted(glob.glob(os.path.join(home, ".claude", "mindsay", "*.env"))):
        gw = "app.mindsay.io"
        try:
            for line in open(f, encoding="utf-8"):
                if line.startswith("MINDSAY_GATEWAY="):
                    gw = line.split("=", 1)[1].strip()
        except OSError:
            pass
        env = "PRODUCTION" if "app.mindsay.io" in gw else "autre passerelle"
        profils.append("%s (%s)" % (os.path.basename(f)[:-4] or "clé par défaut", env))
    envvars = bool(os.environ.get("MINDSAY_KEY"))
    add(profils or envvars, "Clé d'API de l'organisation cible",
        ", ".join(profils) if profils else ("variable MINDSAY_KEY présente" if envvars else "aucune clé trouvée"),
        "créez la clé dans Mindsay (Paramètres › Intégrations › Clés API), puis écrivez vous-même MINDSAY_API_KEY=msk_… dans ~/.config/mindsay/.env (jamais dans la conversation)",
        blocking=not hors_ligne)

    chrome = next((c for c in ("/Applications/Google Chrome.app", shutil.which("google-chrome") or "", shutil.which("chromium") or "") if c and os.path.exists(c)), "")
    add(chrome, "Chrome (lire le site du client, contrôler le rendu)",
        "installé ; l'extension se vérifie en lançant claude --chrome" if chrome else "introuvable",
        "installer Chrome puis l'extension Claude in Chrome (Chrome Web Store)", blocking=False)
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--hors-ligne", action="store_true", help="essai sans écriture dans Mindsay")
    a = ap.parse_args()
    res = check(a.hors_ligne)
    bad = [r for r in res if not r["ok"] and r["blocking"]]
    if a.json:
        print(json.dumps({"ready": not bad, "checks": res}, ensure_ascii=False, indent=2))
    else:
        for r in res:
            mark = "✅" if r["ok"] else ("❌" if r["blocking"] else "⚠️ ")
            line = "%s %s" % (mark, r["name"])
            if r["detail"]:
                line += " — " + r["detail"]
            print(line)
            if not r["ok"] and r["cmd"]:
                print("     → " + r["cmd"])
        print("\n" + ("Tout est prêt." if not bad else "Il manque %d prérequis bloquant(s) : règle-les, puis relance." % len(bad)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
