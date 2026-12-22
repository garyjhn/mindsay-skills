"""Markdown -> document de l'éditeur Mindsay (JSON TipTap), blocs de l'éditeur compris.

Le markdown ordinaire donne les titres, listes, citations, tableaux, images et blocs de code.
Les autres blocs s'écrivent entre deux lignes « ::: » (syntaxe complète : references/blocs.md) :

  :::callout info|warning|tip|success|danger     encadré
  :::steps / :::tabs                             chaque « #### Titre » ouvre une étape ou un onglet
  :::collapsible                                 « #### Question », puis la réponse
  :::cards                                       « #### Titre {icon=lightning href=…} », puis une phrase
  :::button <adresse> [primary|secondary]        le texte du bouton dans le corps
  :::video <fournisseur> <identifiant>           corps vide
  :::agent                                       note visible des conseillers seulement
  :::api GET /v1/exemple                         appel d'API : description, onglets d'exemples, réponse
  :::table colonnes=120,240,auto                 tableau markdown aux colonnes de largeur fixe
  :::html                                        code HTML, en dernier recours
  :::brut                                        un bloc au format JSON, recopié tel quel

Dans une phrase : [mot]{etiquette=green}, [mot]{definition="…"}, [mot]{souligne}, [mot]{surligne}.
Après une image : ![texte alternatif](adresse){width=50 align=center caption="…"}.
"""
import json, os, re
from markdown_it import MarkdownIt

WARN = []
# Largeur (en % de la colonne) et alignement des images : laissés à l'éditeur par défaut.
# Pour imposer une règle de maison : MINDSAY_IMAGE_WIDTH=75 MINDSAY_IMAGE_ALIGN=center
IMAGE_WIDTH = int(os.environ["MINDSAY_IMAGE_WIDTH"]) if os.environ.get("MINDSAY_IMAGE_WIDTH") else None
IMAGE_ALIGN = os.environ.get("MINDSAY_IMAGE_ALIGN") or None

CALLOUTS = ("info", "warning", "tip", "success", "danger")
PROVIDERS = ("youtube", "vimeo", "loom", "jam", "wistia", "vidyard", "googleDrive", "dailymotion")
COULEURS = {"blue": "blue", "green": "green", "amber": "amber", "red": "red", "gray": "gray", "dark": "dark",
            "bleu": "blue", "vert": "green", "orange": "amber", "rouge": "red", "gris": "gray", "noir": "dark"}
ALIGNEMENTS = ("left", "center", "right")
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"


class DirectiveError(ValueError):
    pass


# ---------- attributs entre accolades ----------
_ATTR = re.compile(r'\s*([A-Za-z_]+)(?:=(?:"((?:\\.|[^"\\])*)"|([^\s}"]+)))?')


def lire_attributs(texte, debut=0):
    """« {cle=valeur cle2="a b" mot} » à partir de `debut` -> (attributs, position après l'accolade) ou None."""
    if not texte.startswith("{", debut): return None
    pos, attrs = debut + 1, {}
    while True:
        m = _ATTR.match(texte, pos)
        if not m: break
        valeur = re.sub(r"\\(.)", r"\1", m.group(2)) if m.group(2) is not None else m.group(3)
        attrs[m.group(1)] = True if valeur is None else valeur
        pos = m.end()
    fin = re.compile(r"\s*\}").match(texte, pos)
    return (attrs, fin.end()) if fin and attrs else None


# ---------- phrases : marques, étiquettes, définitions, images ----------
SPANS = ("etiquette", "definition", "souligne", "surligne", "mention")


def _regle_span(state, silent):
    """[mot]{etiquette=green} et ses variantes."""
    if state.src[state.pos] != "[": return False
    fin = state.md.helpers.parseLinkLabel(state, state.pos)
    if fin < 0: return False
    lu = lire_attributs(state.src, fin + 1)
    if not lu or not any(k in SPANS for k in lu[0]): return False
    if not silent:
        ancien_pos, ancien_max = state.pos, state.posMax
        state.push("span_open", "span", 1).meta = lu[0]
        state.pos, state.posMax = ancien_pos + 1, fin
        state.md.inline.tokenize(state)
        state.push("span_close", "span", -1).meta = lu[0]
        state.posMax = ancien_max
    state.pos = lu[1]
    return True


