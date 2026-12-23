#!/usr/bin/env python3
"""Repère, dans une copie de la base, les articles à revoir : des indices à lire, jamais des verdicts.

  python3 audit.py <dossier de la copie> [--langue fr] [--out audit.json] [--aujourdhui AAAA-MM-JJ]

La copie vient de : mindsay.py --base <id> export --out <dossier>. Aucun appel réseau, rien n'est modifié.
"""
import argparse, json, math, re, sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

VOISIN = Path(__file__).resolve().parents[2] / "mindsay-knowledge-base" / "scripts"
sys.path.insert(0, str(VOISIN))
try:
    from corpus import Corpus, Erreur, mots, sans_accent, uniforme
except ImportError:
    sys.exit(f"Le skill mindsay-knowledge-base manque à côté de celui-ci ({VOISIN}). Installez tous les skills Mindsay.")

MOIS = {m: i for i, noms in enumerate((("janvier", "january"), ("fevrier", "february"), ("mars", "march"), ("avril", "april"), ("mai", "may"),
        ("juin", "june"), ("juillet", "july"), ("aout", "august"), ("septembre", "september"), ("octobre", "october"),
        ("novembre", "november"), ("decembre", "december")), 1) for m in noms}
FINIT = re.compile(r"(jusqu|until|avant le|before|valable|valid|expire|a partir|des le|from|prochain|bientot|soon|sera |seront|will |nouveau|nouvelle|en cours|cette annee|this year)")
UNITES = {"heure": r"heures?|h|hours?", "jour": r"jours?|j|days?", "semaine": r"semaines?|weeks?", "mois": r"mois|months?", "an": r"ans?|annees?|years?",
          "minute": r"minutes?|min", "euro": r"€|euros?|eur", "dollar": r"\$|usd|dollars?", "pour cent": r"%|pour cent|percent", "poids": r"kg|kilos?", "taille": r"mo|go|mb|gb"}
VALEUR = re.compile(r"(?<![\w.,])(\d{1,3}(?: \d{3})+|\d+)([.,]\d+)?\s?(" + "|".join(f"(?P<u{i}>{r})" for i, r in enumerate(UNITES.values())) + r")(?!\w)", re.I)


def jour(t):
    try: return datetime.fromisoformat(t.replace("Z", "+00:00")).date() if t else None
    except ValueError: return None


def dates_passees(v, ref):
    """Une date passée dans une phrase qui parle du présent ou de l'avenir. Une date d'historique seule n'est pas signalée."""
    out = []
    for n, l in enumerate(v["nu"].split("\n"), 1):
        for phrase in re.split(r"(?<=[.!?])\s+", l):
            p = sans_accent(phrase).lower(); vue = None
            for m in re.finditer(r"\b(?:(\d{1,2})(?:er)?\s+)?(" + "|".join(MOIS) + r")\s+(20\d\d)\b", p):
                fin = date(int(m[3]), MOIS[m[2]], 28); vue = fin if fin < ref else None
                if m[1] and 1 <= int(m[1]) <= 28: vue = date(int(m[3]), MOIS[m[2]], int(m[1])); vue = vue if vue < ref else None
                if vue: break
            for m in re.finditer(r"\b(\d{1,2})[/.](\d{1,2})[/.](20\d\d)\b", p):
                try: d = date(int(m[3]), int(m[2]), int(m[1]))
                except ValueError: continue
                if d < ref: vue = d
            if not vue:
                a = [int(x) for x in re.findall(r"\b(20[12]\d)\b", p)]
                if a and max(a) < ref.year: vue = date(max(a), 12, 31)
            if vue and FINIT.search(p): out.append({"ligne": n, "phrase": phrase.strip()[:220]})
    return out


