#!/usr/bin/env python3
"""Brief (JSON) -> Mindsay Help Centre draft document (schemaVersion 2) + code.css + manifest.

    python3 scripts/build_document.py brief.json out/      # écrit out/document.json, out/code.css, out/manifest.json
    python3 scripts/validate_document.py out/document.json # puis le contrôle hors ligne contre le contrat

The brief says WHAT (brand tokens, texts, blocks, pages); this script knows HOW (the document's exact keys,
checked against the shipped contract). Ids that only exist after creation are placeholders that
apply_centre.py replaces: <<FILE:stem>> <<FILE_URL:stem>> <<ARTICLE:exact title>> <<SECTION:exact name>>.
See reference/brief.md for the brief format and examples/ for complete briefs.
"""
import copy, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
RESERVED = {"s", "section", "article", "search", "md", "share-card", "home", "sitemaps", "llms.txt"}


def die(msg):
    sys.exit("build_document: " + msg)


def slug(s, n=40):
    s = re.sub(r"[^a-z0-9]+", "-", re.sub(r"[àâä]", "a", re.sub(r"[éèêë]", "e", re.sub(r"[îï]", "i", re.sub(r"[ôö]", "o", re.sub(r"[ùûü]", "u", s.lower()))))))
    return s.strip("-")[:n] or "x"


def ph(kind, name):
    return "<<%s:%s>>" % (kind, name)


F = lambda stem: ph("FILE", stem)


def contact_href(h):
    """Mindsay accepts only https://, mailto:, tel: (or empty). A bare e-mail becomes mailto:, a bare number tel:."""
    h = (h or "").strip()
    if not h or re.match(r"^(https://|mailto:|tel:)", h):
        return h
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", h, re.I):
        return "mailto:" + h
    if re.fullmatch(r"\+?[\d ().-]{3,20}", h):
        return "tel:" + h
    die("contact link '%s' is not https://, an e-mail or a phone number" % h)


