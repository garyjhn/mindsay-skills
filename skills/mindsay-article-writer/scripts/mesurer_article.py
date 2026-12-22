#!/usr/bin/env python3
"""Mesure un article de centre d'aide (markdown) contre les règles du skill mindsay-article-writer.

Le script signale, un humain tranche : il ne sait pas dire si le texte est vrai, si la valeur
est bien formulée ni si l'article sert une seule tâche. Les listes de mots (mots à bannir,
ouverture) sont en français ; les mesures de longueur et de structure valent pour toute langue.

Bibliothèque standard seulement. Lancer avec : python3 -I mesurer_article.py --help
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

TYPES = ("fonctionnalite", "configuration", "reference", "depannage", "guide", "rubrique")
TYPE_PAR_DEFAUT = "fonctionnalite"

AIDE_DETAILLEE = """\
Types d'article (--type) :
  fonctionnalite  présente une fonction : à quoi elle sert, où la trouver, ses limites (défaut)
  configuration   tutoriel pas à pas : exige « Avant de commencer » et « Vérifier »
  reference       définition d'un indicateur, d'un réglage, d'un champ
  depannage       symptôme, cause, correction
  guide           bonnes pratiques, une règle par intertitre
  rubrique        page parent qui regroupe d'autres articles

Deux catégories de constats :
  À CORRIGER  règle objective non respectée : bloque (code de sortie 1)
  À VÉRIFIER  conseil ou doute à trancher à la lecture : ne bloque jamais

Codes de sortie :
  0  rien à corriger (des points « à vérifier » peuvent subsister)
  1  au moins un point « à corriger » (ou budget de longueur dépassé avec --comparer)
  2  erreur d'usage : fichier absent ou illisible, option invalide

Exemples :
  python3 -I mesurer_article.py article.md --type configuration
  python3 -I mesurer_article.py a.md b.md c.md --type guide --json
  python3 -I mesurer_article.py avant.md apres.md --type fonctionnalite --comparer
"""

MOTS_BANNIS = [
    (r"simplement", "simplement"), (r"facilement", "facilement"),
    (r"fluides?", "fluide"), (r"fluidité", "fluidité"),
    (r"en toute simplicité", "en toute simplicité"),
    (r"idéal(?:e|es|aux)?", "idéal"), (r"puissante?s?", "puissant"),
    (r"sans effort", "sans effort"), (r"n['’]hésitez pas", "n'hésitez pas"),
    (r"il est important de noter", "il est important de noter"),
    (r"en effet", "en effet"), (r"(?:comme|ainsi que) mentionné", "comme mentionné"),
    (r"de bien des façons", "de bien des façons"), (r"incontournables?", "incontournable"),
    (r"révolutionn\w*", "révolutionnaire"), (r"essentiel(?:le)?s?", "essentiel"),
]
ANNONCES = [r"^cette (page|section|rubrique|partie)\b", r"^ce (guide|document|article)\b",
            r"^dans cette (page|section)\b", r"^consultez cette page"]
JARGON_MOTS = ["endpoint", "payload", "token", "jeton", "webhook", "parsing", "scraping", "callback",
               "sandbox", "slug", "prompt", "header", "en-tête"]
JARGON_SIGLES = ["JSON", "API", "SDK", "CSP", "CORS", "SPA", "RGPD", "DPA", "OAuth", "JWT", "HTML",
                 "SMTP", "IMAP", "DNS", "SSO", "LLM", "RAG", "MX"]
EMOJIS_ENCADRE = "📘👍🚧❗🗒📌🔗👉ℹ⚠💡"
INTERTITRE_VAGUE = re.compile(
    r"^(généralités|informations?|détails?|introduction|divers|présentation|remarques?|autres?(?: \w+)?|overview|general)$", re.I)
ENCADRE_OK = re.compile(r"^>\s*\*\*(Note|Important|Astuce)\s*:?\s*\*\*\s*:?", re.I)
MOT = re.compile(r"[\wÀ-ÿ]+(?:['’\-][\wÀ-ÿ]+)*")
TITRES_AVANT = r"^#+\s*(Avant de commencer|Prérequis|Ce qu'il vous faut|Before you begin|Prerequisites)"
TITRES_VERIFIER = r"^#+\s*(Vérifier|Tester|Verify|Test )"
TITRES_LIMITES = r"^#+\s*(Limites|Ce que .* ne |Limitations)"
TITRES_SUITE = r"^#+\s*(Étapes suivantes|Pour aller plus loin|Et ensuite|Next steps)"


class ErreurUsage(Exception):
    """Erreur d'usage : fichier absent, illisible, option invalide (code de sortie 2)."""


