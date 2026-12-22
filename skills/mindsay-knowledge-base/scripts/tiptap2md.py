"""Document de l'éditeur Mindsay (JSON TipTap) -> markdown, pour lire et modifier un article sans rien perdre.

Chaque bloc a une écriture lisible (markdown, ou directive « ::: »). Un bloc que cette écriture ne rendrait pas à
l'identique (cellules fusionnées, réglage rare) est écrit en « :::brut », son JSON recopié tel quel. Quand
markdown-it-py est installé, chaque bloc est reconverti et comparé à l'original : c'est ce contrôle qui décide."""
import json, re

DIRECTIVES = {"callout", "agentBlock", "steps", "tabs", "collapsible", "cards", "button", "videoEmbed", "apiCall", "customHtml"}
# Réglages remplis par l'éditeur avec leur valeur par défaut : absents ou présents, le résultat est le même.
DEFAUTS = {"colspan": 1, "rowspan": 1, "start": 1, "target": "_blank", "rel": "noopener noreferrer",
           "mentionSuggestionChar": "@", "href": ""}
IGNORES = {"class", "pdfPage", "target", "rel"}


# ---------- comparaison ----------
def _espaces_hors_marques(nodes):
    """« gras␣ » suivi de « texte » se lit comme « gras » suivi de « ␣texte » : même rendu, même forme."""
    out = []
    for c in nodes:
        t = c.get("text")
        if c.get("type") != "text" or not c.get("marks") or not t or t == t.strip(" "): out.append(c); continue
        coeur = t.strip(" ")
        if not coeur: out.append({"type": "text", "text": t}); continue
        g = t[:len(t) - len(t.lstrip(" "))]; d = t[len(t.rstrip(" ")):]
        out += [x for x in ({"type": "text", "text": g}, {**c, "text": coeur}, {"type": "text", "text": d}) if x["text"]]
    return out


def normaliser(n):
    """Forme comparable d'un bloc : sans réglage vide ou par défaut, textes voisins de même style fusionnés."""
    out = {"type": n.get("type")}
    if "text" in n: out["text"] = n["text"]
    attrs = {k: v for k, v in (n.get("attrs") or {}).items()
             if v is not None and k not in IGNORES and DEFAUTS.get(k, object()) != v}
    if n.get("type") == "videoEmbed" and n.get("attrs", {}).get("provider") == "youtube": attrs.pop("url", None)
    if n.get("type") == "card" and attrs.get("icon") == "lightning": attrs.pop("icon")
    if n.get("type") in ("etiquette", "callout", "button"):
        for k, d in (("color", "blue"), ("type", "info"), ("variant", "primary")):
            if attrs.get(k) == d: attrs.pop(k)
    if attrs: out["attrs"] = attrs
    if n.get("marks"): out["marks"] = sorted((normaliser(m) for m in n["marks"]), key=lambda m: json.dumps(m, sort_keys=True))
    kids = []
    for c in _espaces_hors_marques(n.get("content") or []):
        c = normaliser(c)
        if c["type"] == "text" and not c["text"]: continue
        if c["type"] == "paragraph" and not c.get("content") and n.get("type") not in ("tableCell", "tableHeader", "listItem"):
            continue                      # une ligne vide de l'éditeur
        if kids and kids[-1]["type"] == "hardBreak" and c["type"] == "text" and not c.get("marks"):
            c["text"] = c["text"].lstrip(" ")
            if not c["text"]: continue
        if kids and c["type"] == kids[-1]["type"] == "text" and c.get("marks") == kids[-1].get("marks"):
            kids[-1]["text"] += c["text"]
        else: kids.append(c)
    while n.get("type") in ("paragraph", "heading") and kids and (
            kids[-1]["type"] == "hardBreak" or kids[-1]["type"] == "text" and not kids[-1]["text"].strip(" ")):
        kids.pop()                        # un retour à la ligne en fin de paragraphe ne s'affiche pas
    if n.get("type") in ("paragraph", "heading") and kids:
        if kids[0]["type"] == "text": kids[0]["text"] = kids[0]["text"].lstrip()
        if kids[-1]["type"] == "text": kids[-1]["text"] = kids[-1]["text"].rstrip()
        kids = [k for k in kids if k["type"] != "text" or k["text"]]
    if kids: out["content"] = kids
    return out


