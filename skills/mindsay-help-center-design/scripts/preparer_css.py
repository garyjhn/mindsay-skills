#!/usr/bin/env python3
"""Prépare et contrôle le CSS d'un centre d'aide avant de l'envoyer au Studio.

    python3 scripts/preparer_css.py style.css [--sortie code.css] [--noms public-names.ts] [--style-names a,b,c]

Dans la feuille de travail, écrire `R` à la place de la racine : `R .mindsay-bandeau { … }`, `R:has(…) …`.
Le script :
  1. retire les commentaires et remplace `R` par `.mindsay-centre[data-card][data-mode]` (poids 0,3,0 : bat le moteur) ;
  2. applique les règles du Studio (port de `cssProblem`) : 100 Ko au plus (alerte à 80), chaque sélecteur commence par la racine,
     ni @import, ni « < », ni antislash hors chaîne, seulement @media @supports @container @font-face @keyframes,
     `url()` seulement vers `/public/assets/<id>` ;
  3. avec --noms (sinon le contrat trouvé par contrat.py), vérifie que chaque classe `.mindsay-*` est un nom public, ou `.mindsay-nom-<styleName>`
     d'un composant de la liste --style-names, et qu'aucune classe interne (`._x`) n'est utilisée.
Code de sortie : 0 = PASS, 1 = problème (liste imprimée), 2 = erreur d'usage. Bibliothèque standard seule.
"""
import os
import re
import sys
import uuid

RACINE = ".mindsay-centre[data-card][data-mode]"
MAX_OCTETS = 102400
ALERTE_OCTETS = 80 * 1024
AT_OK = {"media", "supports", "container", "font-face", "keyframes"}
NOMS_REL = "public-names.ts"


