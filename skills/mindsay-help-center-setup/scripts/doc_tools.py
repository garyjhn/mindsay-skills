"""Petits outils sur le document du centre, testables hors ligne."""


def prune_empty(doc):
    """Retire les composants qui n'afficheraient rien (articles à la main sans épinglé, rubriques sans identifiant,
    liens sans élément, contact sans canal) et leurs mentions dans les pages. Rend la liste des noms retirés."""
    removed = []
    comps = doc.get("components", {})
    for cid, c in list(comps.items()):
        s = c.get("settings", {}) or {}
        t = c.get("type")
        empty = ((t == "articles" and s.get("mode") == "manual" and not s.get("pins"))
                 or (t == "sections" and not s.get("sectionIds"))
                 or (t == "links" and not s.get("items"))
                 or (t == "contact" and not s.get("channels")))
        if empty:
            removed.append(c.get("name") or cid)
            del comps[cid]
    gone = set(removed)
    keep = lambda ids: [i for i in ids or [] if i in comps]
    if "componentOrder" in doc:
        doc["componentOrder"] = keep(doc["componentOrder"])
    pages = doc.get("pages", {})
    if "home" in pages and "components" in pages["home"]:
        pages["home"]["components"] = keep(pages["home"]["components"])
    for p in pages.get("custom", []):
        p["components"] = keep(p.get("components"))
    inner = pages.get("internal", {})
    if "top" in inner:
        inner["top"] = keep(inner["top"])
    slots = inner.get("article", {}).get("slots", {})
    for k in ("below", "aside"):
        if k in slots:
            slots[k] = keep(slots[k])
    return sorted(gone)


def seo_body(name, description, language):
    """Corps du PATCH /core/admin/help-centers/<id>/seo : le « nom dans Google » du centre, dans la langue d'écriture de la base.
    Les autres langues sont traduites par Mindsay tant qu'on ne les corrige pas. Nom 60 caractères au plus, description 300 (160 affichés)."""
    name = (name or "").strip()
    if not name:
        raise ValueError("Le nom du centre est vide : rien à régler dans Google.")
    if len(name) > 60:
        raise ValueError("Le nom du centre fait %d caractères : 60 au plus pour Google." % len(name))
    loc = {"title": name}
    if description:
        if len(description) > 300:
            raise ValueError("La description fait %d caractères : 300 au plus (160 sont affichés)." % len(description))
        loc["description"] = description.strip()
    return {"seo": {"byLocale": {language: loc}}}