def _convertisseur():
    try:
        import md2tiptap
        return md2tiptap
    except ImportError:
        return None


# ---------- phrases ----------
def _echapper(t):
    t = t.replace("\\", "\\\\").replace("`", "\\`")
    t = re.sub(r"\*(?=\S)|(?<=\S)\*", r"\\*", t)
    t = re.sub(r"(?<!\w)_(?=\S)|(?<=\S)_(?!\w)", r"\\_", t)
    t = t.replace("~~", "\\~\\~").replace("[", "\\[").replace("]", "\\]")
    t = re.sub(r"<(?=[A-Za-z][A-Za-z0-9+.-]*[:@])", r"\\<", t)
    return re.sub(r"&(?=#?\w+;)", r"\\&", t)


def _attr(v):
    v = str(v)
    return v if re.match(r'^[^\s{}"\\]+$', v) else '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _accolades(paires):
    return "{" + " ".join(k if v is True else f"{k}={_attr(v)}" for k, v in paires) + "}"


ORDRE = ("definition", "highlight", "underline", "link", "bold", "italic", "strike", "code")


def _habiller(marque, t):
    ty, a = marque["type"], marque.get("attrs") or {}
    if ty == "bold": return f"**{t}**"
    if ty == "italic": return f"*{t}*"
    if ty == "strike": return f"~~{t}~~"
    if ty == "underline": return f"[{t}]{{souligne}}"
    if ty == "highlight": return f"[{t}]{{surligne}}"
    if ty == "definition": return f"[{t}]" + _accolades([("definition", a.get("text") or " ")])
    if ty == "link":
        href = a.get("href") or ""
        if re.search(r"[\s()<>]", href): href = "<" + href.replace("<", "%3C").replace(">", "%3E") + ">"
        titre = f' "{a["title"]}"' if a.get("title") else ""
        return f"[{t}]({href}{titre})"
    return t


def _inline(nodes):
    """Regroupe les morceaux voisins qui partagent une marque : **gras et *italique***."""
    nodes = list(nodes or [])

    def marques(n):
        return sorted(n.get("marks") or [], key=lambda m: ORDRE.index(m["type"]) if m["type"] in ORDRE else 99)

    def rendre(liste):
        out, i = [], 0
        while i < len(liste):
            n, ms = liste[i]
            if not ms:
                ty = n.get("type")
                if ty == "text": out.append(n["text"] if n.get("_code") else _echapper(n["text"]))
                elif ty == "hardBreak": out.append("\\\n")
                elif ty == "etiquette":
                    out.append(f"[{_echapper(texte(n))}]" + _accolades([("etiquette", (n.get("attrs") or {}).get("color") or "blue")]))
                elif ty == "mention":
                    a = n.get("attrs") or {}
                    out.append(f"[@{_echapper(a.get('label') or '')}]" + _accolades([("mention", a.get("id") or "")]))
                i += 1; continue
            j = i
            while j < len(liste) and liste[j][1] and liste[j][1][0] == ms[0]: j += 1
            groupe = liste[i:j]; i = j
            if ms[0]["type"] == "code":
                t = "".join(g[0].get("text", "") for g in groupe)
                g, d = t[:len(t) - len(t.lstrip(" "))], t[len(t.rstrip(" ")):]
                t = t.strip(" ")
                if not t: out.append(g); continue
                q = "`" * (max([len(x) for x in re.findall(r"`+", t)] or [0]) + 1)
                pad = " " if t[:1] == "`" or t[-1:] == "`" else ""
                out.append(g + q + pad + t + pad + q + d); continue
            t = rendre([(n, m[1:]) for n, m in groupe])
            g, d = t[:len(t) - len(t.lstrip(" "))], t[len(t.rstrip(" ")):]      # « **gras **» n'est pas du gras
            out.append(g + _habiller(ms[0], t.strip(" ")) + d if t.strip(" ") else t)
        return "".join(out)
    return rendre([(n, marques(n)) for n in nodes])


def texte(n):
    return n.get("text", "") + "".join(texte(c) for c in n.get("content") or [])


