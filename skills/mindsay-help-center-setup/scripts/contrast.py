#!/usr/bin/env python3
"""Contraste WCAG des paires de couleurs dont un centre d'aide dépend, lu dans un brief.json.

    python3 scripts/contrast.py brief.json

Contrôle texte/fond, texte secondaire/fond, texte discret/fond (4,5:1), principale sur fond et blanc sur principale (boutons, 4,5:1),
texte du bandeau/fond du bandeau (4,5:1), bordure/fond (information). Code de sortie 1 si une paire de texte est sous 4,5.
"""
import json, sys

def lum(h):
    h = h.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)

if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
    sys.exit(__doc__)
try:
    brief = json.load(open(sys.argv[1], encoding="utf-8"))
except OSError:
    sys.exit("Brief introuvable : %s. Le produire : python3 scripts/make_brief.py ..." % sys.argv[1])
except ValueError as e:
    sys.exit("%s n'est pas du JSON valide (%s)." % (sys.argv[1], e))
B = brief["brand"]
bg = B.get("bg", "#FFFFFF")
pairs = [("texte sur fond", B.get("text", "#111827"), bg, 4.5), ("texte secondaire sur fond", B.get("textSecondary"), bg, 4.5),
         ("texte discret sur fond", B.get("textMuted"), bg, 4.5), ("couleur principale sur fond (liens)", B.get("primary"), bg, 4.5),
         ("blanc sur couleur principale (boutons)", "#FFFFFF", B.get("primary"), 4.5), ("texte du bandeau sur fond du bandeau", B.get("heroText", "#FFFFFF"), B.get("heroBg", B.get("primary")), 4.5),
         ("bordure sur fond (information)", B.get("border"), bg, 0)]
bad = 0
for name, fg, back, need in pairs:
    if not fg or not back:
        continue
    r = ratio(fg, back)
    ok = r >= need
    bad += (not ok)
    print("%-28s %s on %s  %.2f:1  %s" % (name, fg, back, r, "ok" if ok else "TROP BAS (il faut %.1f) → assombrir ou éclaircir cette couleur" % need))
sys.exit(1 if bad else 0)