def _regle_image(state, silent):
    """![alt](src){width=50 align=center caption="…"}"""
    from markdown_it.rules_inline.image import image
    if not image(state, silent): return False
    lu = lire_attributs(state.src, state.pos)
    if lu and set(lu[0]) <= {"width", "height", "align", "caption", "aspect"}:
        if not silent: state.tokens[-1].meta = lu[0]
        state.pos = lu[1]
    return True


MD = MarkdownIt("commonmark", {"html": False}).enable(["table", "strikethrough"])
MD.inline.ruler.before("link", "span_mindsay", _regle_span)
MD.inline.ruler.at("image", _regle_image)
MARK = {"strong": "bold", "em": "italic", "s": "strike"}


def _nombre(v):
    try: return int(v)
    except (TypeError, ValueError):
        try: return float(v)
        except (TypeError, ValueError): return v


def _image(t):
    a, m = dict(t.attrs), t.meta or {}
    alt = "".join(c.content for c in (t.children or []))
    return {"type": "image", "attrs": {
        "src": a.get("src", ""), "alt": alt or None, "title": a.get("title") or None,
        "width": _nombre(m["width"]) if "width" in m else IMAGE_WIDTH, "align": m.get("align", IMAGE_ALIGN),
        "height": _nombre(m["height"]) if "height" in m else None,
        "aspect": _nombre(m["aspect"]) if "aspect" in m else None, "caption": m.get("caption")}}


def _inline(tok):
    """Une ligne de texte -> (nœuds, images sorties du texte : une image est un bloc)."""
    nodes, images, marks, boites = [], [], [], []

    def push_text(t):
        if not t: return
        if boites:                       # dans une étiquette ou une mention : texte seul
            boites[-1]["texte"] += t; return
        n = {"type": "text", "text": t}
        if marks: n["marks"] = [dict(m) for m in marks]
        if nodes and nodes[-1].get("type") == "text" and nodes[-1].get("marks") == n.get("marks"):
            nodes[-1]["text"] += t
        else: nodes.append(n)

    for t in tok.children or []:
        ty = t.type
        if ty == "text": push_text(t.content)
        elif ty == "code_inline":
            marks.append({"type": "code"}); push_text(t.content); marks.pop()
        elif ty == "softbreak": push_text(" ")
        elif ty == "hardbreak": nodes.append({"type": "hardBreak"})
        elif ty in ("strong_open", "em_open", "s_open"): marks.append({"type": MARK[ty[:-5]]})
        elif ty in ("strong_close", "em_close", "s_close", "link_close"):
            if marks: marks.pop()
        elif ty == "link_open":
            a = dict(t.attrs); attrs = {"href": a.get("href", "")}
            if a.get("title"): attrs["title"] = a["title"]
            marks.append({"type": "link", "attrs": attrs})
        elif ty == "span_open":
            m = t.meta
            if "etiquette" in m or "mention" in m: boites.append({"texte": ""})
            elif "definition" in m: marks.append({"type": "definition", "attrs": {"text": str(m["definition"])}})
            else: marks.append({"type": "underline" if "souligne" in m else "highlight"})
        elif ty == "span_close":
            m = t.meta
            if "etiquette" in m or "mention" in m:
                texte = boites.pop()["texte"]
                if "etiquette" in m:
                    c = "blue" if m["etiquette"] is True else m["etiquette"]
                    if c not in COULEURS:
                        raise DirectiveError(f"couleur d'étiquette « {c} » inconnue. Choix : blue, green, amber, red, gray, dark")
                    nodes.append({"type": "etiquette", "attrs": {"color": COULEURS[c]},
                                  "content": [{"type": "text", "text": texte}]})
                else: nodes.append({"type": "mention", "attrs": {"id": m["mention"], "label": texte.lstrip("@")}})
            elif marks: marks.pop()
        elif ty == "image": images.append(_image(t))
        elif ty != "html_inline": WARN.append("élément de texte ignoré : " + ty)
    return nodes, images


_ALIGN = re.compile(r"\s*\{align=(left|center|right)\}\s*$")


def _aligner(noeud):
    """« Texte centré {align=center} » : l'alignement se lit en fin de paragraphe ou de titre."""
    contenu = noeud.get("content") or []
    if contenu and contenu[-1].get("type") == "text" and not contenu[-1].get("marks"):
        m = _ALIGN.search(contenu[-1]["text"])
        if m:
            contenu[-1]["text"] = contenu[-1]["text"][:m.start()]
            if not contenu[-1]["text"]: contenu.pop()
            noeud.setdefault("attrs", {})["textAlign"] = m.group(1)
    return noeud


