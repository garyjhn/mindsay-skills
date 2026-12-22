#!/usr/bin/env python3
"""Fusionne les résultats des sondes et les constats faits à la main en un rapport classé, avec une note sur 10.

    python3 scripts/rapport.py sondes-accueil.json sondes-article.json constats-main.json --nom "Centre d'aide X" --out rapport.md \\
        [--non-verifie "survol à la souris" --non-verifie "version anglaise"] [--tour 1]

Entrées : des fichiers JSON.
  - sortie de sondes.js (objet avec « page » et « constats ») ;
  - sortie de controle_liens.py --json ;
  - constats à la main : une liste de { "id": "TY-03", "gravite": "important", "titre": "...", "page": "accueil", "preuve": "capture-accueil.png",
    "correction": "..." } (id, preuve et correction facultatifs).
Gravités : bloquant (la personne est empêchée ou trompée), important (elle le voit tout de suite), detail (un œil exigeant le voit).
Note : 10, moins 1,5 par défaut bloquant, 0,5 par défaut important, 0,1 par détail. Un même défaut vu sur plusieurs pages compte une fois, plus 20 % par page supplémentaire (au plus le double). Un bloquant plafonne la note à 6.
Code de sortie : 0 = aucun bloquant, 1 = au moins un bloquant, 2 = mauvaise utilisation.
"""
import argparse
import json
import os
import sys

POIDS = {"bloquant": 1.5, "important": 0.5, "detail": 0.1}
ORDRE = ["bloquant", "important", "detail"]
TITRES = {"bloquant": "Bloquants : à corriger avant de montrer", "important": "Importants : visibles tout de suite", "detail": "Détails : l'œil exigeant"}
CONSEILS = {
    "MO-01": "Trouver l'élément le plus large (la sonde le nomme) et lui donner une largeur maximale de 100 %.",
    "CO-01": "Foncer le texte ou éclaircir le fond jusqu'à 4,5:1 (3:1 pour un grand texte).",
    "CT-03": "Ajouter un texte alternatif qui décrit ce que l'image montre (vide si elle est purement décorative).",
    "CT-04": "Remplacer ou renvoyer le fichier de l'image ; vérifier son adresse.",
    "NA-01": "Donner un nom visible ou un texte pour lecteur d'écran au lien.",
    "NA-02": "Donner au lien une vraie adresse, ou en faire un bouton s'il déclenche une action.",
    "NA-03": "Retirer l'ouverture dans un nouvel onglet pour les liens vers le même site.",
    "NA-05": "Corriger l'adresse du lien ou retirer la tuile qui y mène.",
    "AC-02": "Agrandir la zone cliquable à 24 px au moins (44 px sur téléphone).",
    "AC-03": "Un seul titre de niveau 1 par page, puis des niveaux qui se suivent sans saut.",
    "TY-03": "Laisser le texte passer à la ligne au lieu de le couper avec « … ».",
    "TY-04": "Vérifier que le fichier de police existe et que son adresse est publique ; sinon choisir une police de la liste.",
    "ET-02": "Ajouter un contour visible au focus clavier (par exemple outline: 3px solid avec la couleur de marque).",
    "FB-02": "Donner à la seconde barre collée un « top » égal à la hauteur de la première.",
    "SE-01": "Renseigner le titre de la page.",
    "SE-02": "Renseigner le nom du centre dans le référencement (réglage « nom dans Google »).",
}


def charger(chemin):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except OSError:
        sys.stderr.write("Fichier introuvable : %s. Produire d'abord les mesures (sondes.js, controle_liens.py --json) ou écrire les constats à la main.\n" % chemin)
        sys.exit(2)
    except ValueError as e:
        sys.stderr.write("%s n'est pas du JSON valide (%s). La sortie de sondes.js se copie telle quelle dans un fichier .json.\n" % (chemin, e))
        sys.exit(2)


def normaliser(contenu, source):
    """Rend (liste de constats, liste de pages mesurées, mesures)."""
    if isinstance(contenu, str):
        contenu = json.loads(contenu)
    if isinstance(contenu, list):
        page = None
        return [dict(c, page=c.get("page") or os.path.basename(source)) for c in contenu], [], {}
    page = contenu.get("page") or os.path.basename(source)
    out = []
    for c in contenu.get("constats", []):
        out.append(dict(c, page=c.get("page") or page))
    return out, [page], contenu.get("mesures", {})