def mots(s):
    return MOT.findall(s)


DIRECTIVE = re.compile(r"^(:{3,})\s*([a-z]+)\s*(.*?)\s*$")
FIN_DIRECTIVE = re.compile(r"^(:{3,})\s*$")
TITRES = {"steps", "tabs", "collapsible", "cards"}
SANS_TEXTE = {"video", "html", "brut"}          # leur corps n'est pas du texte à mesurer


def traduire_directives(md):
    """Les blocs de l'éditeur s'écrivent en « ::: » (voir references/guide-des-blocs.md). Pour mesurer, on les ramène
    à du markdown ordinaire : encadré -> citation, étape -> ligne numérotée, onglet / question -> texte gras,
    carte -> puce. Un bloc peut en contenir un autre.
    Retourne (markdown ordinaire, nombre de blocs par type)."""
    sortie, compte, pile, code = [], {}, [], None
    for ligne in md.split("\n"):
        dessus = pile[-1] if pile else None
        f = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", ligne)
        if f:
            if code is None: code = (f.group(1)[0], len(f.group(1)))
            elif f.group(1)[0] == code[0] and len(f.group(1)) >= code[1] and not f.group(2).strip(): code = None
        dans_code = code is not None or bool(f)
        if not dans_code:
            m = None if dessus and dessus["nom"] in SANS_TEXTE else DIRECTIVE.match(ligne)
            if m:
                nom = m.group(2)
                genre = (m.group(3).split() or ["info"])[0]
                pile.append({"nom": nom, "deux_points": len(m.group(1)), "etape": 0, "debut": True,
                             "etiquette": {"warning": "Important", "danger": "Important", "tip": "Astuce"}.get(genre, "Note")})
                compte[nom] = compte.get(nom, 0) + 1
                sortie.append(""); continue
            fin = FIN_DIRECTIVE.match(ligne)
            if fin and dessus and len(fin.group(1)) == dessus["deux_points"]:
                pile.pop(); sortie.append(""); continue
        if dessus and dessus["nom"] in SANS_TEXTE: continue
        if not dans_code:                        # réglages entre accolades : ils ne se lisent pas
            ligne = re.sub(r'(?<=[\])])\{(?:"(?:\\.|[^"\\])*"|[^}"])*\}', "", ligne)
            ligne = re.sub(r"\s*\{align=\w+\}\s*$", "", ligne)
        if dessus and dessus["nom"] == "callout" and not dans_code:
            if ligne.strip() and dessus["debut"]:
                ligne, dessus["debut"] = f"**{dessus['etiquette']} :** {ligne}", False
            sortie.append("> " + ligne if ligne.strip() else ">"); continue
        if dessus and dessus["nom"] in TITRES and ligne.startswith("#### ") and not dans_code:
            titre = re.sub(r"\s*\{[^}]*\}\s*$", "", ligne[5:].strip())
            if dessus["nom"] == "steps":
                dessus["etape"] += 1; sortie += ["", f"{dessus['etape']}. {titre}", ""]
            elif dessus["nom"] == "cards": sortie += ["", f"- **{titre}**", ""]
            else: sortie += ["", f"**{titre}**", ""]
            continue
        sortie.append(ligne)
    return "\n".join(sortie), compte


def composition(md):
    """Blocs enrichis au premier niveau de la page (des questions repliables qui se suivent = une FAQ) et encadrés collés."""
    ENRICHIS = {"callout", "steps", "tabs", "collapsible", "cards", "api", "html"}
    pile, code, n, avant, colles = [], None, 0, None, 0
    for ligne in md.split("\n"):
        f = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", ligne)
        if f:
            if code is None: code = (f.group(1)[0], len(f.group(1)))
            elif f.group(1)[0] == code[0] and len(f.group(1)) >= code[1] and not f.group(2).strip(): code = None
        m = None if code or f else DIRECTIVE.match(ligne)
        fin = None if code or f else FIN_DIRECTIVE.match(ligne)
        if m:
            nom = m.group(2)
            if not pile and nom in ENRICHIS:
                if not (nom == avant == "collapsible"): n += 1
                if nom == avant == "callout": colles += 1
                avant = nom
            pile.append(len(m.group(1)))
        elif fin and pile and len(fin.group(1)) == pile[-1]: pile.pop()
        elif not pile and ligne.strip(): avant = None
    return n, colles