def _convert_plain(md_text):
    """Markdown sans directive -> liste de blocs."""
    toks = MD.parse(md_text or "")
    root = {"content": []}
    stack = [root]

    def add(node): stack[-1].setdefault("content", []).append(node)

    ouvre = {"bullet_list_open": "bulletList", "ordered_list_open": "orderedList", "list_item_open": "listItem",
             "blockquote_open": "blockquote", "table_open": "table", "tr_open": "tableRow"}
    ferme = {"bullet_list_close", "ordered_list_close", "list_item_close", "blockquote_close", "table_close", "tr_close"}
    i = 0
    while i < len(toks):
        t = toks[i]; ty = t.type
        if ty in ("heading_open", "paragraph_open"):
            nodes, imgs = _inline(toks[i + 1])
            if ty == "heading_open":
                add(_aligner({"type": "heading", "attrs": {"level": int(t.tag[1])}, "content": nodes}))
            elif nodes or (not imgs and stack[-1].get("type") == "listItem"):
                add(_aligner({"type": "paragraph", "content": nodes}))
            elif stack[-1].get("type") == "listItem" and not stack[-1].get("content"):
                add({"type": "paragraph"})      # un élément de liste commence toujours par un paragraphe
            for im in imgs: add(im)
            i += 3; continue
        if ty in ouvre:
            n = {"type": ouvre[ty], "content": []}
            if ty == "ordered_list_open":
                debut = dict(t.attrs).get("start")
                if debut is not None: n["attrs"] = {"start": int(debut)}
            add(n); stack.append(n)
        elif ty in ferme:
            n = stack.pop()
            if n["type"] == "listItem" and not n["content"]: n["content"] = [{"type": "paragraph"}]
        elif ty in ("fence", "code_block"):
            texte = t.content[:-1] if t.content.endswith("\n") else t.content
            add({"type": "codeBlock", "attrs": {"language": (t.info or "").strip() or None},
                 "content": [{"type": "text", "text": texte}] if texte else []})
        elif ty == "hr": add({"type": "horizontalRule"})
        elif ty in ("th_open", "td_open"):
            cell = {"type": "tableHeader" if ty == "th_open" else "tableCell", "attrs": {"colspan": 1, "rowspan": 1}}
            nodes, imgs = _inline(toks[i + 1]) if toks[i + 1].type == "inline" else ([], [])
            cell["content"] = [_aligner({"type": "paragraph", "content": nodes}) if nodes else {"type": "paragraph"}] + imgs
            add(cell); i += 3; continue
        elif ty not in ("thead_open", "tbody_open", "thead_close", "tbody_close", "html_block"):
            WARN.append("bloc ignoré : " + ty)
        i += 1
    return root["content"]


# ---------- directives « ::: » ----------
OUVRE = re.compile(r"^(:{3,})\s*([A-Za-z]+)(?:\s+(.*?))?\s*$")
FERME = re.compile(r"^(:{3,})\s*$")
BRUTES = ("html", "brut")            # leur corps n'est pas du markdown


def _lignes_actives(md, debut=1):
    """Parcourt les lignes en suivant les blocs de code et les directives ouvertes.
    Donne (numéro, ligne, profondeur, évènement) ; évènement = ('ouvre', nom, args), ('ferme',) ou None."""
    pile, code = [], None
    for no, ligne in enumerate(md.split("\n"), debut):
        if not (pile and pile[-1][0] in BRUTES):
            f = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", ligne)
            if code:
                if f and f[1][0] == code[0] and len(f[1]) >= len(code) and not f[2].strip(): code = None
                yield no, ligne, len(pile), None; continue
            if f and not (f[1][0] == "`" and "`" in f[2]):
                code = f[1]; yield no, ligne, len(pile), None; continue
        m = FERME.match(ligne)
        if m and pile and len(m[1]) == pile[-1][1]:
            pile.pop(); yield no, ligne, len(pile), ("ferme",); continue
        m = None if pile and pile[-1][0] in BRUTES else OUVRE.match(ligne)
        if m:
            pile.append((m[2], len(m[1]), no)); yield no, ligne, len(pile) - 1, ("ouvre", m[2], m[3] or ""); continue
        yield no, ligne, len(pile), None
    if pile: raise DirectiveError(f"ligne {pile[-1][2]} : la directive « :::{pile[-1][0]} » n'est pas fermée par une ligne « ::: »")


