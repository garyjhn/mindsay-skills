#!/usr/bin/env python3
"""Fabrique sondes.min.js : la même sonde sans commentaires ni lignes vides, indentée d'un seul espace, et rangée dans la page
sous le nom window.__sonde (une fonction qu'on rappelle sans rien recoller : __sonde()).

    python3 scripts/compacter_sondes.py          # écrit scripts/sondes.min.js
    python3 scripts/compacter_sondes.py --verifier   # code de sortie 1 si sondes.min.js n'est plus à jour

Pourquoi : certains centres interdisent eval() par leur politique de sécurité (CSP) : il faut alors coller le texte de la sonde
directement dans l'outil JavaScript du navigateur. La version compacte coûte un tiers de moins à coller.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def fabriquer():
    with open(os.path.join(HERE, "sondes.js"), encoding="utf-8") as f:
        src = f.read()
    lignes = [l.rstrip() for l in src.split("\n") if l.strip() and not l.strip().startswith("//")]
    code = "\n".join(re.sub(r"^( +)", lambda m: " " * (len(m.group(1)) // 2), l) for l in lignes)
    fin = "})();"
    if not code.rstrip().endswith(fin):
        sys.exit("sondes.js doit se terminer par « })(); » (une fonction qui s'appelle elle-même).")
    code = code.rstrip()[: -len(fin)] + "});"
    return "window.__sonde = " + code + "\n"


def main():
    cible = os.path.join(HERE, "sondes.min.js")
    neuf = fabriquer()
    if "--verifier" in sys.argv:
        try:
            with open(cible, encoding="utf-8") as f:
                actuel = f.read()
        except OSError:
            actuel = ""
        sys.exit(0 if actuel == neuf else 1)
    with open(cible, "w", encoding="utf-8") as f:
        f.write(neuf)
    print("écrit :", cible, "(%d octets)" % len(neuf.encode("utf-8")))


if __name__ == "__main__":
    main()
