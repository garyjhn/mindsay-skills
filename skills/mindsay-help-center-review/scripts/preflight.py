#!/usr/bin/env python3
"""Étape 0 : vérifie ce dont la vérification a besoin et dit, pour chaque manque, quoi faire.

    python3 scripts/preflight.py          # lisible
    python3 scripts/preflight.py --json   # pour un autre script

Seul Python est bloquant. Le navigateur piloté est indispensable pour regarder un vrai centre, mais ce script ne peut pas
voir les outils de Claude : il donne donc un conseil, jamais un blocage. Code de sortie : 0 = prêt, 1 = Python trop ancien.
"""
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def check():
    res = []

    def add(ok, name, detail="", cmd="", blocking=False):
        res.append({"ok": bool(ok), "blocking": blocking, "name": name, "detail": detail, "cmd": cmd})

    v = sys.version_info
    add(v >= (3, 9), "Python 3.9 ou plus", "%d.%d.%d" % v[:3], "installer Python 3 (https://www.python.org/downloads/)", blocking=True)
    for f in ("sondes.js", "rapport.py", "controle_liens.py"):
        add(os.path.isfile(os.path.join(HERE, f)), "Script %s présent" % f, "", "réinstaller le skill", blocking=True)
    chrome = next((c for c in ("/Applications/Google Chrome.app", shutil.which("google-chrome") or "", shutil.which("chromium") or "", shutil.which("chrome") or "") if c and os.path.exists(c)), "")
    add(chrome, "Chrome installé (pour regarder le centre pour de vrai)", chrome or "introuvable",
        "installer Chrome, puis l'extension « Claude in Chrome » ; ou utiliser un autre outil de navigateur de la session")
    add(shutil.which("node"), "Node.js (facultatif : seulement pour tester la syntaxe de sondes.js)", shutil.which("node") or "absent",
        "facultatif : https://nodejs.org")
    add(True, "Un navigateur piloté par Claude est disponible dans cette session",
        "à vérifier vous-même : Claude in Chrome (lancer claude --chrome), chrome-devtools ou le navigateur intégré. "
        "Sans navigateur, la vérification se limite à controle_liens.py et à ce que vous collez.")
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = check()
    bad = [r for r in res if not r["ok"] and r["blocking"]]
    if a.json:
        print(json.dumps({"ready": not bad, "checks": res}, ensure_ascii=False, indent=2))
    else:
        for r in res:
            mark = "✅" if r["ok"] else ("❌" if r["blocking"] else "ℹ️ ")
            print("%s %s%s" % (mark, r["name"], (" — " + r["detail"]) if r["detail"] else ""))
            if not r["ok"] and r["cmd"]:
                print("     → " + r["cmd"])
        print("\n" + ("Tout est prêt." if not bad else "Il manque %d prérequis bloquant(s)." % len(bad)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
