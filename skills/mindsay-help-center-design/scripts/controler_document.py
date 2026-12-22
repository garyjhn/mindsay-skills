#!/usr/bin/env python3
"""Contrôle hors ligne d'un document de centre d'aide (et de son CSS) avant écriture dans le Studio.

    python3 scripts/controler_document.py document.json [--css style.css] [--contrat <dossier du contrat>]

Vérifie, sans réseau ni clé :
  - les clés du document contre le contrat (`HelpCenterDocumentDTO` de core.yaml : objet fermé) ;
  - les règles que le Studio applique : identifiants `blc_…` / `pg_…`, `componentOrder` = permutation des composants,
    pages qui ne citent que des composants existants, adresses de pages (réservées, doublons), `styleName`,
    plafonds (12 liens, 50 épinglés, 4 canaux, 4 polices, 200 composants, 50 pages), liens vers une page qui existe,
    icônes déclarées dans `files`, adresses de contact en https:// ou mailto: ou tel: ;
  - le CSS (avec --css) : mêmes contrôles que preparer_css.py, noms publics lus dans public-names.ts.
Les marques <<ARTICLE:…>> <<SECTION:…>> <<FILE:…>> sont acceptées (elles sont résolues à l'écriture).
Le contrat vient de --contrat, de MINDSAY_CONTRACT_DIR, sinon de la copie fournie avec mindsay-api.
Code de sortie : 0 = PASS, 1 = erreurs, 2 = erreur d'usage. Bibliothèque standard seule.
"""
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import preparer_css  # noqa: E402

RESERVES = {"s", "section", "article", "search", "md", "share-card", "home", "sitemaps", "llms.txt"}
CONTRAT = "core.yaml"
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
MARQUE = re.compile(r"<<([A-Z_]+)(?::([^>]*))?>>")


def trouver_contrat(explicite=None):
    """Dossier du contrat, ou None."""
    import contrat
    return contrat.trouver(explicite)[0]


def cles_contrat(racine, schema="HelpCenterDocumentDTO"):
    """Clés autorisées à la racine du document, lues dans core.yaml (sans dépendance YAML)."""
    lignes = open(os.path.join(racine, CONTRAT), encoding="utf-8").read().splitlines()
    debut = next((i for i, l in enumerate(lignes) if l.rstrip() == "    %s:" % schema), None)
    if debut is None:
        raise ValueError("schéma %s introuvable dans core.yaml" % schema)
    cles, dans = [], False
    for l in lignes[debut + 1:]:
        if l.startswith("    ") and not l.startswith("     ") and l.strip():
            break
        if l.rstrip() == "      properties:":
            dans = True
            continue
        if dans:
            m = re.match(r"^        ([A-Za-z0-9_]+):\s*$", l)
            if m:
                cles.append(m.group(1))
            elif l.strip() and not l.startswith("         ") and not l.startswith("        #") and not l.startswith("        -"):
                if re.match(r"^      \S", l):
                    break
    return cles


