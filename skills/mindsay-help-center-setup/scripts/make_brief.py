#!/usr/bin/env python3
"""Modèle de secteur + sonde de marque + contenu réel  ->  brief.json (entrée de build_document.py).

    python3 scripts/make_brief.py --recipe retail --probe probe.json --content content.json --name "Centre d'aide X" \
        [--mode hosted|embedded] [--preset clean|editorial|soft] [--out brief.json]

probe.json   (from brand_probe.js, completed by hand)  : {"brand": {...}, "assets": [...]}   see reference/brand.md
content.json (from the base and the client's site)      : {"sections": [...], "faq": [...], "shortcuts": [...], "channels": [...],
                                                           "urgent": "...", "urgent_channels": [...], "hero": {"title":..., "subtitle":..., "examples": [...]}}
Blocks that need content you do not have (empty $URGENT, no channels...) are dropped, never invented.
"""
import argparse, copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def tok(v, content, hero_bg):
    """Resolve $TOKENS in a block; return None when the block has nothing to show."""
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            r = tok(x, content, hero_bg)
            if r is None and k in ("pins", "sections", "items", "channels", "text"):
                return None
            out[k] = r
        return out
    if isinstance(v, list):
        return [tok(x, content, hero_bg) for x in v]
    if isinstance(v, str) and v.startswith("$"):
        name = v[1:]
        n = None
        if "(" in name:
            name, n = name[:-1].split("(")
            n = int(n)
        if name == "HERO_BG":
            return hero_bg
        src = {"SECTIONS": "sections", "FAQ": "faq", "SHORTCUTS": "shortcuts", "CHANNELS": "channels",
               "URGENT_CHANNELS": "urgent_channels", "URGENT": "urgent", "POPULAR": "faq"}[name]
        val = content.get(src)
        if not val:
            return None
        return val[:n] if n and isinstance(val, list) else val
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--recipe", default="generic")
    ap.add_argument("--probe", required=True)
    ap.add_argument("--content", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--mode", default="hosted")
    ap.add_argument("--preset")
    ap.add_argument("--out", default="brief.json")
    a = ap.parse_args()
    recipes = json.load(open(os.path.join(HERE, "recipes.json"), encoding="utf-8"))
    r = recipes.get(a.recipe) or sys.exit("Modèle de secteur inconnu « %s ». Choisir parmi : %s (voir references/secteurs.md)." % (a.recipe, ", ".join(k for k in recipes if not k.startswith("_"))))
    for label, path in (("la sonde de marque (probe.json)", a.probe), ("le contenu (content.json)", a.content)):
        if not os.path.isfile(path):
            sys.exit("Fichier introuvable : %s (%s). Voir references/marque.md pour la sonde, references/brief.md pour le contenu." % (path, label))
    try:
        probe = json.load(open(a.probe, encoding="utf-8"))
        content = json.load(open(a.content, encoding="utf-8"))
    except ValueError as e:
        sys.exit("JSON invalide : %s" % e)
    if "brand" not in probe:
        sys.exit("%s ne contient pas la clé « brand » : voir references/marque.md (sortie de brand_probe.js, complétée à la main)." % a.probe)
    brand = copy.deepcopy(probe["brand"])
    brand.setdefault("radius", r["radius"])
    brand.setdefault("cardStyle", r["cardStyle"])
    hero_bg = brand.get("heroBg") or brand.get("primary", "#2563EB")
    home = []
    for b in r["home"]:
        nb = tok(b, content, hero_bg)
        if nb is not None and not (nb.get("kind") == "message" and not nb.get("text")):
            home.append(nb)
    hero = copy.deepcopy(r["hero"])
    ch = content.get("hero", {})
    hero["title"] = ch.get("title") or hero.get("title") or "Comment pouvons‑nous vous aider ?"
    if ch.get("subtitle"):
        hero["subtitle"] = ch["subtitle"]
    if ch.get("examples"):
        hero.setdefault("search", {})["examples"] = ch["examples"][:6]
    if hero.get("bg") == "image" and not probe.get("heroImageStem"):
        hero["bg"] = "color"
    if hero.get("bg") == "image":
        hero["image"] = probe["heroImageStem"]
    brief = {"name": a.name, "mode": a.mode, "locale": content.get("locale", "fr"), "recipe": a.recipe, "css_preset": a.preset or r["preset"],
             "titleCase": r["titleCase"], "brand": brand, "assets": probe.get("assets", []), "hero": hero, "home": home,
             "inner": content.get("inner", {"article": {"toc": True}, "below": [], "top": []})}
    if content.get("chrome"):
        brief["chrome"] = content["chrome"]
    json.dump(brief, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("brief ->", a.out, "|", len(home), "blocs d'accueil | préset", brief["css_preset"], "| modèle", a.recipe, "(", r["why"], ")")


if __name__ == "__main__":
    main()