def substituer(css, fichiers=None):
    """Remplace la racine `R` et les marques `{{FICHIER:nom}}`.

    `fichiers` : {nom: identifiant du fichier téléversé dans le centre}. Sans lui (contrôle hors ligne), chaque marque reçoit un
    identifiant fictif de la bonne forme, pour que le contrôle des adresses `url()` puisse se faire."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = css.replace("R:has(", RACINE + ":has(")
    css = re.sub(r"(^[ \t]*|[,{}/;]\s*)R(?= *\{)", lambda m: m.group(1) + RACINE, css, flags=re.M)   # « R{ --variable:… } » : la racine seule
    css = re.sub(r"(^[ \t]*|[,{}/;]\s*)R (?=[.a-z:\[*#])", lambda m: m.group(1) + RACINE + " ", css, flags=re.M)
    def fichier(m):
        nom = m.group(1)
        if fichiers is not None:
            if nom not in fichiers:
                raise KeyError("fichier « %s » non téléversé : ajouter l'icône %s.svg dans icons/" % (nom, nom))
            return fichiers[nom]
        return str(uuid.uuid5(uuid.NAMESPACE_URL, "fichier-fictif/" + nom))
    return re.sub(r"\{\{FICHIER:([a-z0-9-]+)\}\}", fichier, css)


def _sans_chaines(css):
    return re.sub(r'"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\'', '""', css)


def _selecteurs(prelude):
    out, depth, cur = [], 0, ""
    for ch in prelude:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def controler(css, noms=None, style_names=()):
    """Liste de problèmes (vide = PASS). `css` est la feuille déjà préparée."""
    pb = []
    n = len(css.encode("utf-8"))
    if n > MAX_OCTETS:
        pb.append("CSS trop lourd : %d octets (limite %d) : retirer des règles ou factoriser" % (n, MAX_OCTETS))
    sc = _sans_chaines(css)
    if "<" in sc:
        pb.append("le caractère « < » est interdit dans le CSS")
    if "\\" in sc:
        pb.append("antislash interdit hors d'une chaîne")
    if re.search(r"@import", sc, re.I):
        pb.append("@import est interdit")
    for m in re.finditer(r"url\(\s*([^)]*)\)", css, re.I):
        u = m.group(1).strip().strip("\"'")
        if not re.fullmatch(r"/public/assets/[A-Za-z0-9-]+", u):
            pb.append("url(%s) refusé : seulement url(\"/public/assets/<uuid>\") d'un fichier du centre (CSS_EXTERNAL_URL)" % u[:60])
    pile = []
    prelude = ""
    for ch in sc:
        if ch == "{":
            p = prelude.strip()
            if p.startswith("@"):
                nom = re.match(r"@([a-zA-Z-]+)", p).group(1).lower()
                if nom not in AT_OK:
                    pb.append("règle @%s interdite (permises : %s)" % (nom, ", ".join("@" + a for a in sorted(AT_OK))))
                pile.append(nom)
            elif not any(a in ("keyframes", "font-face") for a in pile):
                for s in _selecteurs(p):
                    if not s.startswith(".mindsay-centre"):
                        pb.append("sélecteur hors racine (CSS_OUT_OF_ROOT) : « %s »" % s[:80])
                pile.append("regle")
            else:
                pile.append("interne")
            prelude = ""
        elif ch == "}":
            if not pile:
                pb.append("accolade fermante en trop")
            else:
                pile.pop()
            prelude = ""
        elif ch == ";":
            prelude = ""
        else:
            prelude += ch
    if pile:
        pb.append("accolades non équilibrées (%d ouverte(s))" % len(pile))
    if noms is not None:
        classes, variables = noms
        for c in sorted(set(re.findall(r"\.(mindsay-[a-z0-9-]+)", sc))):
            if c in classes or c == "mindsay-centre":
                continue
            m = re.fullmatch(r"mindsay-nom-([a-z0-9-]{1,63})", c)
            if m and m.group(1) in style_names:
                continue
            pb.append("classe « .%s » n'est ni un nom public ni le styleName d'un composant du document" % c)
        for v in sorted(set(re.findall(r"var\((--mindsay-[a-z0-9-]+)", sc))):
            if variables and v not in variables:
                pb.append("variable « %s » inconnue des noms publics" % v)
    for c in sorted(set(re.findall(r"\.(_[A-Za-z0-9_-]+)", sc))):
        pb.append("classe interne « .%s » : jamais (elle change sans prévenir)" % c)
    return pb


def lire_noms(chemin):
    """(classes, variables) lus dans public-names.ts."""
    if not os.path.isfile(chemin):
        raise FileNotFoundError(chemin)
    t = open(chemin, encoding="utf-8").read()
    classes = set(re.findall(r'name:\s*"(mindsay-[a-z0-9-]+)"', t))
    variables = set(re.findall(r'name:\s*"(--mindsay-[a-z0-9-]+)"', t))
    return classes, variables


def trouver_noms(explicite=None):
    """Fichier des noms publics : --noms, sinon celui du contrat."""
    if explicite:
        return explicite
    import contrat
    racine = contrat.trouver()[0]
    return os.path.join(racine, NOMS_REL) if racine else None


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2 if not argv else 0
    src, sortie, noms_fichier, sn = argv[0], None, None, ()
    i = 1
    while i < len(argv):
        a = argv[i]
        if a in ("--sortie", "--noms", "--style-names") and i + 1 < len(argv):
            v = argv[i + 1]
            if a == "--sortie":
                sortie = v
            elif a == "--noms":
                noms_fichier = v
            else:
                sn = tuple(x for x in v.split(",") if x)
            i += 2
        else:
            print("option inconnue ou incomplète : %s" % a, file=sys.stderr)
            return 2
    if not os.path.isfile(src):
        print("preparer_css : fichier introuvable : %s\n  → écrire la feuille de travail (style.css) avec `R` comme racine, puis relancer" % src, file=sys.stderr)
        return 2
    css = substituer(open(src, encoding="utf-8").read())
    noms = None
    chemin = trouver_noms(noms_fichier)
    if chemin:
        try:
            noms = lire_noms(chemin)
        except FileNotFoundError:
            print("preparer_css : public-names.ts introuvable (%s)\n  → python3 scripts/preflight.py" % chemin, file=sys.stderr)
            return 2
    else:
        print("avertissement : noms publics non vérifiés (ni --noms, ni contrat : installer le skill mindsay-api à côté de celui-ci)", file=sys.stderr)
    pb = controler(css, noms, sn)
    n = len(css.encode("utf-8"))
    print("CSS : %d octets (limite %d%s)" % (n, MAX_OCTETS, ", ALERTE : au-dessus de 80 Ko, factoriser" if n > ALERTE_OCTETS else ""))
    for p in pb:
        print("  ✗ " + p)
    if sortie and not pb:
        open(sortie, "w", encoding="utf-8").write(css)
        print("écrit : %s" % sortie)
    print("PASS" if not pb else "FAIL : %d problème(s)" % len(pb))
    return 0 if not pb else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
