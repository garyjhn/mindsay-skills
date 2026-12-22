#!/usr/bin/env python3
"""Contrastes WCAG d'une palette de centre d'aide, avec la correction à faire.

    python3 scripts/contraste.py palette.json            # palette = brief ou fichier au format ci-dessous
    python3 scripts/contraste.py --paire "#6B7280" "#FFFFFF"   # une seule paire (texte, fond)

Format de palette.json (les clés absentes sont ignorées) :
    {"bg": "#FFFFFF", "text": "#212529", "textSecondary": "#475569", "textMuted": "#6B7280",
     "primary": "#B4532A", "heroBg": "#3B1E12", "heroText": "#FFFFFF", "border": "#E2E8F0"}
Un brief du skill mindsay-help-center-setup (clé "brand") est accepté tel quel.

Seuils : texte courant 4,5:1 ; bordure : information seulement. Pour chaque paire trop basse, le script
propose la couleur la plus proche qui passe (même teinte, plus foncée ou plus claire) : à reprendre dans la palette,
puis relancer jusqu'à « PASS ». Code de sortie : 0 = PASS, 1 = au moins une paire trop basse, 2 = erreur d'usage.
Aucune dépendance (bibliothèque standard).
"""
import colorsys
import json
import os
import re
import sys

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def hex_ok(h):
    return isinstance(h, str) and bool(HEX.match(h))


def luminance(h):
    h = h.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def corriger(fg, fond, seuil=4.5):
    """Plus proche couleur de même teinte qui atteint le seuil sur ce fond (on fonce ou on éclaircit selon le fond)."""
    r, g, b = [int(fg.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    sens = -1 if luminance(fond) > 0.4 else 1
    for i in range(1, 101):
        l2 = min(1, max(0, l + sens * i / 100))
        rr, gg, bb = colorsys.hls_to_rgb(h, l2, s)
        cand = "#%02X%02X%02X" % (round(rr * 255), round(gg * 255), round(bb * 255))
        if ratio(cand, fond) >= seuil:
            return cand
    return "#000000" if sens < 0 else "#FFFFFF"


def paires(p):
    bg = p.get("bg", "#FFFFFF")
    liste = [
        ("texte sur fond", "text", p.get("text"), bg, 4.5),
        ("texte secondaire sur fond", "textSecondary", p.get("textSecondary"), bg, 4.5),
        ("texte discret sur fond", "textMuted", p.get("textMuted"), bg, 4.5),
        ("couleur d'action sur fond (liens)", "primary", p.get("primary"), bg, 4.5),
        ("blanc sur couleur d'action (boutons)", None, "#FFFFFF" if p.get("primary") else None, p.get("primary"), 4.5),
        ("texte du bandeau sur fond du bandeau", "heroText", p.get("heroText", "#FFFFFF"), p.get("heroBg", p.get("primary")), 4.5),
        ("bordure sur fond (information)", "border", p.get("border"), bg, 0),
    ]
    return [x for x in liste if x[2] and x[3]]


def evaluer(p):
    """Retourne la liste des résultats {nom, cle, fg, fond, ratio, seuil, ok, correction}."""
    out = []
    for nom, cle, fg, fond, seuil in paires(p):
        for c in (fg, fond):
            if not hex_ok(c):
                raise ValueError("couleur invalide « %s » (attendu #RRGGBB) dans la paire « %s »" % (c, nom))
        r = ratio(fg, fond)
        ok = r >= seuil
        corr = None
        if not ok:
            # blanc sur couleur d'action : on corrige le fond (la couleur d'action), pas le blanc
            corr = corriger(fond, fg, seuil) if cle is None else corriger(fg, fond, seuil)
        out.append({"nom": nom, "cle": cle or "primary", "fg": fg, "fond": fond, "ratio": round(r, 2), "seuil": seuil, "ok": ok, "correction": corr})
    return out


def charger(chemin):
    if not os.path.isfile(chemin):
        sys.exit("contraste : fichier introuvable : %s\n  → donnez un palette.json (voir l'en-tête : python3 scripts/contraste.py --help)" % chemin)
    try:
        d = json.load(open(chemin, encoding="utf-8"))
    except ValueError as e:
        sys.exit("contraste : %s n'est pas un JSON valide (%s)" % (chemin, e))
    return d.get("brand", d) if isinstance(d, dict) else sys.exit("contraste : le JSON doit être un objet")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2 if not argv else 0
    try:
        if argv[0] == "--paire":
            if len(argv) != 3:
                print("usage : contraste.py --paire \"#TEXTE\" \"#FOND\"", file=sys.stderr)
                return 2
            res = evaluer({"bg": argv[2], "text": argv[1]})[:1]
        else:
            res = evaluer(charger(argv[0]))
    except ValueError as e:
        print("contraste : %s" % e, file=sys.stderr)
        return 2
    for r in res:
        etat = "ok" if r["ok"] else "TROP BAS (il faut %.1f)" % r["seuil"]
        print("%-40s %s sur %s  %5.2f:1  %s" % (r["nom"], r["fg"], r["fond"], r["ratio"], etat))
        if r["correction"]:
            champ = "la couleur d'action (primary)" if r["nom"].startswith("blanc") else "« %s »" % r["cle"]
            print("   → remplacer %s par %s (même teinte) : %.2f:1" % (champ, r["correction"], ratio(r["correction"], r["fond"] if not r["nom"].startswith("blanc") else r["fg"])))
    mauvais = [r for r in res if not r["ok"]]
    print("\n" + ("PASS : toutes les paires de texte passent." if not mauvais else "FAIL : %d paire(s) à corriger, puis relancer." % len(mauvais)))
    return 1 if mauvais else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