def mesurer(md):
    """Retourne les mesures brutes d'un article markdown."""
    md = md.replace("\r\n", "\n")
    enrichis, encadres_colles = composition(md)
    md, riches = traduire_directives(md)
    sans_code = re.sub(r"```.*?```", "", md, flags=re.S)
    lignes = sans_code.splitlines()
    titre = None
    for i, ligne in enumerate(lignes):
        if ligne.strip():
            if ligne.startswith("# "):
                titre, lignes = ligne[2:].strip(), lignes[i + 1:]
            break
    corps = "\n".join(lignes)
    txt = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", corps)
    txt = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", txt)
    txt = re.sub(r"\[À VÉRIFIER[^\]]*\]", "", txt, flags=re.I)
    txt = re.sub(r"`[^`]*`", "X", txt)
    txt = re.sub(r"https?://\S+", "X", txt)
    lignes_texte = [x for x in txt.splitlines() if not x.strip().startswith("|")]
    texte = "\n".join(lignes_texte)
    nb_mots = len(mots(texte))

    sections, cur, cur_titre = [], [], "(avant le 1er intertitre)"
    for ligne in lignes_texte:
        m = re.match(r"^(#{1,4})\s+(.*)", ligne)
        if m:
            sections.append((cur_titre, len(mots("\n".join(cur)))))
            cur, cur_titre = [], m.group(2)
        else:
            cur.append(ligne)
    sections.append((cur_titre, len(mots("\n".join(cur)))))
    nb_inter = len(sections) - 1
    vagues = [t for t, _ in sections[1:] if INTERTITRE_VAGUE.match(t.strip(" *:?"))]

    blocs = [b.strip() for b in re.split(r"\n\s*\n", texte) if b.strip()]
    paras = [b for b in blocs if not re.match(r"^(#|[-*]\s|\d+\.\s|>)", b)]
    paras_longs = [(len(mots(p)), p[:90]) for p in paras if len(mots(p)) > 60]

    phrases = [p.strip() for p in re.split(r"(?<=[.!?])\**\s+|\n+", texte)
               if len(mots(p)) > 3 and not p.strip().startswith("#")]
    longueurs = [len(mots(p)) for p in phrases]
    phrases_longues = [(n, p[:90]) for n, p in zip(longueurs, phrases) if n > 25]

    etapes = re.findall(r"^\s*\d+\.\s+(.*)$", texte, re.M)
    etapes_longues = [(len(mots(e)), e[:90]) for e in etapes if len(mots(e)) > 25]
    etapes_sans_verbe = [e[:70] for e in etapes
                         if re.match(r"^(\*\*|le |la |les |l['’]|un |une |si |pour |il faut)", e, re.I)]

    premier = paras[0] if paras else ""
    premiere_phrase = re.split(r"(?<=[.!?])\s", premier.replace("\n", " "))[0][:220] if premier else ""
    pp = premiere_phrase.lower().lstrip("*_ ")
    ouverture = {
        "phrase": premiere_phrase,
        "absente": not premier,
        "annonce_la_page": any(re.search(a, pp) for a in ANNONCES),
        "parle_au_lecteur": bool(re.search(r"\b(vous|votre|vos|tu|ton|ta|tes|you|your)\b", pp))
        or bool(re.match(r"^[a-zé]+ez\b", pp)),
        "definition_en_gras": premier.lstrip().startswith("**"),
        "sans_phrase_d_accroche": bool(blocs) and bool(re.match(r"^(#|[-*]\s|\d+\.\s|>)", blocs[0])),
    }

    bas = texte.lower()
    bannis = sorted({nom for motif, nom in MOTS_BANNIS
                     if re.search(r"(?<![\wÀ-ÿ])" + motif + r"(?![\wÀ-ÿ])", bas)})
    hors_gras = re.sub(r"\*\*[^*]+\*\*", " ", texte)
    jargon = []
    for terme, drapeau in [(j, re.I) for j in JARGON_MOTS] + [(j, 0) for j in JARGON_SIGLES]:
        m = re.search(r"(?<![\w-])" + re.escape(terme) + r"(?![\w-])", hors_gras, drapeau)
        if m:
            ctx = hors_gras[max(0, m.start() - 40): m.end() + 60].replace("\n", " ")
            jargon.append((terme, ctx))

    blocs_encadres = [b.strip() for b in re.findall(r"(?:^>.*\n?)+", corps, re.M)]
    encadres_emoji = [b[:60] for b in blocs_encadres if any(c in b[1:6] for c in EMOJIS_ENCADRE)]
    encadres_hors_type = [b[:60] for b in blocs_encadres
                          if not ENCADRE_OK.match(b) and b[:60] not in encadres_emoji]

    images = re.findall(r"!\[([^\]]*)\]\(", sans_code)
    liens = re.findall(r"(?<!!)\[[^\]]+\]\([^)]+\)", sans_code)

    tables_non_annoncees = 0
    lignes_corps = corps.splitlines()
    for i, ligne in enumerate(lignes_corps):
        if ligne.strip().startswith("|") and (i == 0 or not lignes_corps[i - 1].strip().startswith("|")):
            avant = next((x.strip() for x in reversed(lignes_corps[:i]) if x.strip()), "")
            if not avant or avant.startswith("#"):
                tables_non_annoncees += 1

    def present(motif):
        return bool(re.search(motif, texte, re.I | re.M))

    return {
        "titre": titre,
        "mots": nb_mots,
        "intertitres": nb_inter,
        "intertitres_vagues": vagues,
        "mots_par_intertitre": round(nb_mots / max(1, nb_inter)),
        "section_la_plus_longue": max(sections, key=lambda s: s[1]),
        "titres_niveau1_dans_le_corps": len(re.findall(r"^# ", corps, re.M)),
        "paragraphes_plus_de_60_mots": paras_longs,
        "phrase_moyenne": round(statistics.mean(longueurs), 1) if longueurs else 0,
        "phrases_plus_de_25_mots": phrases_longues,
        "etapes": len(etapes),
        "etapes_plus_de_25_mots": etapes_longues,
        "etapes_sans_verbe_en_tete": etapes_sans_verbe,
        "ouverture": ouverture,
        "avant_de_commencer": present(TITRES_AVANT),
        "verifier": present(TITRES_VERIFIER),
        "limites": present(TITRES_LIMITES),
        "etapes_suivantes": present(TITRES_SUITE),
        "mots_bannis": bannis,
        "jargon_premiere_occurrence": jargon,
        "encadres": len(blocs_encadres),
        "blocs_riches": riches,
        "blocs_enrichis": enrichis,
        "encadres_colles": encadres_colles,
        "encadres_avec_emoji": encadres_emoji,
        "encadres_hors_type": encadres_hors_type,
        "images": len(images),
        "images_sans_texte_alt": sum(1 for a in images if not a.strip()),
        "liens": len(liens),
        "tableaux_non_annonces": tables_non_annoncees,
        "points_exclamation": texte.count("!"),
        "marqueurs_a_verifier": len(re.findall(r"\[(?:À|A) VÉRIFIER", md, re.I)),
    }