def valeurs(v):
    """Chaque durée, montant ou pourcentage, avec les mots de sa phrase."""
    out = []
    for n, l in enumerate(v["nu"].split("\n"), 1):
        for phrase in re.split(r"(?<=[.!?])\s+", l):
            p = sans_accent(uniforme(phrase))
            for m in VALEUR.finditer(p):
                unite = next(u for i, u in enumerate(UNITES) if m.group(f"u{i}"))
                nombre = float(m[1].replace(" ", "") + (m[2] or "").replace(",", "."))
                autour = {x for x in mots(p[:m.start()] + " " + p[m.end():]) if not x.isdigit()}
                out.append({"unite": unite, "nombre": nombre, "ecrit": m[0].strip(), "mots": autour, "ligne": n, "phrase": phrase.strip()[:220]})
    return out


def morceaux(v, k=5):
    m = mots(v["nu"])
    return {tuple(m[i:i + k]) for i in range(len(m) - k + 1)}


def ident(v): return {"id": v["id"], "titre": v["titre"], "langue": v["langue"], "section": v["section"], "fichier": v["fichier"], "modifie": (v["modifie"] or "")[:10]}


class Voisinage:
    """La part de vocabulaire commune à deux articles, de 0 à 1. Un mot rare dans la base compte plus qu'un mot courant."""
    def __init__(self, lus):
        self.sacs = [set(mots(v["titre"] + " " + v["nu"])) for v in lus]; self.df = Counter(m for s in self.sacs for m in s)
        self.poids = {m: math.log(1 + len(lus) / n) for m, n in self.df.items()}; self.total = [sum(self.poids[m] for m in s) for s in self.sacs]

    def part(self, i, j):
        commun = sum(self.poids[m] for m in self.sacs[i] & self.sacs[j])
        return commun / ((self.total[i] + self.total[j] - commun) or 1)

    def paires(self):
        """Les articles qui partagent au moins trois mots peu courants : les seuls à comparer en entier."""
        ou, n = defaultdict(list), Counter()
        for i, s in enumerate(self.sacs):
            for m in s:
                if self.df[m] <= 20: ou[m].append(i)
        for ids in ou.values():
            for a in range(len(ids)):
                for b in ids[a + 1:]: n[(ids[a], b)] += 1
        return [p for p, k in n.items() if k >= 3]