def controler(doc, css=None, racine=None):
    """Retourne (erreurs, notes)."""
    err, notes = [], []
    e = err.append
    for k in doc:
        if k.startswith("_"):
            notes.append("clé « %s » ignorée (commentaire : à retirer avant l'écriture)" % k)
    d = {k: v for k, v in doc.items() if not k.startswith("_")}
    if d.get("schemaVersion") != 2:
        e("schemaVersion doit valoir 2")
    if racine:
        try:
            ok = set(cles_contrat(racine))
            for k in d:
                if ok and k not in ok:
                    e("clé « %s » absente du contrat (objet fermé) : permises : %s" % (k, ", ".join(sorted(ok))))
        except (OSError, ValueError) as ex:
            e("contrat illisible : %s" % ex)
    comps = d.get("components") or {}
    if len(comps) > 200:
        e("plus de 200 composants")
    for cid, c in comps.items():
        if not re.fullmatch(r"blc_[A-Za-z0-9]{1,40}", cid):
            e("identifiant de composant « %s » : attendu blc_ + lettres/chiffres (≤ 40)" % cid)
        if c.get("type") not in {"articles", "sections", "links", "content", "message", "html", "search", "contact", "feedback", "separator"}:
            e("%s : type « %s » inconnu" % (cid, c.get("type")))
        sn = c.get("styleName")
        if sn is not None and not re.fullmatch(r"[a-z0-9-]{1,63}", sn):
            e("%s : styleName « %s » doit suivre ^[a-z0-9-]{1,63}$ (minuscules, chiffres, tirets)" % (cid, sn))
        s = c.get("settings") or {}
        if c.get("type") == "links":
            items = s.get("items") or []
            if len(items) > 12:
                e("%s : plus de 12 liens" % cid)
            for it in items:
                k = it.get("kind")
                if k not in ("article", "section", "page", "url"):
                    e("%s : lien « %s » : kind « %s » inconnu" % (cid, it.get("title"), k))
                elif not it.get(k):
                    e("%s : lien « %s » : la cible doit être sous la clé « %s » (pas articleId/sectionId)" % (cid, it.get("title"), k))
        if c.get("type") == "articles":
            pins = [p.get("articleId") for p in (s.get("pins") or [])]
            if len(pins) > 50:
                e("%s : plus de 50 articles épinglés" % cid)
            if len(set(pins)) != len(pins):
                e("%s : un article est épinglé deux fois" % cid)
            if s.get("style") not in (None, "list", "card", "cards", "faq"):
                e("%s : style « %s » inconnu (list, card, faq)" % (cid, s.get("style")))
        if c.get("type") == "contact":
            ch = s.get("channels") or []
            if len(ch) > 4:
                e("%s : plus de 4 canaux de contact" % cid)
            for x in ch:
                if not re.match(r"^(https://|mailto:|tel:)", x.get("href", "")):
                    e("%s : canal « %s » : href doit commencer par https://, mailto: ou tel:" % (cid, x.get("label")))
    ordre = d.get("componentOrder")
    if ordre is not None and sorted(ordre) != sorted(comps):
        e("componentOrder doit contenir exactement les composants, une fois chacun (manque : %s ; en trop : %s)" %
          (sorted(set(comps) - set(ordre)), sorted(set(ordre) - set(comps))))
    pages = d.get("pages") or {}
    page_ids = {p.get("id") for p in pages.get("custom", [])}
    if len(page_ids) + 1 > 50:
        e("plus de 50 pages (accueil comprise)")
    slugs = set()
    listes = [("accueil", (pages.get("home") or {}).get("components", []))]
    for p in pages.get("custom", []):
        if not re.fullmatch(r"pg_[A-Za-z0-9]{1,40}", p.get("id", "")):
            e("page « %s » : identifiant attendu pg_ + lettres/chiffres" % p.get("name"))
        sl = p.get("slug", "")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", sl) or sl in RESERVES or re.fullmatch(r"\d+(-.*)?", sl) or sl.startswith(("article-", "section-")):
            e("page « %s » : adresse « %s » refusée (forme, réservée ou numérique)" % (p.get("name"), sl))
        if sl in slugs:
            e("adresse de page en double : %s" % sl)
        slugs.add(sl)
        if p.get("styleName") and not re.fullmatch(r"[a-z0-9-]{1,63}", p["styleName"]):
            e("page « %s » : styleName invalide" % p.get("name"))
        listes.append((p.get("name"), p.get("components", [])))
    for nom, ids in listes:
        for i in ids:
            if i not in comps:
                e("la page « %s » cite le composant « %s » qui n'existe pas" % (nom, i))
    fichiers = {f.get("id") for f in d.get("files") or []}
    for cid, c in comps.items():
        for it in (c.get("settings") or {}).get("items") or []:
            if it.get("kind") == "page" and it.get("page") not in page_ids and it.get("page") != "home":
                e("%s : le lien « %s » vise la page « %s » qui n'existe pas" % (cid, it.get("title"), it.get("page")))
            if it.get("icon") and it["icon"] not in fichiers:
                e("%s : l'icône « %s » n'est pas déclarée dans files" % (cid, it["icon"]))
    for f in d.get("files") or []:
        if f.get("kind") not in ("image", "icon", "font"):
            e("fichier « %s » : kind doit être image, icon ou font" % f.get("name"))
    th = d.get("theme") or {}
    if not 0 <= th.get("radius", 0) <= 24:
        e("theme.radius hors de 0 à 24")
    if len(th.get("fonts") or []) > 4:
        e("plus de 4 polices")
    for k, v in (th.get("tokens") or {}).items():
        if k in ("bg", "text", "accent", "border", "heroBg", "primary", "heroText", "textMuted", "textSecondary") and not HEX.match(str(v)):
            e("theme.tokens.%s = « %s » : attendu #RRGGBB" % (k, v))
    for m in MARQUE.finditer(json.dumps(d, ensure_ascii=False)):
        if m.group(1) not in ("ARTICLE", "SECTION", "FILE", "FILE_URL"):
            e("marque inconnue <<%s>>" % m.group(1))
    # traductions : chaque clé pointe vers un composant ou une page qui existe
    for lang, kv in (d.get("texts") or {}).items():
        for k in kv:
            m = re.match(r"components\.(blc_[A-Za-z0-9]+)\.", k)
            if m and m.group(1) not in comps:
                e("texts.%s : « %s » vise un composant inexistant" % (lang, k))
            m = re.match(r"pages\.custom\.(pg_[A-Za-z0-9]+)\.", k)
            if m and m.group(1) not in page_ids:
                e("texts.%s : « %s » vise une page inexistante" % (lang, k))
    if css is not None:
        noms = None
        if racine:
            chemin = os.path.join(racine, preparer_css.NOMS_REL)
            if os.path.isfile(chemin):
                noms = preparer_css.lire_noms(chemin)
            else:
                notes.append("public-names.ts introuvable : noms publics du CSS non vérifiés")
        sn = tuple(c.get("styleName") for c in comps.values() if c.get("styleName")) + tuple(p.get("styleName") for p in pages.get("custom", []) if p.get("styleName"))
        err.extend(preparer_css.controler(css, noms, sn))
    return err, notes


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2 if not argv else 0
    chemin, css_f, racine = argv[0], None, None
    i = 1
    while i < len(argv):
        if argv[i] == "--css" and i + 1 < len(argv):
            css_f = argv[i + 1]
        elif argv[i] == "--contrat" and i + 1 < len(argv):
            racine = argv[i + 1]
        else:
            print("option inconnue ou incomplète : %s" % argv[i], file=sys.stderr)
            return 2
        i += 2
    if not os.path.isfile(chemin):
        print("controler_document : fichier introuvable : %s\n  → donnez le document.json à contrôler (voir examples/maison-lumen/document-extrait.json)" % chemin, file=sys.stderr)
        return 2
    try:
        doc = json.load(open(chemin, encoding="utf-8"))
    except ValueError as ex:
        print("controler_document : %s n'est pas un JSON valide (%s)" % (chemin, ex), file=sys.stderr)
        return 2
    css = None
    if css_f:
        if not os.path.isfile(css_f):
            print("controler_document : CSS introuvable : %s" % css_f, file=sys.stderr)
            return 2
        css = preparer_css.substituer(open(css_f, encoding="utf-8").read())
    fr = trouver_contrat(racine)
    if not fr:
        print("avertissement : contrat introuvable : clés du document non comparées. Installer le skill mindsay-api à côté de celui-ci (il fournit le contrat). Voir `python3 scripts/preflight.py`", file=sys.stderr)
    elif fr == __import__("contrat").FOURNI:
        print("  · " + __import__("contrat").MESSAGE_FOURNI)
    err, notes = controler(doc, css, fr)
    for n in notes:
        print("  · " + n)
    for x in err:
        print("  ✗ " + x)
    print("PASS" if not err else "FAIL : %d erreur(s)" % len(err))
    return 0 if not err else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
