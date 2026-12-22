#!/usr/bin/env python3
"""Étape 0 du skill mindsay-help-center-design : vérifie chaque prérequis et dit quoi faire s'il manque.

    python3 scripts/preflight.py             # essai sans écriture : seul le contrat du Studio est exigé
    python3 scripts/preflight.py --ecriture  # écrire dans Mindsay : exige aussi mindsay-api, hc_clone.py et un profil
    python3 scripts/preflight.py --json      # sortie lisible par une machine

Code de sortie : 0 = prêt, 1 = il manque quelque chose d'exigé, 2 = erreur d'usage.
Ne lit jamais le contenu d'un profil de clé : seulement son nom et la ligne MINDSAY_GATEWAY.
Aucune dépendance : bibliothèque standard seule (Python 3.9 ou plus).
"""
import glob
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")
CONTRAT = "core.yaml"
NOMS = "public-names.ts"


def trouver_contrat():
    """Retourne (dossier, d'où il vient) ou (None, None) : MINDSAY_CONTRACT_DIR, sinon la copie fournie avec mindsay-api."""
    import contrat
    d, genre = contrat.trouver()
    if not d:
        return None, None
    if genre == "fourni":
        return d, "copie fournie avec mindsay-api"
    return d, "MINDSAY_CONTRACT_DIR ou ~/.claude/mindsay"


def verifier(ecriture=False):
    """Liste de dicts {nom, ok, exige, detail, commande}."""
    res = []

    def add(nom, ok, exige, detail, commande=""):
        res.append({"nom": nom, "ok": bool(ok), "exige": bool(exige), "detail": detail, "commande": commande})

    v = sys.version_info
    add("Python 3.9+", v >= (3, 9), True, "Python %d.%d.%d" % v[:3],
        "brew install python  (macOS) ou https://www.python.org/downloads/")

    dossier, src = trouver_contrat()
    if dossier:
        noms_ok = os.path.isfile(os.path.join(dossier, NOMS))
        add("Contrat du Studio", noms_ok, True,
            "%s (%s)%s" % (dossier, src, "" if noms_ok else " : fichier des noms publics introuvable, dossier incomplet"),
            "" if noms_ok else "réinstaller le skill mindsay-api")
    else:
        add("Contrat du Studio", False, True, "introuvable",
            "installer le skill mindsay-api à côté de celui-ci (il fournit le contrat)")

    kb = os.path.join(SKILL, "..", "mindsay-api", "scripts", "kb.py")
    add("Skill frère mindsay-api", os.path.isfile(kb), ecriture,
        "trouvé" if os.path.isfile(kb) else "absent : %s" % os.path.normpath(kb),
        'installer ou mettre à jour le plugin « mindsay » (il apporte mindsay-api à côté de ce skill)')

    hc = os.path.join(SKILL, "..", "mindsay-help-center-clone", "scripts", "hc_clone.py")
    add("Skill frère mindsay-help-center-clone (hc_clone.py)", os.path.isfile(hc), ecriture,
        "trouvé" if os.path.isfile(hc) else "absent : %s" % os.path.normpath(hc),
        'installer ou mettre à jour le plugin « mindsay »')

    profils = sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(HOME, ".claude", "mindsay", "*.env")))
    if os.path.isfile(os.path.join(HOME, ".config", "mindsay", ".env")):
        profils.insert(0, "clé par défaut")
    add("Clé d'API Mindsay", bool(profils), ecriture,
        ", ".join(profils) if profils else "aucune clé trouvée",
        "créez la clé dans Mindsay (Paramètres › Intégrations › Clés API), puis écrivez vous-même MINDSAY_API_KEY=msk_… dans ~/.config/mindsay/.env (jamais dans la conversation)")

    chrome = shutil.which("google-chrome") or shutil.which("chromium") or os.path.isdir("/Applications/Google Chrome.app")
    add("Navigateur Chrome (lire le site, regarder le rendu)", chrome, False,
        "présent" if chrome else "non trouvé",
        "installer Chrome, puis l'extension Claude et lancer : claude --chrome   (ou l'outil chrome-devtools)")
    add("curl (vérifier titres et liens du centre publié)", shutil.which("curl"), False,
        "présent" if shutil.which("curl") else "absent", "brew install curl")
    return res


def main(argv):
    if any(a in ("-h", "--help") for a in argv):
        print(__doc__)
        return 0
    inconnus = [a for a in argv if a not in ("--json", "--ecriture")]
    if inconnus:
        print("Option inconnue : %s\n%s" % (" ".join(inconnus), __doc__), file=sys.stderr)
        return 2
    res = verifier("--ecriture" in argv)
    manque = [r for r in res if not r["ok"] and r["exige"]]
    if "--json" in argv:
        print(json.dumps({"pret": not manque, "controles": res}, ensure_ascii=False, indent=1))
    else:
        for r in res:
            signe = "✅" if r["ok"] else ("❌" if r["exige"] else "⚠️ ")
            print("%s %s — %s" % (signe, r["nom"], r["detail"]))
            if not r["ok"] and r["commande"]:
                print("     → %s" % r["commande"])
        print("\n" + ("Tout est prêt." if not manque else "Il manque %d prérequis (❌ ci-dessus)." % len(manque)))
    return 0 if not manque else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
