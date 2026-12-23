#!/usr/bin/env python3
"""Lire une copie locale de la base (mindsay.py export) : textes nettoyés, phrases, recherche par mots.

Module partagé par mindsay-knowledge-audit, mindsay-knowledge-gaps et mindsay-change-rollout.
Bibliothèque standard seule, aucun appel réseau.
"""
import json, math, re, unicodedata
from collections import Counter
from pathlib import Path

VIDES = set("""a au aux avec ce ces cet cette comment dans de des du elle en est et etre faire il ils je l la le les leur leurs ma mais me mes
mon ne nos notre nous on ou par pas plus pour pouvez puis que quel quelle qui s sa se ses si son sont sur ta te tes toi ton tu un une vos votre vous
y ai ont cela ca d c n qu j m t the of and to in is are be can for from how i it my not on or our that this with you your do does
bonjour merci svp cordialement hello please thanks""".split())


class Erreur(Exception):
    """Erreur attendue : un message clair, pas de trace Python."""


def sans_accent(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def uniforme(t):
    """Espaces insécables, apostrophes et tirets ramenés à une seule écriture. Garde la longueur du texte."""
    return re.sub(r"[\u00a0\u202f\u2009]", " ", t).replace("’", "'").replace("–", "-").replace("‑", "-")


def texte_nu(ligne):
    """Une ligne de markdown sans sa mise en forme."""
    t = re.sub(r"!\[([^\]]*)\]\([^)]*\)(\{[^}]*\})?", r"\1", ligne)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"^\s*:::\s*\S*.*$", lambda m: re.sub(r"^\s*:::\s*[\w-]*", "", m.group(0)), t)
    t = re.sub(r"^\s*(#{1,6}\s+|[-*+]\s+|\d+[.)]\s+|>\s*)", "", t)
    t = re.sub(r"(\*\*|__|`|~~)", "", t)
    return uniforme(re.sub(r"\\([\\`*_{}\[\]()#+.!|-])", r"\1", t)).strip()


def racine(m):
    """Rapproche singulier, pluriel et formes proches, sans dictionnaire."""
    for fin in ("ements", "ement", "ations", "ation", "ees", "ee", "es", "er", "ez", "s", "e", "x"):
        if m.endswith(fin) and len(m) - len(fin) >= 4: return m[:-len(fin)]
    return m


def mots(t):
    return [racine(m) for m in re.findall(r"[a-z0-9]+", sans_accent(uniforme(t)).lower()) if m not in VIDES and (len(m) > 1 or m.isdigit())]


class Corpus:
    def __init__(self, dossier):
        self.dossier = Path(dossier)
        try: self.index = json.loads((self.dossier / "index.json").read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise Erreur(f"Pas de copie de la base dans {dossier}. Lancez d'abord : mindsay.py --base <id> export --out {dossier}")
        self.versions = self.index["versions"]
        for v in self.versions:
            v["md"] = (self.dossier / v["fichier"]).read_text(encoding="utf-8")
            v["lignes"] = v["md"].split("\n")
            v["nu"] = "\n".join(texte_nu(l) for l in v["lignes"])

    def lus(self, langue=None):
        """La version que voit le lecteur : la version publiée, ou le brouillon d'un article jamais publié."""
        publies = {(v["id"], v["langue"]) for v in self.versions if v["version"] == "publiee"}
        return [v for v in self.versions if (v["version"] == "publiee" or (v["id"], v["langue"]) not in publies)
                and (langue is None or v["langue"] == langue)]


class Recherche:
    """Recherche par mots (BM25). Le titre compte trois fois, la description deux fois."""
    def __init__(self, versions):
        self.v = versions
        self.sacs = [Counter(mots(x["titre"]) * 3 + mots(x["description"] or "") * 2 + mots(x["nu"])) for x in versions]
        self.long = [sum(s.values()) for s in self.sacs]
        self.moy = (sum(self.long) / len(self.long)) if self.long else 1
        self.df = Counter(m for s in self.sacs for m in s)

    def chercher(self, question, n=5):
        q, res = set(mots(question)), []
        for i, s in enumerate(self.sacs):
            score = 0.0
            for m in q:
                if m in s:
                    idf = math.log(1 + (len(self.v) - self.df[m] + .5) / (self.df[m] + .5))
                    score += idf * s[m] * 2.2 / (s[m] + 1.2 * (.25 + .75 * self.long[i] / (self.moy or 1)))
            if score: res.append((round(score, 2), round(len(q & set(s)) / len(q), 2), self.v[i]))
        return sorted(res, key=lambda r: -r[0])[:n]
