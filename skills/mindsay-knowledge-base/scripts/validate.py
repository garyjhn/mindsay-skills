"""Contrôle d'un document d'article (JSON de l'éditeur) contre les règles du format Mindsay.
L'API n'en vérifie aucune : un document mal formé est enregistré, puis l'éditeur refuse de l'ouvrir ou retire
en silence ce qui ne rentre pas. Ce module les attrape avant l'écriture et sert à la commande `check`.

valider(doc) -> liste de (niveau, chemin, message), niveau = "erreur" (à corriger) ou "avis" (à examiner).
"""
import re

NOEUDS = {"doc", "paragraph", "heading", "text", "hardBreak", "bulletList", "orderedList", "listItem", "blockquote",
          "horizontalRule", "table", "tableRow", "tableHeader", "tableCell", "image", "videoEmbed", "callout",
          "etiquette", "button", "cards", "card", "steps", "step", "tabs", "tab", "collapsible", "apiCall",
          "apiLine", "codeBlock", "customHtml", "agentBlock", "mention", "youtube"}
MARQUES = {"bold", "italic", "strike", "underline", "highlight", "code", "link", "definition"}
STRUCTURE = {"steps", "tabs", "collapsible"}                       # jamais dans une étape, un onglet, un repliable
CALLOUTS = {"info", "warning", "tip", "success", "danger"}
COULEURS = {"blue", "green", "amber", "red", "gray", "dark"}
FOURNISSEURS = {"youtube", "vimeo", "loom", "jam", "wistia", "vidyard", "googleDrive", "dailymotion"}
LANGAGES = {"", "bash", "json", "javascript", "typescript", "python", "php", "java", "html", "css", "yaml", "sql", "http"}
ICONES = set("""lightning rocket book-open books stack lifebuoy headset chat-circle chart-bar squares-four code info question sparkle robot list-numbers browsers gear users user key lock shield-check bell globe translate link plug database cloud envelope phone credit-card wrench magnifying-glass warning check-circle star heart house folder file-text image video-camera play-circle download-simple upload-simple tag calendar-blank clock lightbulb target flag palette storefront handshake package compass""".split())
LIENS_OK = re.compile(r"^(https?:|mailto:|tel:|/|#|\./|\.\./)", re.I)
CALCULES = {"step": ("number", "index"), "tab": ("active", "selected"), "collapsible": ("open", "isOpen", "expanded"),
            "apiLine": ("method", "color")}