def constater(m, typ):
    """Sépare les constats en (à corriger, à vérifier), chacun étant (règle, message)."""
    c, v = [], []
    if m["mots"] == 0:
        return [("§1.1", "L'article est vide : aucun texte à mesurer (le titre seul ne compte pas).")], v
    o = m["ouverture"]
    # --- à corriger : règles objectives ---
    if o["absente"]:
        c.append(("§1.1", "Aucune phrase d'ouverture : l'article ne contient pas de paragraphe."))
    else:
        if o["annonce_la_page"]:
            c.append(("§1.1", "Ouverture : annonce la page au lieu de dire ce que le lecteur va pouvoir faire."))
        if o["sans_phrase_d_accroche"]:
            c.append(("§1.1", "Ouverture : l'article commence par un intertitre, une liste ou un encadré, sans phrase d'accroche."))
    if m["intertitres"] == 0 and m["mots"] > 300:
        c.append(("§3.2", f"{m['mots']} mots sans aucun intertitre (maximum conseillé : un intertitre tous les 150 mots)."))
    elif m["intertitres"] and m["mots_par_intertitre"] > 150:
        c.append(("§3.2", f"{m['mots_par_intertitre']} mots par intertitre en moyenne (plus de 150)."))
    if m["titres_niveau1_dans_le_corps"]:
        c.append(("§5.7", f"{m['titres_niveau1_dans_le_corps']} titre(s) de niveau 1 (#) dans le corps : le titre de l'article l'est déjà, passez les sections en ##."))
    if m["paragraphes_plus_de_60_mots"]:
        c.append(("§3.3", f"{len(m['paragraphes_plus_de_60_mots'])} paragraphe(s) de plus de 60 mots."))
    if m["etapes_plus_de_25_mots"]:
        c.append(("§2.2", f"{len(m['etapes_plus_de_25_mots'])} étape(s) de plus de 25 mots."))
    if m["mots_bannis"]:
        c.append(("§4.3", "Mots à bannir : " + ", ".join(m["mots_bannis"]) + "."))
    if m["images_sans_texte_alt"]:
        c.append(("§5.5", f"{m['images_sans_texte_alt']} image(s) sur {m['images']} sans texte alternatif."))
    if typ == "configuration":
        if not m["avant_de_commencer"]:
            c.append(("§2.1", "Pas de section « Avant de commencer » (ce qu'il faut avoir avant la première étape)."))
        if not m["verifier"]:
            c.append(("§2.7", "Pas de section « Vérifier que ça fonctionne »."))
    # --- à vérifier : conseils et doutes ---
    if not o["absente"] and not o["parle_au_lecteur"] and not (typ == "reference" and o["definition_en_gras"]):
        v.append(("§1.1", "La 1re phrase ne s'adresse pas au lecteur (« vous », verbe à l'impératif)."))
    if m["titre"] is None:
        v.append(("§5.7", "Pas de titre « # » en première ligne : le corps est mesuré depuis la première ligne. Normal si votre éditeur gère le titre à part."))
    if m["intertitres"] == 0 and 150 < m["mots"] <= 300:
        v.append(("§3.2", f"Aucun intertitre pour {m['mots']} mots : en prévoir un tous les 150 mots."))
    if m["phrases_plus_de_25_mots"]:
        v.append(("§4.2", f"{len(m['phrases_plus_de_25_mots'])} phrase(s) de plus de 25 mots."))
    if m["etapes_sans_verbe_en_tete"]:
        v.append(("§2.2", f"{len(m['etapes_sans_verbe_en_tete'])} étape(s) qui ne commencent pas par un verbe ou « Dans … »."))
    if m["jargon_premiere_occurrence"]:
        noms = ", ".join(j for j, _ in m["jargon_premiere_occurrence"])
        v.append(("§4.4", f"Termes techniques à expliquer à leur première apparition : {noms}."))
    if m["intertitres_vagues"]:
        noms = ", ".join(f"« {t} »" for t in m["intertitres_vagues"])
        v.append(("§5.7", f"Intertitre(s) trop vague(s) : {noms}. Dire ce qu'on y trouve ou fait."))
    if m["points_exclamation"]:
        v.append(("§4.7", f"{m['points_exclamation']} point(s) d'exclamation."))
    if m["encadres_avec_emoji"]:
        v.append(("§5.3", f"{len(m['encadres_avec_emoji'])} encadré(s) avec emoji : préférer Note, Important ou Astuce."))
    if m["encadres_hors_type"]:
        v.append(("§5.3", f"{len(m['encadres_hors_type'])} encadré(s) qui ne commencent pas par **Note :**, **Important :** ou **Astuce :**."))
    if m["blocs_enrichis"] > 3:
        v.append(("§5.3", f"{m['blocs_enrichis']} blocs enrichis : trois au plus, sinon plus rien ne ressort (blocs.md)."))
    if m["encadres_colles"]:
        v.append(("§5.3", "Deux encadrés à la suite : le lecteur saute les deux. Fusionner, ou en rendre un au texte."))
    if m["tableaux_non_annonces"]:
        v.append(("§5.6", f"{m['tableaux_non_annonces']} tableau(x) qui ne sont pas annoncés par une phrase."))
    if m["mots"] > 300 and m["images"] == 0 and typ != "rubrique":
        v.append(("§5.4", "Aucune capture ni schéma : prévoir un visuel par section importante."))
    if m["mots"] < 80 and typ != "rubrique":
        v.append(("§3.5", f"Seulement {m['mots']} mots : fusionner dans l'article parent ?"))
    if typ in ("configuration", "fonctionnalite", "reference") and not m["etapes_suivantes"]:
        v.append(("§5.8", "Pas de fin « Étapes suivantes »."))
    if typ == "fonctionnalite" and not m["limites"]:
        v.append(("§4.6", "Aucune section « Limites » : si la fonction a des limites, les nommer."))
    if typ == "rubrique" and m["liens"] == 0:
        v.append(("§1.1", "Une page de rubrique sans aucun lien vers ses articles."))
    if m["marqueurs_a_verifier"]:
        v.append(("§4.5", f"{m['marqueurs_a_verifier']} marqueur(s) [À VÉRIFIER] restant(s) : à résoudre avant toute publication."))
    return c, v