def auditer(c, ref, langue=None):
    lus = c.lus(langue); par_id = {v["id"]: v for v in c.versions}; publies = {v["id"] for v in c.versions if v["version"] == "publiee"}
    r = defaultdict(list); entrants = Counter()
    for v in lus:
        en_ligne = v["version"] == "publiee"
        for n, l in enumerate(v["lignes"], 1):
            for texte, cible in re.findall(r"\[([^\]]*)\]\(#/article/([0-9a-f-]{36})\)", l):
                entrants[cible] += 1
                if cible not in par_id: r["lien_mort"].append({**ident(v), "ligne": n, "lien": texte, "raison": "article absent de cette base"})
                elif en_ligne and cible not in publies: r["lien_mort"].append({**ident(v), "ligne": n, "lien": texte, "raison": "article non publié"})
        exp = jour(v["expire"])
        if en_ligne and (v["verification"] == "EXPIRED" or exp and exp < ref): r["verification_expiree"].append({**ident(v), "expire": v["expire"] and v["expire"][:10]})
        elif en_ligne and exp and exp <= ref + timedelta(days=30): r["verification_proche"].append({**ident(v), "expire": v["expire"][:10]})
        if en_ligne:
            for d in dates_passees(v, ref): r["date_passee"].append({**ident(v), **d})
            if not v["canaux"]: r["invisible"].append(ident(v))
            if (v["mots"] or len(mots(v["nu"]))) < 20: r["presque_vide"].append(ident(v))
            if not (v["description"] or "").strip(): r["sans_description"].append(ident(v))
            pour, contre = v["votes_utile"] or 0, v["votes_pas_utile"] or 0
            if contre >= 3 and contre >= .4 * (pour + contre): r["mal_note"].append({**ident(v), "utile": pour, "pas_utile": contre})
    for v in c.versions:
        m = jour(v["modifie"])
        if v["version"] == "brouillon" and (langue is None or v["langue"] == langue) and m and m < ref - timedelta(days=90): r["brouillon_oublie"].append(ident(v))
    # Doublons : même titre, texte repris, ou presque le même vocabulaire
    proches = Voisinage(lus); rang = {id(v): i for i, v in enumerate(lus)}
    parts = [(v, morceaux(v), " ".join(mots(v["titre"]))) for v in lus]
    index = defaultdict(set)
    for i, (_, p, _) in enumerate(parts):
        for x in p: index[x].add(i)
    communs = Counter()
    for ens in index.values():
        if 1 < len(ens) <= 20:
            e = sorted(ens)
            for a in range(len(e)):
                for b in e[a + 1:]: communs[(e[a], b)] += 1
    titres = defaultdict(list)
    for i, (v, _, t) in enumerate(parts):
        if t: titres[(v["langue"], t)].append(i)
    for g in titres.values():
        for a in range(len(g)):
            for b in g[a + 1:]: communs[(g[a], b)] += 0
    for p in proches.paires(): communs[p] += 0
    for (i, j), n in communs.items():
        (a, pa, ta), (b, pb, tb) = parts[i], parts[j]
        if a["langue"] != b["langue"] or a["id"] == b["id"]: continue
        court = min(len(pa), len(pb)) or 1; part = n / court; vocabulaire = proches.part(i, j)
        if ta == tb or (part >= .5 and n >= 8) or (vocabulaire >= .4 and min(len(proches.sacs[i]), len(proches.sacs[j])) >= 8):
            r["doublon_possible"].append({"a": ident(a), "b": ident(b), "meme_titre": ta == tb, "texte_commun": round(part, 2), "mots_communs": round(vocabulaire, 2)})
    r["doublon_possible"].sort(key=lambda x: -max(x["texte_commun"], x["mots_communs"]))
    # Valeurs qui s'opposent : même unité, valeur différente, phrases qui parlent de la même chose
    vals = [(v, x) for v in lus for x in valeurs(v)]
    rares = Counter(m for _, x in vals for m in x["mots"]); seaux = defaultdict(list); vus = set()
    for k, (v, x) in enumerate(vals):
        for m in x["mots"]:
            if rares[m] <= 60: seaux[(v["langue"], x["unite"], m)].append(k)
    for ks in seaux.values():
        for i in range(len(ks)):
            for j in ks[i + 1:]:
                if (ks[i], j) in vus: continue
                vus.add((ks[i], j)); (a, x), (b, y) = vals[ks[i]], vals[j]
                if a["id"] == b["id"] or x["nombre"] == y["nombre"]: continue
                com = x["mots"] & y["mots"]; force = len(com) / (min(len(x["mots"]), len(y["mots"])) or 1)
                if force >= .5 and (len(com) >= 2 or com and proches.part(rang[id(a)], rang[id(b)]) >= .25):     # un seul mot commun suffit entre deux articles sur le même sujet
                    r["valeurs_opposees"].append({"a": {**ident(a), "ecrit": x["ecrit"], "ligne": x["ligne"], "phrase": x["phrase"]},
                        "b": {**ident(b), "ecrit": y["ecrit"], "ligne": y["ligne"], "phrase": y["phrase"]}, "mots_communs": sorted(com), "force": round(force, 2)})
    r["valeurs_opposees"].sort(key=lambda x: (-x["force"], -len(x["mots_communs"])))
    r["jamais_cite"] = [ident(v) for v in lus if v["version"] == "publiee" and not entrants[v["id"]]]
    return r, lus