def note(constats):
    """10 moins les pénalités. Un défaut = (id, titre, gravité) ; vu sur n pages il pèse poids × (1 + 0,2 × (n - 1)), au plus poids × 2."""
    pages = {}
    for c in constats:
        pages.setdefault((c.get("id") or c["titre"], c["titre"], c["gravite"]), set()).add(c.get("page"))
    total = sum(POIDS[g] * min(2.0, 1 + 0.2 * (len(p) - 1)) for (_i, _t, g), p in pages.items())
    n = max(0.0, 10 - total)
    if any(c["gravite"] == "bloquant" for c in constats):
        n = min(n, 6.0)
    return round(n, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fichiers", nargs="+")
    ap.add_argument("--nom", default="Centre d'aide")
    ap.add_argument("--out")
    ap.add_argument("--tour", type=int, default=1, help="numéro du tour de vérification (3 au plus)")
    ap.add_argument("--non-verifie", action="append", default=[], help="ce qui n'a PAS été regardé (répétable)")
    a = ap.parse_args()

    constats, pages, mesures = [], [], {}
    for f in a.fichiers:
        c, p, m = normaliser(charger(f), f)
        for x in c:
            if x.get("gravite") not in POIDS:
                sys.stderr.write("Gravité inconnue « %s » dans %s : choisir bloquant, important ou detail.\n" % (x.get("gravite"), f))
                sys.exit(2)
            if "titre" not in x:
                sys.stderr.write("Un constat de %s n'a pas de « titre ».\n" % f)
                sys.exit(2)
        constats += c
        pages += p
        mesures[f] = m
    n = note(constats)
    comptes = {g: len({(c.get("id") or c["titre"], c.get("page")) for c in constats if c["gravite"] == g}) for g in ORDRE}
    L = ["# Rapport de vérification : %s" % a.nom, "",
         "**Note : %s / 10** — %d bloquant(s), %d important(s), %d détail(s). Tour %d sur 3." % (("%d" % n) if n == int(n) else ("%.1f" % n).replace(".", ","), comptes["bloquant"], comptes["important"], comptes["detail"], a.tour), ""]
    if comptes["bloquant"]:
        L += ["> Ne pas montrer ce centre tel quel : corriger les bloquants, puis revérifier (tour suivant).", ""]
    elif comptes["important"]:
        L += ["> Aucun bloquant. Corriger les importants, puis revérifier.", ""]
    else:
        L += ["> Aucun défaut mesuré. Reste à juger à l'œil ce que les mesures ne voient pas (voir « Non vérifié »).", ""]
    if pages:
        L += ["Pages mesurées : " + ", ".join(sorted(set(pages))), ""]
    for g in ORDRE:
        items = [c for c in constats if c["gravite"] == g]
        if not items:
            continue
        L += ["## " + TITRES[g], ""]
        groupes = {}
        for c in items:
            groupes.setdefault((c.get("id") or "", c["titre"]), []).append(c)
        for (cid, titre), lst in groupes.items():
            pgs = sorted({c.get("page", "") for c in lst})
            L.append("- **%s%s**  (%s)" % (("[%s] " % cid) if cid else "", titre, ", ".join(pgs)))
            ex = []
            for c in lst:
                ex += c.get("exemples", [])
            for e in ex[:4]:
                L.append("  - Mesure : %s" % (e if isinstance(e, str) else json.dumps(e, ensure_ascii=False)))
            for c in lst:
                if c.get("preuve"):
                    L.append("  - Preuve : %s" % c["preuve"])
                    break
            corr = next((c["correction"] for c in lst if c.get("correction")), CONSEILS.get(cid, ""))
            if corr:
                L.append("  - Correction proposée : %s" % corr)
        L.append("")
    L += ["## Non vérifié", ""]
    base = ["la beauté et l'équilibre général (jugés à l'œil, pas par une mesure)", "les états au survol de la souris (les mesures ne les voient pas)"] + a.non_verifie
    L += ["- " + x for x in base] + [""]
    if comptes["bloquant"] or comptes["important"]:
        L += ["## Suite", "",
              "1. Corriger les bloquants, puis les importants. 2. Republier si besoin (le document publié reste 60 secondes en cache : recharger sans cache). "
              "3. Relancer la vérification (tour %d sur 3). On s'arrête à zéro bloquant et zéro important, ou au troisième tour en disant ce qui reste." % min(a.tour + 1, 3), ""]
    else:
        L += ["## Suite", "", "Rien à corriger de mesurable. Relire à l'œil les contrôles de la grille que les sondes ne couvrent pas, et écrire une phrase de jugement sur le caractère du design.", ""]
    texte = "\n".join(L)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(texte)
        print("Rapport écrit :", a.out, "| note", n, "| bloquants", comptes["bloquant"], "| importants", comptes["important"], "| détails", comptes["detail"])
    else:
        print(texte)
    sys.exit(1 if comptes["bloquant"] else 0)


if __name__ == "__main__":
    main()