def comparer(avant, apres):
    """Compare deux mesures et applique le budget de longueur (regles.md §3.7)."""
    if avant["mots"] == 0:
        plafond = None
    else:
        plafond = avant["mots"] if avant["mots"] > 600 else round(avant["mots"] * 1.3)
    tenu = plafond is None or apres["mots"] <= plafond
    return {"mots_avant": avant["mots"], "mots_apres": apres["mots"], "plafond": plafond, "budget_tenu": tenu}


def lire(chemin):
    p = Path(chemin)
    if not p.exists():
        raise ErreurUsage(f"fichier introuvable : {chemin}")
    if p.is_dir():
        raise ErreurUsage(f"{chemin} est un dossier ; indiquez un fichier .md")
    try:
        return p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise ErreurUsage(f"{chemin} n'est pas du texte UTF-8 ; enregistrez-le en UTF-8 puis relancez")
    except OSError as e:
        raise ErreurUsage(f"{chemin} est illisible ({e.strerror or e})")


def afficher(chemin, m, c, v):
    print(f"\n=== {chemin}  ·  {m['titre'] or '(sans titre)'}")
    print(f"mots {m['mots']} · intertitres {m['intertitres']} ({m['mots_par_intertitre']} mots/intertitre) · "
          f"phrase moy. {m['phrase_moyenne']} · étapes {m['etapes']} · images {m['images']} · encadrés {m['encadres']} · "
          f"blocs enrichis {m['blocs_enrichis']}")
    if m["ouverture"]["phrase"]:
        print(f"ouverture : « {m['ouverture']['phrase']} »")
    nom, n = m["section_la_plus_longue"]
    print(f"section la plus longue : « {nom} » ({n} mots)")
    print(f"\nÀ CORRIGER ({len(c)}) : bloquant" if c else "\nÀ CORRIGER (0) : rien de bloquant")
    for i, (regle, msg) in enumerate(c, 1):
        print(f"  {i}. {msg} (regles.md {regle})")
    print(f"\nÀ VÉRIFIER ({len(v)}) : conseil, à trancher à la lecture" if v else "\nÀ VÉRIFIER (0)")
    for i, (regle, msg) in enumerate(v, 1):
        print(f"  {i}. {msg} (regles.md {regle})")
    if m["jargon_premiere_occurrence"]:
        print("\nTermes techniques (1re occurrence), sont-ils expliqués ?")
        for terme, ctx in m["jargon_premiere_occurrence"]:
            print(f"  · {terme:10} …{ctx}…")
    for cle, lib in [("paragraphes_plus_de_60_mots", "Paragraphes de plus de 60 mots"),
                     ("etapes_plus_de_25_mots", "Étapes de plus de 25 mots")]:
        if m[cle]:
            print(f"\n{lib} :")
            for n, t in m[cle][:6]:
                print(f"  {n:4} « {t}… »")
    if m["etapes_sans_verbe_en_tete"]:
        print("\nÉtapes qui ne commencent pas par un verbe :")
        for t in m["etapes_sans_verbe_en_tete"][:6]:
            print(f"  « {t}… »")