def deep_merge(a, b):
    out = copy.deepcopy(a)
    for k, v in (b or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


# ----------------------------------------------------------------------------- blocks
class Builder:
    def __init__(self, brief):
        self.brief = brief
        self.components = {}
        self.styles = set()
        self.files = {}  # stem -> {path, kind, name}
        self.used_ids = set()
        for f in brief.get("assets", []):
            self.files[f["stem"]] = f

    def need_file(self, stem, kinds=("image", "icon")):
        if stem not in self.files:
            die("file '%s' is not declared in brief.assets" % stem)
        return F(stem)

    def block_id(self, name):
        base = "blc_" + re.sub(r"[^A-Za-z0-9]", "", slug(name).title().replace("-", ""))[:30]
        base = base if len(base) > 4 else "blc_x"
        bid, i = base, 2
        while bid in self.used_ids:
            bid, i = "%s%d" % (base, i), i + 1
        self.used_ids.add(bid)
        return bid

    def layout(self, b):
        lay = {}
        if b.get("width") in ("half", "full"):
            lay["width"] = b["width"]
        bg = b.get("background")
        if bg == "color":
            lay["background"] = "color"
            if b.get("backgroundColor"):
                lay["backgroundColor"] = b["backgroundColor"].upper()
        elif bg == "image":
            lay["background"] = "image"
            lay["backgroundImage"] = self.need_file(b["backgroundImage"])
        elif bg == "none":
            lay["background"] = "none"
        return lay or None

    def link_items(self, items, prefix):
        out = []
        for i, it in enumerate(items):
            d = {"id": "lnk_%s%d" % (prefix, i + 1), "title": it["title"]}
            if "page" in it:
                d.update(kind="page", page=it["page"])
            elif "section" in it:
                d.update(kind="section", section=ph("SECTION", it["section"]))
            elif "article" in it:
                d.update(kind="article", article=ph("ARTICLE", it["article"]))
            else:
                d.update(kind="url", url=it["url"])
            if it.get("icon"):
                d["icon"] = self.need_file(it["icon"])
            if it.get("iconHover"):
                d["iconHover"] = self.need_file(it["iconHover"])
            out.append(d)
        return out

    def add(self, b):
        kind, name = b["kind"], b.get("name") or b.get("title") or b["kind"]
        if b.get("ref"):  # reuse a component already built in this document
            return b["ref"]
        bid = b.get("id") or self.block_id(name)
        comp = {"type": kind, "name": name[:255]}
        style = b.get("styleName") or slug(name, 30)
        if style:
            comp["styleName"] = style
        s = {}
        if b.get("title"):
            s["title"] = b["title"]
        if kind == "articles":
            mode = b.get("mode", "manual")
            s["mode"] = "manual" if mode == "manual" else "auto"
            s["style"] = b.get("style", "list")
            s["hideEmpty"] = b.get("hideEmpty", True)
            if b.get("pins"):
                if len(b["pins"]) > 50:
                    die("more than 50 pins in '%s'" % name)
                s["pins"] = [{"articleId": ph("ARTICLE", t)} for t in b["pins"]]
            if s["mode"] == "auto":
                s["sort"] = b.get("sort", "default")
                s["count"] = b.get("count", 6)
        elif kind == "sections":
            s.update(style=b.get("style", "classic"), columns=b.get("columns", 3), media=b.get("media", "icons"))
            if b.get("click") == "expand":
                s["sectionClick"] = "expand"
            s["sectionIds"] = [ph("SECTION", n) for n in b.get("sections", [])]
        elif kind == "links":
            s["display"] = b.get("display", "tiles")
            if s["display"] == "tiles":
                s["columns"] = b.get("columns", 3)
            s["items"] = self.link_items(b["items"], slug(name, 8))
            if len(s["items"]) > 12:
                die("more than 12 links in '%s'" % name)
        elif kind == "message":
            s["text"] = b["text"]
            s["level"] = b.get("level", "info")
            if b.get("button"):
                s["btn"], s["url"] = b["button"]["label"], b["button"]["url"]
        elif kind == "content":
            s["text"] = b.get("text", "")
            if b.get("button"):
                s["button"], s["url"] = b["button"]["label"], b["button"]["url"]
            s["bg"] = b.get("fill", "tint")  # none | tint | primary
        elif kind == "contact":
            if b.get("text"):
                s["text"] = b["text"]
            s["style"] = b.get("style", "buttons")
            chans = []
            for i, c in enumerate(b["channels"][:4]):
                d = {"id": "chn_%s%d" % (slug(name, 6), i + 1), "label": c["label"], "icon": c.get("icon", "mail"),
                     "hours": c.get("hours", ""), "href": contact_href(c.get("href", ""))}
                if c.get("newTab"):
                    d["newTab"] = True
                chans.append(d)
            s["channels"] = chans
        elif kind == "search":
            s.update(placeholder=b.get("placeholder", "Rechercher une réponse"), button=bool(b.get("button")))
            if b.get("button"):
                s["buttonLabel"] = b["button"] if isinstance(b["button"], str) else "Rechercher"
        elif kind == "feedback":
            s.update(buttons=b.get("buttons", "text"), reasons=b.get("reasons", True))  # buttons: text | icons
            if b.get("question"):
                s["title"] = b["question"]
        elif kind == "separator":
            if b.get("label"):
                s["text"] = b["label"]
        elif kind == "html":
            s["html"] = b["html"]
        else:
            die("unknown block kind '%s'" % kind)
        comp["settings"] = s
        lay = self.layout(b)
        if lay:
            comp["layout"] = lay
        self.components[bid] = comp
        return bid


def hero_obj(h, B):
    if not h:
        return None
    o = {"title": h["title"], "align": h.get("align", "center"), "textSize": h.get("textSize", "LG"),
         "minHeight": min(int(h.get("minHeight", 0)), 600)}
    if h.get("subtitle"):
        o["subtitle"] = h["subtitle"]
    bg = h.get("bg", "color")
    o["bgType"] = bg
    if bg == "image":
        o["bgImage"] = B.need_file(h["image"])
    if h.get("textColor"):
        o["textColor"] = h["textColor"].upper()
    s = h.get("search")
    if s is not False:
        s = s or {}
        o.update(showSearch=True, placeholder=s.get("placeholder", "Rechercher une réponse"),
                 searchSize=s.get("size", "MD"), searchRadius=s.get("radius", 12), searchButton=s.get("button", False),
                 suggestFolders=s.get("folders", True))
        if s.get("examples"):
            o["examples"] = s["examples"][:6]
            o["examplesLabel"] = s.get("label", "")
    else:
        o["showSearch"] = False
    return o


def build(brief):
    brand = brief["brand"]
    B = Builder(brief)
    mode = brief.get("mode", "hosted")
    # ---- theme
    fonts, tokens = [], {}
    for role, key in (("heading", "fontHeading"), ("body", "fontBody")):
        f = (brand.get("fonts") or {}).get(role)
        if not f:
            continue
        if f.get("stem"):
            tokens[key] = "file:" + B.need_file(f["stem"])
            if not any(x["file"] == F(f["stem"]) for x in fonts):
                fonts.append({"file": F(f["stem"]), "name": f.get("name", f["stem"])})
        else:
            tokens[key] = f["family"]
    for extra in brand.get("extraFonts", []):  # e.g. a bold file declared as its own family
        fonts.append({"file": B.need_file(extra["stem"]), "name": extra.get("name", extra["stem"])})
    if len(fonts) > 4:
        die("more than 4 uploaded fonts")
    for k in ("primary", "accent", "bg", "text", "textSecondary", "textMuted", "border", "heroBg", "heroText"):
        if brand.get(k):
            tokens[k] = brand[k].upper()
    tokens["cardStyle"] = brand.get("cardStyle", "card")
    theme = {"source": "own", "radius": int(brand.get("radius", 12)), "tokens": tokens}
    if fonts:
        theme["fonts"] = fonts
    # ---- components
    home_ids = [B.add(b) for b in brief.get("home", [])]
    pages_custom = []
    for p in brief.get("pages", []):
        if p["slug"] in RESERVED or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", p["slug"]):
            die("page slug '%s' is reserved or malformed" % p["slug"])
        pages_custom.append({"id": "pg_" + re.sub(r"[^a-z0-9]", "", p["slug"])[:30], "name": p["name"], "slug": p["slug"],
                             **({"hero": hero_obj(p["hero"], B)} if p.get("hero") else {}),
                             "components": [B.add(b) for b in p.get("blocks", [])]})
    inner_in = brief.get("inner", {})
    slot_ids = lambda names: [B.add(x) if isinstance(x, dict) else next(i for i, c in B.components.items() if c["name"] == x) for x in names]
    internal = {
        "section": {"description": True, "layout": "list", "sideMenu": "ACCORDION", "menuDepth": "tree", "perPage": 10},
        "article": {"toc": True, "author": False, "updatedAt": True, "sideMenu": "ACCORDION", "menuDepth": "tree",
                    "seeAlso": {"show": True, "mode": "next", "count": 3}, "slots": {"below": [], "aside": []}},
        "search": {"sideMenu": "NONE", "menuDepth": "tree", "resultStyle": "list", "showSnippet": True, "showPath": True,
                   "highlight": True, "showFolders": True, "titleWithCount": False, "perPage": 10},
        "top": [], "backLink": True, "backLinkTarget": "previous", "homeHero": False, "breadcrumbSearch": True,
        "breadcrumbSticky": True, "breadcrumbPlacement": "bar", "labels": {}, "notFound": {"innerShell": True},
    }
    inner = deep_merge(internal, {k: v for k, v in inner_in.items() if k not in ("below", "aside", "top")})
    inner["article"]["slots"] = {"below": slot_ids(inner_in.get("below", [])), "aside": slot_ids(inner_in.get("aside", []))}
    inner["top"] = slot_ids(inner_in.get("top", []))
    doc = {"schemaVersion": 2, "theme": theme, "pages": {"home": {"components": home_ids}, "internal": inner}}
    if brief.get("hero"):
        doc["pages"]["home"]["hero"] = hero_obj(brief["hero"], B)
    if pages_custom:
        doc["pages"]["custom"] = pages_custom
    doc["componentOrder"] = list(B.components.keys())
    doc["components"] = B.components
    # ---- chrome (hosted only)
    if mode == "hosted" and brief.get("chrome"):
        ch, out = brief["chrome"], {}
        h = ch.get("header")
        if h:
            out["header"] = {k: v for k, v in {
                "logoUrl": ph("FILE_URL", h["logo"]) if h.get("logo") else None, "title": h.get("title"),
                "links": [{"id": "lnk_h%d" % (i + 1), "label": l["label"], "url": l["url"]} for i, l in enumerate(h.get("links", [])[:5])] or None,
                "cta": h.get("cta")}.items() if v}
        f = ch.get("footer")
        if f:
            cols = [{"id": "col_%d" % (i + 1), "title": c.get("title", ""),
                     "links": [{"id": "lnk_f%d_%d" % (i + 1, j + 1), "label": l["label"], "url": l["url"]} for j, l in enumerate(c["links"])]}
                    for i, c in enumerate(f.get("columns", [])[:4])]
            out["footer"] = {k: v for k, v in {"description": f.get("description"), "columns": cols or None,
                                               "social": f.get("social"), "copyright": f.get("copyright")}.items() if v}
        if out:
            doc["chrome"] = out
    # ---- files
    used = sorted(set(re.findall(r"<<FILE:([^>]+)>>", json.dumps(doc))) | {h["logo"] for h in [((brief.get("chrome") or {}).get("header") or {})] if h.get("logo")})
    doc["files"] = [{"id": F(st), "name": B.files[st].get("name", st), "kind": B.files[st].get("kind", "image"),
                     "url": ph("FILE_URL", st), "size": os.path.getsize(os.path.expanduser(B.files[st]["path"]))}
                    for st in used]
    doc["embed"] = {"width": brief.get("embedWidth", "full")}
    if brand.get("bg"):
        doc["embed"]["background"] = brand["bg"].upper()
    if mode != "embedded":
        doc.pop("embed")
    # ---- css
    css = assemble_css(brief)
    doc["code"] = {"css": css}
    manifest = {"files": [{"stem": s, **{k: B.files[s].get(k) for k in ("path", "kind", "name")}} for s in used],
                "articles": sorted(set(re.findall(r"<<ARTICLE:([^>]+)>>", json.dumps(doc)))),
                "sections": sorted(set(re.findall(r"<<SECTION:([^>]+)>>", json.dumps(doc))))}
    return doc, css, manifest


def assemble_css(brief):
    """base.css + the chosen preset + brief.css_extra, with {{variables}} filled from the brand."""
    brand = brief["brand"]
    parts = []
    for name in ["base"] + [brief.get("css_preset", "clean")]:
        p = os.path.join(HERE, "css", name + ".css")
        if not os.path.isfile(p):
            die("css preset '%s' not found in scripts/css" % name)
        parts.append(open(p, encoding="utf-8").read())
    if brief.get("css_extra"):
        parts.append(brief["css_extra"])
    css = "\n".join(parts)
    vars_ = {"PRIMARY": brand.get("primary", "#2563EB"), "TEXT": brand.get("text", "#111827"),
             "BORDER": brand.get("border", "#E5E7EB"), "RADIUS": "%dpx" % int(brand.get("radius", 12)),
             "HERO_BG": brand.get("heroBg", brand.get("primary", "#2563EB")),
             "TITLE_CASE": brief.get("titleCase", "none"), "TRACKING": brief.get("tracking", "0")}
    vars_.update({k.upper(): str(v) for k, v in (brief.get("css_vars") or {}).items()})
    css = re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: vars_.get(m.group(1), m.group(0)), css)
    css = re.sub(r"(?m)^(\s*)R(?=[ ,{])", lambda m: m.group(1) + ".mindsay-centre[data-card][data-mode]", css)
    left = re.findall(r"\{\{[A-Z_]+\}\}", css)
    if left:
        die("css variable(s) not filled: %s" % ", ".join(sorted(set(left))))
    return css


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    sys.path.insert(0, HERE)
    import mindsay_paths as P
    P.need_file(sys.argv[1], "le brief", "Le produire : python3 scripts/make_brief.py --recipe <secteur> --probe probe.json --content content.json --name \"<Centre>\" --out brief.json")
    try:
        brief = json.load(open(sys.argv[1], encoding="utf-8"))
    except ValueError as e:
        P.die("%s n'est pas du JSON valide (%s)." % (sys.argv[1], e))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    doc, css, manifest = build(brief)
    json.dump(doc, open(os.path.join(out, "document.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(os.path.join(out, "code.css"), "w", encoding="utf-8").write(css)
    json.dump(manifest, open(os.path.join(out, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("document %d bytes | css %d bytes | %d components | %d files | %d article pins | %d sections" % (
        os.path.getsize(os.path.join(out, "document.json")), len(css.encode()), len(doc["components"]), len(manifest["files"]),
        len(manifest["articles"]), len(manifest["sections"])))