def _debut_de_ligne(s):
    """Un paragraphe qui commence comme un titre, une liste ou une directive reste un paragraphe."""
    s = re.sub(r"^(\d+)([.)])(?=\s|$)", r"\1\\\2", s)
    return re.sub(r"^(#{1,6}(?=\s|$)|[-+](?=\s|$)|>|:{3,}|~{3,}|-{3,}|={1,}$|\|)", r"\\\1", s)


# ---------- blocs ----------
def _image(n):
    a = n.get("attrs") or {}
    src = a.get("src") or ""
    if re.search(r"[\s()<>]", src): src = f"<{src}>"
    titre = f' "{a["title"]}"' if a.get("title") else ""
    regl = [(k, a[k]) for k in ("width", "height", "align", "aspect", "caption") if a.get(k) not in (None, "")]
    return f"![{_echapper(a.get('alt') or '')}]({src}{titre})" + (_accolades(regl) if regl else "")


def _directive(ouverture, corps):
    corps = corps.strip("\n")
    return f":::{ouverture}\n{corps}\n:::" if corps else f":::{ouverture}\n:::"


class _Ecrivain:
    def __init__(self, verifier): self.verifier, self.bruts = verifier, []

    def suite(self, blocs):
        out, avant = [], None
        for b in blocs or []:
            marqueur = 0
            if avant and b.get("type") == avant[0] and b["type"] in ("bulletList", "orderedList"): marqueur = 1 - avant[1]
            s = self.sur(b, marqueur)
            if s: out.append(s); avant = (b.get("type"), marqueur)
        return "\n\n".join(out)

    def sur(self, b, marqueur=0):
        """Le bloc en markdown s'il se relit à l'identique, sinon son JSON."""
        try: s = self.bloc(b, marqueur)
        except (KeyError, IndexError, TypeError, AttributeError): s = None
        if s == "" and b.get("type") == "paragraph": return ""
        fidele = s is not None and self.structure_simple(b)
        if fidele and self.verifier:
            try: relu = self.verifier.convert(s)["content"]
            except ValueError: relu = []
            fidele = len(relu) == 1 and normaliser(relu[0]) == normaliser(b)
        if fidele: return s
        self.bruts.append(b.get("type"))
        return "::::brut\n" + json.dumps(b, ensure_ascii=False, indent=1) + "\n::::"

    @staticmethod
    def structure_simple(b):
        """Contrôle sans bibliothèque : une directive ne s'écrit ni dans une liste, ni dans une citation, ni dans un tableau."""
        if b.get("type") in ("bulletList", "orderedList", "blockquote", "table"):
            def contient(n): return n.get("type") in DIRECTIVES or any(contient(c) for c in n.get("content") or [])
            if contient(b): return False
        if b.get("type") == "table":
            rangs = b.get("content") or []
            for r, rang in enumerate(rangs):
                if len(rang.get("content") or []) != len(rangs[0].get("content") or []): return False
                for c in rang.get("content") or []:
                    a = c.get("attrs") or {}
                    if (c["type"] == "tableHeader") != (r == 0) or [x["type"] for x in c.get("content") or []] != ["paragraph"]: return False
                    if a.get("colspan", 1) != 1 or a.get("rowspan", 1) != 1 or a.get("align"): return False
        return True

    def parties(self, n):
        out = []
        for p in n.get("content") or []:
            titre, *corps = p["content"]
            if titre["type"] != "heading" or (titre.get("attrs") or {}).get("level") != 4: raise KeyError("titre")
            out.append(f"#### {_inline(titre.get('content'))}\n\n{self.suite(corps)}".rstrip())
        return "\n\n".join(out)

    def bloc(self, n, marqueur=0):
        ty, a = n.get("type"), n.get("attrs") or {}
        if ty in ("paragraph", "heading"):
            phrase = list(n.get("content") or [])
            while phrase and (phrase[-1]["type"] == "hardBreak" or not phrase[-1].get("text", "x").strip(" ")): phrase.pop()
            s = _inline(phrase).strip(" ")
            if ty == "paragraph" and not s: return ""
            fin = f" {{align={a['textAlign']}}}" if a.get("textAlign") else ""
            return (f"{'#' * a['level']} {s}" if ty == "heading" else _debut_de_ligne(s)) + fin
        if ty == "image": return _image(n)
        if ty == "codeBlock":
            corps = texte(n)
            q = "`" * max(3, max([len(x) for x in re.findall(r"`+", corps)] or [0]) + 1)
            return f"{q}{a.get('language') or ''}\n{corps}\n{q}"
        if ty == "horizontalRule": return "---"
        if ty == "blockquote":
            return "\n".join(f"> {l}".rstrip() for l in self.simple(n["content"]).split("\n"))
        if ty in ("bulletList", "orderedList"):
            out, debut = [], a.get("start") or 1
            for i, li in enumerate(n["content"]):
                puce = f"{debut + i}{'.)'[marqueur]}" if ty == "orderedList" else "-+"[marqueur]
                retrait = " " * (len(puce) + 1)
                lignes = self.simple(li["content"], serre=True).split("\n")
                out.append("\n".join([f"{puce} {lignes[0]}".rstrip()] + [retrait + l if l.strip() else "" for l in lignes[1:]]))
            return "\n".join(out)
        if ty == "table":
            rangs = []
            for r in n["content"]:
                rangs.append("| " + " | ".join(self.bloc(c["content"][0]).replace("|", "\\|") for c in r["content"]) + " |")
            rangs.insert(1, "| " + " | ".join("---" for _ in n["content"][0]["content"]) + " |")
            largeurs = [[(c.get("attrs") or {}).get("colwidth") for c in r["content"]] for r in n["content"]]
            if not any(any(l) for l in largeurs): return "\n".join(rangs)
            if any(l != largeurs[0] for l in largeurs): raise KeyError("largeurs")
            return _directive("table colonnes=" + ",".join(str(l[0]) if l else "auto" for l in largeurs[0]), "\n".join(rangs))
        if ty == "callout": return _directive(f"callout {a.get('type') or 'info'}", self.suite(n["content"]))
        if ty == "agentBlock": return _directive("agent", self.suite(n["content"]))
        if ty in ("steps", "tabs"): return _directive(ty, self.parties(n))
        if ty == "collapsible": return _directive(ty, self.parties({"content": [n]}))
        if ty == "cards":
            out = []
            for c in n["content"]:
                titre, phrase = c["content"]; ca = c.get("attrs") or {}
                if (titre.get("attrs") or {}).get("level") != 4: raise KeyError("titre")
                regl = [(k, ca[s]) for k, s in (("icon", "icon"), ("href", "href"), ("article", "articleId")) if ca.get(s)]
                out.append(f"#### {_inline(titre.get('content'))}{' ' + _accolades(regl) if regl else ''}\n\n{self.bloc(phrase)}")
            return _directive("cards", "\n\n".join(out))
        if ty == "button":
            adresse = f"article:{a['articleId']}" if a.get("articleId") else a["href"]
            if not adresse or re.search(r"\s", adresse): raise KeyError("adresse")
            return _directive(f"button {adresse} {a.get('variant') or 'primary'}", texte(n))
        if ty == "videoEmbed":
            return _directive(f"video {a['provider']} {a['id']}" + (f" start={a['start']}" if a.get("start") else ""), "")
        if ty == "apiCall":
            ligne, *corps = n["content"]
            if ligne["type"] != "apiLine": raise KeyError("adresse")
            return _directive("api " + texte(ligne).strip(), self.suite(corps))
        if ty == "customHtml":
            if re.search(r"^:{3,}\s*$", a["html"], re.M): raise KeyError("html")
            return f":::html\n{a['html']}\n:::"
        raise KeyError(ty)

    def simple(self, blocs, serre=False):
        """Contenu d'une liste ou d'une citation : jamais de directive, le bloc entier passe en JSON s'il en faut une."""
        out = ""
        for i, b in enumerate(blocs):
            s = self.bloc(b)
            liste = b.get("type") in ("bulletList", "orderedList")
            out += ("" if i == 0 else "\n" if serre and liste and blocs[i - 1].get("type") == "paragraph" else "\n\n") + s
        return out


def convertir(doc, verifier="auto"):
    """-> (markdown, types des blocs écrits en JSON)"""
    e = _Ecrivain(_convertisseur() if verifier == "auto" else verifier)
    md = e.suite((doc or {}).get("content"))
    return (md + "\n" if md else ""), sorted(set(e.bruts))


def convert(doc):
    return convertir(doc)[0]


def bruts(doc):
    """Types des blocs sans écriture lisible (recopiés en JSON dans « :::brut »)."""
    return convertir(doc)[1]