def afficher_comparaison(cmp, x, y, typ):
    print("\n=== Comparaison avant → après")
    for k in ("mots", "intertitres", "mots_par_intertitre", "phrase_moyenne", "etapes", "images", "encadres"):
        print(f"  {k:22} {x[k]!s:>6} → {y[k]!s:<6}")
    n_x, n_y = len(constater(x, typ)[0]), len(constater(y, typ)[0])
    print(f"  {'points à corriger':22} {n_x:>6} → {n_y:<6}")
    if cmp["plafond"] is None:
        print("\nBudget : non applicable (l'original est vide).")
    else:
        verdict = "tenu" if cmp["budget_tenu"] else "DÉPASSÉ : refaire une passe de coupe"
        print(f"\nBudget de longueur : {cmp['mots_apres']} mots pour un plafond de {cmp['plafond']} → {verdict}")


def type_valide(valeur):
    if valeur not in TYPES:
        raise argparse.ArgumentTypeError(f"type inconnu « {valeur} », choisissez parmi : {', '.join(TYPES)}")
    return valeur


class Parseur(argparse.ArgumentParser):
    def error(self, message):
        raise ErreurUsage(message + " (voir --help)")


def construire_parseur():
    p = Parseur(
        prog="mesurer_article.py", add_help=False, formatter_class=argparse.RawDescriptionHelpFormatter,
        usage="python3 -I mesurer_article.py FICHIER [FICHIER ...] [--type TYPE] [--json] [--comparer]",
        description="Mesure un ou plusieurs articles de centre d'aide (markdown) et sépare ce qui est à corriger "
                    "(bloquant) de ce qui est à vérifier (conseil).",
        epilog=AIDE_DETAILLEE)
    g1 = p.add_argument_group("Arguments")
    g1.add_argument("fichiers", nargs="*", metavar="FICHIER", help="un ou plusieurs fichiers markdown (UTF-8)")
    g2 = p.add_argument_group("Options")
    g2.add_argument("--type", type=type_valide, default=None, metavar="TYPE",
                    help=f"type de l'article : {', '.join(TYPES)} (défaut : {TYPE_PAR_DEFAUT}, avec une note si omis)")
    g2.add_argument("--json", action="store_true", help="sortie JSON sur la sortie standard (notes sur la sortie d'erreur)")
    g2.add_argument("--comparer", action="store_true",
                    help="avec exactement deux fichiers (avant, après) : compare et applique le budget de longueur")
    g2.add_argument("-h", "--help", action="help", help="affiche cette aide et quitte")
    return p