def split_directives(md, debut=1):
    """-> ('md', texte) ou ('dir', nom, arguments, corps, ligne). Une directive peut en contenir une autre."""
    out, buf, cur = [], [], None
    for no, ligne, prof, ev in _lignes_actives(md or "", debut):
        if prof == 0 and ev and ev[0] == "ouvre":
            if buf: out.append(("md", "\n".join(buf))); buf = []
            cur = (ev[1], ev[2], [], no)
        elif prof == 0 and ev and ev[0] == "ferme":
            out.append(("dir", cur[0], cur[1], "\n".join(cur[2]), cur[3])); cur = None
        else: (cur[2] if cur else buf).append(ligne)
    if buf: out.append(("md", "\n".join(buf)))
    return out


def _blocs(md, debut=1):
    out = []
    for part in split_directives(md, debut):
        if part[0] == "md": out += _convert_plain(part[1])
        else: out += build_directive(*part[1:])
    return out


def _parties(corps, nom, ligne):
    """Découpe le corps à chaque « #### Titre » -> [(titre, texte, numéro de ligne)]"""
    parts = []
    for no, l, prof, ev in _lignes_actives(corps, ligne + 1):
        if prof == 0 and not ev and l.startswith("#### "): parts.append([l[5:].strip(), [], no + 1])
        elif not parts:
            if l.strip(): raise DirectiveError(f"ligne {no} : dans « :::{nom} », écrivez d'abord un titre « #### … » : « {l.strip()[:40]} » est avant le premier titre")
        else: parts[-1][1].append(l)
    if not parts: raise DirectiveError(f"ligne {ligne} : « :::{nom} » demande au moins un titre « #### … »")
    return [(t, "\n".join(b), no) for t, b, no in parts]


def _titre4(texte):
    d = _convert_plain("#### " + texte)
    return d[0] if d else {"type": "heading", "attrs": {"level": 4}, "content": []}


STRUCTURE = ("steps", "tabs", "collapsible")


def _corps_simple(md, nom, ligne, interdits=STRUCTURE):
    blocs = _blocs(md, ligne)
    for b in blocs:
        if b["type"] == "heading":
            raise DirectiveError(f"ligne {ligne} : pas de titre dans le corps de « :::{nom} ». Mettez l'intertitre en gras, ou sortez-le du bloc")
        if b["type"] in interdits:
            raise DirectiveError(f"ligne {ligne} : « {b['type']} » ne se place pas dans « :::{nom} ». Posez-le avant ou après")
    return blocs or [{"type": "paragraph"}]


def _attrs_titre(titre):
    """« Démarrer {icon=lightning href=https://…} » -> ('Démarrer', {'icon': 'lightning', 'href': '…'})"""
    i = titre.rfind("{")
    lu = lire_attributs(titre, i) if i > 0 else None
    if not lu or lu[1] != len(titre) or not set(lu[0]) <= {"icon", "href", "article"}: return titre, {}
    return titre[:i].rstrip(), lu[0]


def _lien(adresse):
    """« article:<identifiant> » = lien natif posé par le sélecteur d'articles de l'éditeur."""
    m = re.match(rf"^article:({UUID})$", adresse or "", re.I)
    return {"articleId": m[1]} if m else {"href": adresse}