LIBELLES = [("lien_mort", "Liens internes cassés"), ("date_passee", "Dates dépassées dans le texte"), ("valeurs_opposees", "Valeurs qui s'opposent (à lire)"),
            ("doublon_possible", "Doublons possibles (à lire)"), ("verification_expiree", "Vérification expirée"), ("verification_proche", "Vérification à refaire sous 30 jours"),
            ("mal_note", "Mal notés par les agents"), ("invisible", "Publiés, mais sans canal de diffusion"), ("presque_vide", "Presque vides (moins de 20 mots)"),
            ("brouillon_oublie", "Brouillons intouchés depuis 90 jours"), ("sans_description", "Sans description"), ("jamais_cite", "Cités par aucun autre article (information)")]


def ligne_lisible(genre, x):
    if genre in ("doublon_possible", "valeurs_opposees"):
        a, b = x["a"], x["b"]
        if genre == "doublon_possible":
            return f"« {a['titre']} » / « {b['titre']} » : {round(x['texte_commun'] * 100)} % de texte repris, {round(x['mots_communs'] * 100)} % de mots communs{', même titre' if x['meme_titre'] else ''}"
        return f"{a['ecrit']} / {b['ecrit']} : « {a['titre']} » (l. {a['ligne']}) / « {b['titre']} » (l. {b['ligne']})"
    plus = {"lien_mort": lambda: f"l. {x['ligne']}, « {x['lien']} » : {x['raison']}", "date_passee": lambda: f"l. {x['ligne']} : {x['phrase'][:110]}",
            "verification_expiree": lambda: f"expirée le {x['expire']}", "verification_proche": lambda: f"expire le {x['expire']}",
            "mal_note": lambda: f"{x['pas_utile']} « pas utile » pour {x['utile']} « utile »"}.get(genre, lambda: f"modifié le {x['modifie']}")()
    return f"« {x['titre']} » [{x['section']}, {x['langue']}] {plus}"


def main():
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"): f.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Repérer les articles à revoir dans une copie de la base")
    p.add_argument("copie"); p.add_argument("--langue"); p.add_argument("--out", help="fichier JSON complet (défaut : <copie>/audit.json)")
    p.add_argument("--aujourdhui", type=date.fromisoformat, default=date.today()); p.add_argument("--max", type=int, default=15, help="lignes affichées par rubrique")
    a = p.parse_args()
    try: c = Corpus(a.copie); r, lus = auditer(c, a.aujourdhui, a.langue)
    except Erreur as e: print(e, file=sys.stderr); return 1
    if not lus: print("Aucun article à auditer dans cette copie" + (f" en « {a.langue} »." if a.langue else "."), file=sys.stderr); return 1
    print(f"Base « {c.index['base']['nom']} », copie du {c.index['date'][:10]} : {c.index['articles_dans_la_base']} articles dans la base, {len({v['id'] for v in lus})} lus, "
          f"{len(lus)} versions ({', '.join(f'{n} {l}' for l, n in Counter(v['langue'] for v in lus).items())}).")
    if c.index.get("echecs"): print(f"Attention : {len(c.index['echecs'])} version(s) non copiée(s), l'audit est incomplet.")
    for g, nom in LIBELLES:
        if not r[g]: continue
        print(f"\n{nom} : {len(r[g])}")
        if g in ("jamais_cite", "sans_description"): continue
        for x in r[g][:a.max]: print("  - " + ligne_lisible(g, x))
        if len(r[g]) > a.max: print(f"  … et {len(r[g]) - a.max} autres dans le fichier JSON")
    rien = [nom for g, nom in LIBELLES if not r[g]]
    if rien: print("\nRien trouvé : " + " ; ".join(rien) + ".")
    out = Path(a.out or Path(a.copie) / "audit.json")
    out.write_text(json.dumps({"base": c.index["base"], "copie_du": c.index["date"], "articles_lus": len({v["id"] for v in lus}), "indices": {g: r[g] for g, _ in LIBELLES}}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nDétail complet : {out}\nCe sont des indices : lisez les articles avant de donner un verdict.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