def principal(argv=None):
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    parseur = construire_parseur()
    try:
        a = parseur.parse_args(argv)
        if not a.fichiers:
            raise ErreurUsage("aucun fichier indiqué : donnez au moins un fichier .md (voir --help)")
        if a.comparer and len(a.fichiers) != 2:
            raise ErreurUsage("--comparer demande exactement deux fichiers : l'article avant, puis l'article après")
        contenus = [(f, lire(f)) for f in a.fichiers]
    except ErreurUsage as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2

    typ = a.type or TYPE_PAR_DEFAUT
    if a.type is None:
        print(f"Note : --type non précisé, « {TYPE_PAR_DEFAUT} » appliqué par défaut. Précisez --type "
              f"({', '.join(t for t in TYPES if t != TYPE_PAR_DEFAUT)}) pour activer les contrôles propres au type.",
              file=sys.stderr)

    resultats = []
    for chemin, md in contenus:
        m = mesurer(md)
        c, v = constater(m, typ)
        resultats.append((chemin, m, c, v))
    cmp = comparer(resultats[0][1], resultats[1][1]) if a.comparer else None

    bloquant = any(r[2] for r in resultats) or (cmp is not None and not cmp["budget_tenu"])
    code = 1 if bloquant else 0

    if a.json:
        sortie = {
            "type": typ, "type_par_defaut": a.type is None,
            "resultats": [{"fichier": f, "titre": m["titre"], "mesures": m,
                           "a_corriger": [{"regle": r, "message": t} for r, t in c],
                           "a_verifier": [{"regle": r, "message": t} for r, t in v]}
                          for f, m, c, v in resultats],
            "comparaison": cmp, "code_sortie": code,
        }
        print(json.dumps(sortie, ensure_ascii=False, indent=1))
    else:
        for f, m, c, v in resultats:
            afficher(f, m, c, v)
        if cmp:
            afficher_comparaison(cmp, resultats[0][1], resultats[1][1], typ)
        total_c = sum(len(r[2]) for r in resultats)
        total_v = sum(len(r[3]) for r in resultats)
        print(f"\nRésultat : {total_c} à corriger, {total_v} à vérifier → code de sortie {code}")
    return code


if __name__ == "__main__":
    sys.exit(principal())