def build_directive(nom, args, corps, ligne):
    if nom == "callout":
        t = (args.split() or ["info"])[0]
        if t not in CALLOUTS: raise DirectiveError(f"ligne {ligne} : type d'encadré « {t} » inconnu. Choix : {', '.join(CALLOUTS)}")
        contenu = _blocs(corps, ligne + 1)
        if not contenu: raise DirectiveError(f"ligne {ligne} : l'encadré est vide")
        return [{"type": "callout", "attrs": {"type": t}, "content": contenu}]
    if nom == "agent":
        contenu = _blocs(corps, ligne + 1)
        if not contenu: raise DirectiveError(f"ligne {ligne} : le bloc agent est vide")
        return [{"type": "agentBlock", "content": contenu}]
    if nom in ("steps", "tabs"):
        enfant, interdits = ("step", STRUCTURE) if nom == "steps" else ("tab", STRUCTURE + ("apiCall",))
        return [{"type": nom, "content": [{"type": enfant, "content": [_titre4(t)] + _corps_simple(b, nom, no, interdits)}
                                          for t, b, no in _parties(corps, nom, ligne)]}]
    if nom == "collapsible":
        parts = _parties(corps, nom, ligne)
        if len(parts) != 1: raise DirectiveError(f"ligne {ligne} : « :::collapsible » = une question (« #### … ») et sa réponse ; écrivez un bloc par question")
        t, b, no = parts[0]
        return [{"type": "collapsible", "content": [_titre4(t)] + _corps_simple(b, nom, no)}]
    if nom == "cards":
        cartes = []
        for t, b, no in _parties(corps, nom, ligne):
            titre, attrs = _attrs_titre(t)
            blocs = _blocs(b, no)
            if [x["type"] for x in blocs] != ["paragraph"]:
                raise DirectiveError(f"ligne {no - 1} : la carte « {titre} » demande un titre et exactement une phrase")
            a = {k: v for k, v in attrs.items() if k in ("icon", "href")}
            if attrs.get("article"): a["articleId"] = attrs["article"]
            cartes.append({"type": "card", "attrs": a, "content": [_titre4(titre), blocs[0]]})
        return [{"type": "cards", "content": cartes}]
    if nom == "button":
        a = args.split()
        if not a or a[0] in ("primary", "secondary"):
            raise DirectiveError(f"ligne {ligne} : « :::button » demande une adresse : :::button https://… [secondary]")
        variante = a[1] if len(a) > 1 else "primary"
        if variante not in ("primary", "secondary"): raise DirectiveError(f"ligne {ligne} : style « {variante} » inconnu (primary ou secondary)")
        if not corps.strip(): raise DirectiveError(f"ligne {ligne} : le bouton n'a pas de texte")
        return [{"type": "button", "attrs": {**_lien(a[0]), "variant": variante}, "content": [{"type": "text", "text": corps.strip()}]}]
    if nom == "video":
        a = args.split()
        if len(a) not in (2, 3) or a[0] not in PROVIDERS or (len(a) == 3 and not re.match(r"^start=\d+$", a[2])):
            raise DirectiveError(f"ligne {ligne} : :::video <fournisseur> <identifiant> [start=<secondes>] ; fournisseurs : {', '.join(PROVIDERS)}")
        attrs = {"provider": a[0], "id": a[1]}
        if a[0] == "youtube": attrs["url"] = "https://www.youtube.com/watch?v=" + a[1]
        if len(a) == 3: attrs["start"] = int(a[2][6:])
        return [{"type": "videoEmbed", "attrs": attrs}]
    if nom == "api":
        if not args.strip(): raise DirectiveError(f"ligne {ligne} : « :::api » demande l'adresse de la requête : :::api GET /v1/articles")
        blocs = _corps_simple(corps, nom, ligne + 1, ("steps", "collapsible", "apiCall"))
        return [{"type": "apiCall", "content": [{"type": "apiLine", "content": [{"type": "text", "text": args.strip()}]}] + blocs}]
    if nom == "table":
        blocs, m = _blocs(corps, ligne + 1), re.match(r"^colonnes=((?:auto|\d+)(?:,(?:auto|\d+))*)$", args.strip())
        if len(blocs) != 1 or blocs[0]["type"] != "table" or not m:
            raise DirectiveError(f"ligne {ligne} : :::table colonnes=120,240,auto entoure un tableau markdown (largeurs en pixels)")
        largeurs = m[1].split(",")
        for rang in blocs[0]["content"]:
            if len(rang["content"]) != len(largeurs): raise DirectiveError(f"ligne {ligne} : {len(largeurs)} largeur(s) pour {len(rang['content'])} colonnes")
            for c, l in zip(rang["content"], largeurs):
                if l != "auto": c["attrs"]["colwidth"] = [int(l)]
        return blocs
    if nom == "html":
        if not corps.strip(): raise DirectiveError(f"ligne {ligne} : le bloc HTML est vide")
        return [{"type": "customHtml", "attrs": {"html": corps}}]
    if nom == "brut":
        try: bloc = json.loads(corps)
        except ValueError as e: raise DirectiveError(f"ligne {ligne} : le JSON de « :::brut » est illisible ({e})")
        if not isinstance(bloc, dict) or "type" not in bloc: raise DirectiveError(f"ligne {ligne} : « :::brut » attend un bloc : {{\"type\": …}}")
        return [bloc]
    raise DirectiveError(f"ligne {ligne} : directive « :::{nom} » inconnue. Choix : callout, steps, tabs, collapsible, cards, button, video, agent, api, table, html")


def convert(md_text):
    """Markdown (avec ou sans directives) -> document de l'éditeur."""
    return {"type": "doc", "content": _blocs((md_text or "").replace("\r\n", "\n")) or [{"type": "paragraph"}]}