def valider(doc):
    res = []
    def err(chemin, msg): res.append(("erreur", chemin, msg))
    def avis(chemin, msg): res.append(("avis", chemin, msg))

    def types(n): return [c.get("type") for c in n.get("content", []) or []]

    def titre4_puis_simples(n, chemin, nom):
        kids = n.get("content", []) or []
        if not kids or kids[0].get("type") != "heading":
            err(chemin, f"{nom} : le premier enfant doit être un titre")
        elif (kids[0].get("attrs") or {}).get("level") != 4: avis(chemin, f"{nom} : titre de niveau 4 attendu, comme le crée l'éditeur")
        elif not kids[0].get("content"): avis(chemin, f"{nom} : titre vide")
        if len(kids) == 1: err(chemin, f"{nom} : il manque un contenu sous le titre (au moins un paragraphe)")
        for i, c in enumerate(kids[1:], 1):
            if c.get("type") == "heading" or c.get("type") in STRUCTURE:
                err(f"{chemin}/{i + 1}", f"{nom} : « {c.get('type')} » n'est pas permis ici. Posez-le avant ou après le bloc")

    def rec(n, chemin, dans=None):
        if not isinstance(n, dict):
            err(chemin, "nœud invalide (ce n'est pas un objet)"); return
        t = n.get("type"); attrs = n.get("attrs") or {}
        if t not in NOEUDS:
            err(chemin, f"type de bloc inconnu « {t} » : l'éditeur refuserait d'ouvrir le brouillon"); return
        for mk in n.get("marks", []) or []:
            if mk.get("type") not in MARQUES: err(chemin, f"marque inconnue « {mk.get('type')} »")
            if mk.get("type") == "definition" and not 0 < len((mk.get("attrs") or {}).get("text") or "") <= 240:
                avis(chemin, "définition au survol : une ou deux phrases, 240 caractères au plus")
            if mk.get("type") == "link" and not LIENS_OK.match((mk.get("attrs") or {}).get("href") or ""):
                err(chemin, f"lien refusé : « {(mk.get('attrs') or {}).get('href')} » (http, https, mailto, tel ou chemin relatif)")
        for cle in CALCULES.get(t, ()):
            if cle in attrs: avis(chemin, f"« {cle} » est calculé à l'affichage : ne l'écrivez pas dans {t}")
        if t == "text" and n.get("text", None) == "": avis(chemin, "texte vide (retiré par l'API)")
        if t == "heading":
            lv = attrs.get("level")
            if lv in (5, 6) or not isinstance(lv, int): err(chemin, "titre de niveau 5 ou 6 : les niveaux vont de 1 à 4")
            elif lv == 1 and dans is None: avis(chemin, "titre de niveau 1 dans le corps : le titre de l'article l'est déjà, commencez à 2")
        if t == "callout":
            if attrs.get("type") not in CALLOUTS: avis(chemin, f"type d'encadré « {attrs.get('type')} » : « info » s'appliquera")
            if not n.get("content"): err(chemin, "encadré vide")
        if t == "etiquette" and attrs.get("color") not in COULEURS | {None}: avis(chemin, f"couleur d'étiquette « {attrs.get('color')} » hors liste")
        if t == "button":
            if not attrs.get("href") and not attrs.get("articleId"): err(chemin, "bouton sans lien : son texte ne sera pas cliquable")
            if not n.get("content"): err(chemin, "bouton sans texte : il ne s'affiche pas")
            if attrs.get("variant") not in ("primary", "secondary", None): avis(chemin, "variante de bouton hors liste")
        if t == "videoEmbed":
            if attrs.get("provider") not in FOURNISSEURS: err(chemin, f"fournisseur vidéo « {attrs.get('provider')} » inconnu")
            if not attrs.get("id"): err(chemin, "vidéo sans identifiant")
        if t == "image":
            if not attrs.get("src"): err(chemin, "image sans adresse (src)")
            if not attrs.get("alt") and not attrs.get("caption"): avis(chemin, "image sans texte alternatif ni légende : illisible pour les lecteurs d'écran et pour les IA")
        if t in ("steps", "tabs"):
            attendu = "step" if t == "steps" else "tab"
            if not n.get("content"): err(chemin, f"« {t} » vide")
            for i, c in enumerate(n.get("content", []) or []):
                if c.get("type") != attendu: err(f"{chemin}/{i + 1}", f"« {t} » ne contient que des « {attendu} »")
                else: titre4_puis_simples(c, f"{chemin}/{i + 1}", attendu)
        if t == "collapsible": titre4_puis_simples(n, chemin, "collapsible")
        if t == "cards":
            for i, c in enumerate(n.get("content", []) or []):
                k = c.get("content", []) or []
                if c.get("type") != "card": err(f"{chemin}/{i + 1}", "« cards » ne contient que des « card »")
                elif [x.get("type") for x in k] != ["heading", "paragraph"] or (k[0].get("attrs") or {}).get("level") != 4:
                    err(f"{chemin}/{i + 1}", "une carte = exactement un titre de niveau 4, puis un paragraphe")
        if t == "card":
            if attrs.get("icon") and attrs["icon"] not in ICONES: avis(chemin, f"icône « {attrs['icon']} » hors liste : l'éclair s'affichera")
            if not attrs.get("href") and not attrs.get("articleId"): avis(chemin, "carte sans lien : elle s'affiche, mais n'est pas cliquable")
        if t == "codeBlock" and (attrs.get("language") or "") not in LANGAGES:
            avis(chemin, f"langage « {attrs['language']} » sans coloration (bash, json, javascript, typescript, python, php, java, html, css, yaml, sql, http)")
        if t == "table":
            for r, row in enumerate(n.get("content", []) or []):
                for c, cell in enumerate(row.get("content", []) or []):
                    if "paragraph" not in types(cell): err(f"{chemin}/{r + 1}/{c + 1}", "cellule sans paragraphe (même vide : {\"type\": \"paragraph\"})")
        if t == "apiCall":
            k = types(n)
            if "apiCall" in k or "steps" in k or "collapsible" in k: err(chemin, "appel d'API : ni étapes, ni bloc repliable, ni autre appel d'API à l'intérieur")
            if len(k) == 1: err(chemin, "appel d'API : il manque une description sous l'adresse")
            if not k or k[0] != "apiLine": err(chemin, "appel d'API : le premier enfant doit être « apiLine » (verbe et chemin)")
        if t == "tab":
            for i, c in enumerate(n.get("content", []) or []):
                if c.get("type") == "apiCall": err(f"{chemin}/{i + 1}", "un onglet n'accepte pas d'appel d'API")
        for i, c in enumerate(n.get("content", []) or [], 1):
            rec(c, f"{chemin}/{i}", dans=t if t in ("step", "tab", "collapsible", "callout", "card") else dans)

    if not isinstance(doc, dict) or doc.get("type") != "doc":
        err("/", "la racine doit être de type « doc »")
    elif not doc.get("content"):
        err("/", "le document est vide : il faut au moins un bloc")
    else:
        for i, c in enumerate(doc["content"], 1): rec(c, f"/{i}")
    return res


def erreurs(res): return [r for r in res if r[0] == "erreur"]
