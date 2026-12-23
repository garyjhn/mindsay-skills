#!/usr/bin/env python3
"""Client en ligne de commande pour la base de connaissance Mindsay (API Knowledge).

Lire, écrire, publier et ranger des articles depuis le terminal, avec des garde-fous :
rien n'est publié sans confirmation, rien n'est écrasé sans sauvegarde.

Configuration (variables d'environnement, ou fichier ~/.config/mindsay/.env) :
  MINDSAY_API_KEY    clé d'API de l'espace de travail (la seule obligatoire)
  MINDSAY_TENANT_ID  (facultatif) identifiant de l'espace ; lu automatiquement avec la clé
  MINDSAY_BASE_ID    (facultatif) base utilisée quand --base est omis
  MINDSAY_CORE_URL   (facultatif) adresse de l'API, défaut https://app.mindsay.io/gw/api/core

Lecture, rangement : bibliothèque standard seule.
Écrire depuis du markdown (create, update --file) : markdown-it-py, installé par setup.sh.
Commencer par :  python3 mindsay.py doctor
"""
import argparse, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

GW = os.environ.get("MINDSAY_CORE_URL", "https://app.mindsay.io/gw/api/core").rstrip("/")
IMG_PUBLIC = "https://core.mindsay.io/public/article-images/"
CANAUX = {"centre-aide": "HELP_CENTER", "agents": "INTERNAL_AGENTS", "bots": "EXTERNAL_CONNECTORS"}
CANAUX_NOMS = {v: k for k, v in CANAUX.items()}
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
HEX8 = re.compile(r"^[0-9a-f]{8,}$", re.I)


def home():
    return Path(os.environ.get("HOME", str(Path.home())))


def dossier_sauvegardes():
    return Path(os.environ.get("MINDSAY_BACKUP_DIR") or home() / "mindsay-sauvegardes")


class Echec(Exception):
    """Erreur attendue : message clair pour l'utilisateur, pas de trace Python."""


# ---------- configuration ----------
def fichiers_env():
    if os.environ.get("MINDSAY_ENV_FILE"):
        return [Path(os.environ["MINDSAY_ENV_FILE"])]
    return [home() / ".config" / "mindsay" / ".env"]


def charger_env():
    for f in fichiers_env():
        if f.exists():
            for line in f.read_text(encoding="utf-8").splitlines():
                m = re.match(r"\s*([A-Z_][A-Z0-9_]*)\s*=\s*(.*?)\s*$", line)
                if m and m.group(1) not in os.environ:
                    os.environ[m.group(1)] = m.group(2).strip().strip('"').strip("'")


def url_rbac():
    if os.environ.get("MINDSAY_RBAC_URL"): return os.environ["MINDSAY_RBAC_URL"].rstrip("/")
    return (GW[:-5] if GW.endswith("/core") else GW) + "/rbac"


def tenant_depuis_la_cle(cle):
    """L'identifiant de l'espace se lit avec la clé seule : inutile de le demander à la personne."""
    req = urllib.request.Request(url_rbac() + "/company", headers={"X-Api-Key": cle})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read()).get("id")
    except Exception:
        return None


def entetes():
    charger_env()
    cle = os.environ.get("MINDSAY_API_KEY")
    if not cle:
        raise Echec("Configuration incomplète : il manque MINDSAY_API_KEY.\n"
                    "Créez une clé Workspace dans Mindsay (Paramètres › Intégrations › Clés API), puis enregistrez-la dans "
                    "~/.config/mindsay/.env sur une ligne : MINDSAY_API_KEY=msk_live_…\n"
                    "Vérifiez ensuite avec : python3 mindsay.py doctor")
    if not os.environ.get("MINDSAY_TENANT_ID"):
        tenant = tenant_depuis_la_cle(cle)
        if not tenant:
            raise Echec("L'identifiant de l'espace n'a pas pu être lu avec cette clé (clé refusée ou réseau).\n"
                        "Vérifiez la clé avec : python3 mindsay.py doctor")
        os.environ["MINDSAY_TENANT_ID"] = tenant
    return {"X-Api-Key": cle, "X-Tenant-Id": os.environ["MINDSAY_TENANT_ID"]}


# ---------- appels à l'API ----------
class ApiError(Exception):
    def __init__(self, status, corps, methode, chemin):
        self.status, self.corps, self.methode, self.chemin = status, corps, methode, chemin
        super().__init__(f"{methode} {chemin} -> {status}")

    def detail(self):
        try:
            d = json.loads(self.corps)
            return d.get("detail") or d.get("message") or d.get("title") or self.corps[:300]
        except Exception:
            return (self.corps or "")[:300]


def expliquer(e):
    s, d = e.status, e.detail()
    if s == 401:
        return ("La clé d'API est refusée (401). Vérifiez MINDSAY_API_KEY et MINDSAY_TENANT_ID, "
                "puis lancez : python3 mindsay.py doctor")
    if s == 403:
        return (f"Droit manquant (403) : votre clé n'a pas le droit de faire cela ({d}). "
                "Demandez à un administrateur d'ajouter le droit à la clé.")
    if s == 404:
        return f"Introuvable (404) : {e.methode} {e.chemin}. Vérifiez l'identifiant et la base. {d}"
    if s == 409:
        return f"Conflit (409) : l'article a changé entre-temps. Relancez la commande. {d}"
    if s == 429:
        return "Trop de demandes (429) : attendez une minute et relancez."
    return f"Erreur {s} sur {e.methode} {e.chemin} : {d}"


def api(methode, chemin, params=None, corps=None, brut=False, essais=3, entetes_plus=None):
    url = GW + chemin + ("?" + urllib.parse.urlencode(params) if params else "")
    data = json.dumps(corps).encode() if corps is not None else None
    h = {**entetes(), **(entetes_plus or {})}
    if data: h["Content-Type"] = "application/json"
    # On ne rejoue jamais un POST : un nouvel essai pourrait créer un doublon.
    essais = 1 if methode == "POST" else essais
    for n in range(essais):
        req = urllib.request.Request(url, data=data, headers=h, method=methode)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read()
                if brut: return raw
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503, 504) and n < essais - 1:
                time.sleep(2 * (n + 1)); continue
            raise ApiError(e.code, e.read().decode(errors="replace"), methode, chemin)
        except urllib.error.URLError as e:
            if n < essais - 1 and methode != "POST":
                time.sleep(2 * (n + 1)); continue
            raise Echec(f"Connexion impossible à {GW} ({e.reason}). Vérifiez votre réseau ou le VPN.")


# ---------- résolution des noms et identifiants ----------
def liste_bases():
    return api("GET", "/bases")["content"]


def base_defaut():
    charger_env()
    bases = liste_bases()
    if os.environ.get("MINDSAY_BASE_ID"):
        return os.environ["MINDSAY_BASE_ID"]
    if len(bases) == 1: return bases[0]["id"]
    raise Echec("Cet espace a plusieurs bases : précisez --base <identifiant>.\n"
                + "\n".join(f"  {b['id']}  {b['name']}" for b in bases))


def nom_base(base_id):
    try: return next(b["name"] for b in liste_bases() if b["id"] == base_id)
    except StopIteration: return base_id


def tous_articles(base_id):
    out, page = [], 0
    while True:
        d = api("GET", "/articles", {"baseId": base_id, "page": page, "size": 100})
        out += d["content"]
        if page >= d["totalPages"] - 1: break
        page += 1
    return out


def resoudre(ref, base_id, strict=False):
    """Un article se désigne par son identifiant (complet ou 8 premiers caractères) ou son titre.
    strict=True (commandes qui écrivent) : titre exact seulement, jamais une partie du titre."""
    if UUID.match(ref): return ref
    arts = tous_articles(base_id)
    tests = [lambda a: HEX8.match(ref) and a["id"].startswith(ref.lower()),
             lambda a: a["title"].lower() == ref.lower()]
    if not strict: tests.append(lambda a: ref.lower() in a["title"].lower())
    for t in tests:
        hits = [a for a in arts if t(a)]
        if len(hits) == 1: return hits[0]["id"]
        if len(hits) > 1:
            raise Echec(f"« {ref} » correspond à plusieurs articles : précisez l'identifiant.\n" + "\n".join(
                f"  {a['id']}  [{a['section']['name']}] {a['title']}" for a in hits))
    raise Echec(f"Aucun article ne correspond à « {ref} »"
                + (" (titre exact ou identifiant requis pour cette commande)." if strict else "."))


def resoudre_section(ref, base_id):
    secs = api("GET", f"/bases/{base_id}/sections")
    for s in secs:
        if s["id"] == ref or s["id"].startswith(ref) and HEX8.match(ref): return s["id"]
    hits = [s for s in secs if s["name"].lower() == ref.lower()]
    if len(hits) == 1: return hits[0]["id"]
    raise Echec(f"Section « {ref} » introuvable. Sections de la base :\n"
                + "\n".join(f"  {s['id']}  {s['name']}" for s in secs))


def lire_article(aid, publiee=False):
    """Par défaut, la version de travail : c'est le brouillon s'il existe, sinon la version publiée."""
    return api("GET", f"/articles/{aid}", params=None if publiee else {"view": "working"})


# ---------- garde-fous ----------
def confirmer(a, message):
    """Demande l'accord avant une action visible ou irréversible.
    Au terminal : question o/N. Sans terminal (Claude) : exige --oui, à passer SEULEMENT après
    l'accord explicite de la personne."""
    print(message)
    if getattr(a, "oui", False): return
    if sys.stdin.isatty():
        if input("Confirmer ? [o/N] ").strip().lower() in ("o", "oui", "y", "yes"): return
        raise Echec("Annulé, rien n'a été fait.")
    raise Echec("Confirmation requise. Montrez ce message à la personne ; si elle est d'accord, "
                "relancez la même commande avec --oui.")


def sauvegarder(aid, publiee, travail):
    d = dossier_sauvegardes(); d.mkdir(parents=True, exist_ok=True)
    f = d / f"{datetime.now():%Y%m%d-%H%M%S}-{aid[:8]}.json"
    f.write_text(json.dumps({"id": aid, "publiee": publiee, "brouillon": travail}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Sauvegarde : {f}")
    return f


def entete_ecriture(base_id, art=None):
    print(f"Base : {nom_base(base_id)} ({base_id[:8]})"
          + (f"   Article : « {art['title']} » ({art['id'][:8]})" if art else ""))


# ---------- commandes de lecture ----------
def cmd_doctor(a):
    ok = True
    def ligne(bon, texte):
        nonlocal ok
        ok = ok and bon
        print(("OK  " if bon else "ERREUR  ") + texte)
    charger_env()
    trouves = [str(f) for f in fichiers_env() if f.exists()]
    ligne(True, "fichier de configuration : " + (", ".join(trouves) if trouves else "aucun (variables d'environnement seules)"))
    ligne(bool(os.environ.get("MINDSAY_API_KEY")), "MINDSAY_API_KEY définie")
    if not ok: raise Echec("Créez une clé Workspace dans Mindsay (Paramètres › Intégrations › Clés API) et enregistrez-la dans ~/.config/mindsay/.env : MINDSAY_API_KEY=msk_live_…")
    if os.environ.get("MINDSAY_TENANT_ID"):
        ligne(True, "MINDSAY_TENANT_ID définie")
    else:
        t = tenant_depuis_la_cle(os.environ["MINDSAY_API_KEY"])
        ligne(bool(t), f"espace de travail lu avec la clé : {t}" if t else "espace de travail illisible : la clé est refusée ou le réseau est coupé")
        if not t: raise Echec("Vérifiez la clé : copiez-la en entier, sans espace.")
        os.environ["MINDSAY_TENANT_ID"] = t
    try:
        bases = liste_bases()
        ligne(True, f"connexion à {GW} : {len(bases)} base(s) accessible(s)")
        for b in bases: print(f"      {b['id']}  {b['name']}  ({b['articleCount']} articles)")
    except ApiError as e:
        ligne(False, expliquer(e))
    try:
        import markdown_it  # noqa: F401
        ligne(True, "markdown-it-py installé (écriture depuis du markdown possible)")
    except ImportError:
        venv = python_du_venv()
        print(("OK  " if venv else "À FAIRE  ") + "markdown-it-py : "
              + ("installé pour ce skill" if venv else "lancez bash scripts/setup.sh pour écrire depuis du markdown"))
    if not ok: raise Echec("Au moins un contrôle a échoué.")
    print("Tout est prêt.")


def cmd_bases(a):
    for b in liste_bases():
        print(f"{b['id']}  {b['name']:34} {b['articleCount']:4} articles  {b['sectionCount']:3} sections  {b['visibility']}")


def cmd_sections(a):
    for s in api("GET", f"/bases/{a.base}/sections"):
        print(f"{s['id']}  pos{s['position']:3}  {s['name']:24} {s['articleCount']:4} articles")


def cmd_tree(a):
    arts = tous_articles(a.base)
    enfants = {}
    for x in arts: enfants.setdefault(x["parentId"], []).append(x)
    for s in sorted(api("GET", f"/bases/{a.base}/sections"), key=lambda x: x["position"]):
        if a.section and a.section.lower() not in s["name"].lower(): continue
        print(f"\n## {s['name']}  ({s['articleCount']})")
        def rec(pid, ind):
            for x in sorted(enfants.get(pid, []), key=lambda y: y["position"]):
                if x["section"]["name"] != s["name"]: continue
                flag = "" if x["status"] == "PUBLISHED" else f"  [{x['status']}]"
                draft = "  (brouillon en attente)" if x.get("hasDraftVersion") else ""
                print("  " + "  " * ind + f"- {x['title']}{flag}{draft}   {x['id'][:8]}")
                rec(x["id"], ind + 1)
        rec(None, 0)


def cmd_find(a):
    trouve = False
    for x in tous_articles(a.base):
        if a.motif.lower() in x["title"].lower():
            trouve = True
            print(f"{x['id']}  [{x['section']['name']:18}] {x['status']:9} {x['title']}")
    if not trouve: print("Aucun article ne correspond.")


def url_publique(art, base_id):
    """Adresse du centre d'aide public d'un article publié (None si introuvable)."""
    if art.get("status") != "PUBLISHED" or "HELP_CENTER" not in (art.get("channels") or []): return None
    try:
        for c in api("GET", "/admin/help-centers"):
            if c.get("baseId") == base_id and c.get("status") == "PUBLISHED" and c.get("subdomain"):
                return f"https://app.mindsay.io/{art.get('sourceLocale') or 'fr'}/{c['subdomain']}/article-{art['id']}"
    except ApiError:
        return None
    return None


def blocs_enrichis(doc):
    """Nombre de blocs enrichis au premier niveau ; des questions repliables qui se suivent forment une seule FAQ."""
    n, avant = 0, None
    for b in doc.get("content") or []:
        t = b.get("type")
        if t in ("callout", "steps", "tabs", "collapsible", "cards", "customHtml", "apiCall") and not (t == avant == "collapsible"): n += 1
        avant = t
    return n


def cmd_check(a):
    """Contrôle d'un article déjà écrit : structure des blocs, liens, images, puis page publique si elle existe."""
    import validate
    aid = resoudre(a.article, a.base)
    art = lire_article(aid)
    doc = art["content"]
    res = validate.valider(doc)
    liens, images, h2 = set(), [], 0
    def rec(n):
        nonlocal h2
        if isinstance(n, dict):
            for mk in n.get("marks", []) or []:
                if mk.get("type") == "link":
                    mm = re.match(r"^#/(article|section)/([0-9a-f-]{36})$", (mk.get("attrs") or {}).get("href") or "")
                    if mm: liens.add(mm.groups())
            if n.get("type") == "image": images.append(n.get("attrs") or {})
            if n.get("type") == "heading" and (n.get("attrs") or {}).get("level") == 2: h2 += 1
            for c in n.get("content", []) or []: rec(c)
    rec(doc)
    riches = blocs_enrichis(doc)
    ids = {x["id"] for x in tous_articles(a.base)} if liens else set()
    for genre, ident in sorted(liens):
        if genre == "article" and ident not in ids:
            res.append(("erreur", "lien", f"le lien interne #/article/{ident} ne mène à aucun article de cette base"))
    for im in images:
        if im.get("src") and not im["src"].startswith(IMG_PUBLIC) and not im["src"].startswith("/gw/public/article-images/"):
            res.append(("avis", "image", f"image hébergée hors de Mindsay : {im['src'][:70]} (utilisez image --rehost)"))
    if riches > 3: res.append(("avis", "mise en page", f"{riches} blocs enrichis : au-delà de trois par article, le lecteur ne parcourt plus la page d'un coup d'œil"))
    if not (art.get("description") or "").strip(): res.append(("avis", "description", "l'article n'a pas de description (une phrase de 15 à 20 mots)"))
    if (art.get("wordCount") or 0) > 300 and h2 == 0: res.append(("avis", "structure", "plus de 300 mots sans titre de niveau 2"))
    url = url_publique(art, a.base)
    print(f"Article : « {art['title']} » ({art['id'][:8]}), version {'publiée' if art['status'] == 'PUBLISHED' and not art.get('hasDraftVersion') else 'de travail'}, {art.get('wordCount')} mots")
    err = validate.erreurs(res)
    for niveau, chemin, msg in res: print(f"  {'ERREUR' if niveau == 'erreur' else 'avis  '} {chemin} : {msg}")
    if not res: print("  Structure : aucun problème.")
    if url:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "mindsay-knowledge-base"})
            with urllib.request.urlopen(req, timeout=30) as r: html = r.read().decode("utf-8", "replace")
            ok = art["title"].split(" (")[0][:30] in html
            note = "le titre s'affiche" if ok else "titre introuvable dans la page"
            print(f"  Page publique : {r.url} ({r.status}) : {note}")
            print("  À regarder ensuite : ouvrez cette adresse (navigateur) et vérifiez à l'œil les encadrés, étapes, onglets et images.")
        except Exception as e:
            print(f"  Page publique : {url} (non lisible : {e}) ; un cache de 60 secondes peut retarder l'affichage.")
    elif art["status"] == "PUBLISHED": print("  Page publique : aucune (article non diffusé dans le centre d'aide, ou centre non publié).")
    else: print("  Page publique : l'article n'est pas publié ; vérifiez dans l'éditeur Mindsay.")
    if err: raise Echec(f"{len(err)} erreur(s) à corriger.")


def cmd_link(a):
    """Donne le lien interne prêt à coller vers un ou plusieurs articles de la base (ou d'une autre : adresse publique)."""
    trouves = [x for x in tous_articles(a.base) if a.motif.lower() in x["title"].lower()]
    if not trouves: raise Echec(f"Aucun article ne contient « {a.motif} » dans son titre. Essayez un autre mot, ou `find`.")
    for x in trouves[:12]:
        flag = "" if x["status"] == "PUBLISHED" else f"   [{x['status']} : invisible des lecteurs tant qu'il n'est pas publié]"
        print(f"[{x['title']}](#/article/{x['id']}){flag}")
    if len(trouves) > 12: print(f"… et {len(trouves) - 12} autres : précisez le titre.")
    print("Ce lien vaut pour un article de la même base. Pour une autre base, utilisez l'adresse publique (mindsay.py check <article> la donne).")


def python_du_venv():
    for p in (HERE / ".venv" / "bin" / "python", HERE / ".venv" / "Scripts" / "python.exe"):
        if p.exists(): return p
    return None


def importer_md2tiptap(obligatoire=True):
    """Le convertisseur markdown. Absent de ce Python mais installé par setup.sh : la commande est relancée avec lui."""
    try:
        import md2tiptap
        return md2tiptap
    except ImportError:
        py = python_du_venv()
        # sys.prefix, pas sys.executable : le python du venv est un lien vers le même binaire
        if py and Path(sys.prefix) != HERE / ".venv":
            sys.stdout.flush()
            sys.exit(subprocess.call([str(py), str(HERE / "mindsay.py")] + sys.argv[1:]))
        if not obligatoire: return None
        raise Echec("La bibliothèque markdown-it-py manque. Lancez une fois : bash scripts/setup.sh")


def cmd_read(a):
    aid = resoudre(a.article, a.base)
    art = lire_article(aid, publiee=a.publiee)
    importer_md2tiptap(obligatoire=False)      # présent, il vérifie que chaque bloc se relit à l'identique
    import tiptap2md
    md, bruts = tiptap2md.convertir(art.get("content"))
    if a.format == "json":
        sortie = json.dumps(art, ensure_ascii=False, indent=1)
    else:
        lue = "publiée" if a.publiee else "de travail (le brouillon s'il existe)"
        sortie = md if a.format == "md" else (
            f"# {art['title']}\nid          {art['id']}\nstatut      {art['status']}"
            f"{'  (un brouillon non publié existe)' if art.get('hasDraftVersion') else ''}"
            f"\nversion lue {lue}"
            f"\ncanaux      {', '.join(CANAUX_NOMS.get(c, c) for c in art.get('channels') or []) or 'aucun (diffusé nulle part)'}"
            f"\nsection     {art['sectionId']}\nparent      {art.get('parentId')}"
            f"\nmots        {art.get('wordCount')}\ndescription {art.get('description')}\n\n{md}")
    if a.out:
        Path(a.out).write_text(sortie, encoding="utf-8"); print(f"Écrit dans {a.out}")
    else:
        print(sortie)
    if bruts and a.format != "json":
        print("À savoir : ces blocs n'ont pas d'écriture lisible et sont recopiés en JSON dans « :::brut » ("
              + ", ".join(bruts) + "). Laissez-les tels quels, ou modifiez-les dans l'éditeur Mindsay.", file=sys.stderr)


def cmd_export(a):
    """Copie toute la base dans un dossier local : un fichier markdown par version et par langue, plus index.json.
    Les skills d'entretien (audit, manques, changement) travaillent sur cette copie. Ne modifie rien dans Mindsay."""
    import tiptap2md
    importer_md2tiptap(obligatoire=False)
    dest = Path(a.out)
    if dest.exists() and any(dest.iterdir()):
        raise Echec(f"Le dossier {dest} n'est pas vide : choisissez-en un autre, pour ne pas mélanger deux copies.")
    (dest / "articles").mkdir(parents=True, exist_ok=True)
    lignes, echecs = [], []
    listes = [x for x in tous_articles(a.base) if x["status"] != "ARCHIVED" or a.archives]
    centre = adresse_du_centre(a.base)
    for n, x in enumerate(listes, 1):
        source = x.get("sourceLocale") or "fr"
        langues = [source] + [l["locale"] for l in x.get("locales") or []
                              if l["locale"] != source and l.get("coverageStatus") == "EXISTS" and l.get("status") not in (None, "ARCHIVED")]
        for langue in langues:
            en_place = None
            for vue in ("current", "working"):
                p = {"view": vue}
                if langue != source: p["locale"] = langue
                try: art = api("GET", f"/articles/{x['id']}", params=p)
                except ApiError as e:
                    echecs.append(f"{x['title']} ({langue}) : {e.status}"); break
                if langue != source and art.get("servedLocale") != langue:
                    echecs.append(f"{x['title']} : la version {langue} n'a pas été servie"); break
                texte = (art.get("title"), art.get("description"), art.get("content"))
                if vue == "working" and texte == en_place: continue      # pas de brouillon différent au-dessus
                version = "publiee" if vue == "current" and art.get("status") == "PUBLISHED" else "brouillon"
                en_place = texte
                md, _ = tiptap2md.convertir(art.get("content"))
                nom = f"articles/{x['id'][:8]}-{langue}-{version}.md"
                (dest / nom).write_text(md, encoding="utf-8")
                en_ligne = version == "publiee" and "HELP_CENTER" in (art.get("channels") or [])
                lignes.append({"id": x["id"], "titre": art["title"], "description": art.get("description"), "langue": langue,
                               "langue_source": source, "version": version, "statut": art.get("status"), "fichier": nom,
                               "section": (x.get("section") or {}).get("name"), "parent": art.get("parentId"),
                               "canaux": [CANAUX_NOMS.get(c, c) for c in art.get("channels") or []],
                               "cree": art.get("createdAt"), "modifie": art.get("updatedAt"), "publie": art.get("publishedAt"),
                               "verification": art.get("verificationStatus"), "expire": art.get("verificationExpiresAt"),
                               "votes_utile": art.get("helpfulCount"), "votes_pas_utile": art.get("notHelpfulCount"),
                               "etiquettes": art.get("tags") or [], "mots": art.get("wordCount"),
                               "adresse": centre.format(langue=langue, id=x["id"]) if centre and en_ligne else None})
        if n % 25 == 0: print(f"  {n} articles sur {len(listes)}", file=sys.stderr)
    (dest / "index.json").write_text(json.dumps({"base": {"id": a.base, "nom": nom_base(a.base)}, "date": datetime.now().isoformat(timespec="seconds"),
        "articles_dans_la_base": len(listes), "versions": lignes, "echecs": echecs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Copie de « {nom_base(a.base)} » dans {dest} : {len({l['id'] for l in lignes})} articles sur {len(listes)}, "
          f"{len(lignes)} versions, langues : {', '.join(sorted({l['langue'] for l in lignes})) or 'aucune'}.")
    if echecs: raise Echec(f"{len(echecs)} version(s) non copiée(s), l'analyse serait incomplète :\n" + "\n".join("  " + e for e in echecs[:20]))


def adresse_du_centre(base_id):
    """Modèle d'adresse publique des articles de la base (None sans centre d'aide publié, ou sans droit de le lire)."""
    try:
        for c in api("GET", "/admin/help-centers"):
            if c.get("baseId") == base_id and c.get("status") == "PUBLISHED" and c.get("subdomain"):
                return "https://app.mindsay.io/{langue}/" + c["subdomain"] + "/article-{id}"
    except ApiError: pass
    return None


# ---------- commandes d'écriture ----------
def doc_depuis(fichier):
    """Markdown (avec directives ::: pour les blocs riches) -> document de l'éditeur, contrôlé avant tout envoi."""
    md2tiptap = importer_md2tiptap()
    md2tiptap.WARN.clear()
    try:
        doc = md2tiptap.convert(Path(fichier).read_text(encoding="utf-8"))
    except md2tiptap.DirectiveError as e:
        raise Echec(f"Bloc riche mal écrit, {e}")
    for w in md2tiptap.WARN: print("  ! " + w, file=sys.stderr)
    import validate
    res = validate.valider(doc)
    for niveau, chemin, msg in res:
        if niveau == "avis": print(f"  ! {chemin} : {msg}", file=sys.stderr)
    if validate.erreurs(res):
        raise Echec("Le document n'est pas valide, rien n'a été envoyé :\n" + "\n".join(f"  {c} : {m}" for n, c, m in validate.erreurs(res)))
    return doc


def appliquer_canaux(aid, canaux):
    api("PUT", f"/articles/{aid}/channels", corps={"channels": canaux})
    print("Diffusion : " + ", ".join(CANAUX_NOMS.get(c, c) for c in canaux))


def liste_canaux(texte):
    out = []
    for c in (texte or "").split(","):
        c = c.strip().lower()
        if not c: continue
        if c not in CANAUX: raise Echec(f"Canal inconnu « {c} ». Choix : {', '.join(CANAUX)}.")
        out.append(CANAUX[c])
    return out


def resultats_publication(rendu):
    """Le compte rendu langue par langue : [{locale, status, reason}]."""
    return rendu.get("results") or [] if isinstance(rendu, dict) else []


def publier(aid, langues=None):
    """Publie les langues nommées (défaut : la langue d'écriture). L'API exige un corps JSON ;
    elle renvoie parfois des 500 passagers : on réessaie, mais jamais sur une erreur 4xx."""
    if not langues:
        langues = [api("GET", f"/articles/{aid}").get("sourceLocale") or "fr"]
    relu = False
    for n in range(5):
        try:
            rendu = api("PUT", f"/articles/{aid}/publish", corps={"locales": langues}, essais=1)
            bloquees = [x["locale"] for x in resultats_publication(rendu) if x.get("reason") == "INVALID_STATUS"]
            if not bloquees or relu: return rendu
            api("PUT", f"/articles/{aid}/submit-review", essais=1)
            relu = True
        except ApiError as e:
            if "INVALID_STATUS_TRANSITION" in (e.corps or "") and not relu:
                # Un brouillon passe par la relecture avant d'être publié.
                api("PUT", f"/articles/{aid}/submit-review", essais=1)
                relu = True
                continue
            if e.status < 500 or n >= 3: raise
            print(f"  Publication refusée ({e.status}), nouvel essai dans 15 s…", file=sys.stderr)
            time.sleep(15)


def publier_avec_accord(a, aid, art, canaux, langues):
    langues = langues or [art.get("sourceLocale") or "fr"]
    cible = canaux or art.get("channels") or []
    qui = ", ".join(CANAUX_NOMS.get(c, c) for c in cible) or "AUCUN canal : l'article sera publié mais visible nulle part"
    confirmer(a, f"PUBLICATION : « {art['title']} » en {', '.join(langues)}. Diffusion : {qui}.\n"
                 "Les lecteurs verront cette version.")
    rendu = publier(aid, langues)
    # L'API répond langue par langue : une langue vide est laissée hors ligne, sans erreur.
    resultats = resultats_publication(rendu)
    refus = [r for r in resultats if r.get("status") != "PUBLISHED" and r.get("reason") != "NOTHING_TO_PUBLISH"]
    if resultats and len(refus) == len(resultats):
        raise Echec("Rien n'a été publié : " + ", ".join(f"{r.get('locale')} ({r.get('reason') or r.get('status')})" for r in refus))
    if canaux: appliquer_canaux(aid, canaux)
    for r in refus:
        print(f"⚠️  {r.get('locale')} reste hors ligne : {r.get('reason') or r.get('status')}")
    print("Publié.")


def cmd_create(a):
    canaux = liste_canaux(a.canaux)
    if a.publish and not canaux:
        raise Echec("--publish demande --canaux (centre-aide, agents, bots) : sans canal, l'article "
                    "serait publié mais visible nulle part.")
    section = resoudre_section(a.section, a.base)
    doc = doc_depuis(a.file) if a.file else {"type": "doc", "content": [{"type": "paragraph"}]}
    corps = {"baseId": a.base, "sectionId": section, "title": a.title, "description": a.desc or "", "content": doc}
    if a.parent: corps["parentId"] = resoudre(a.parent, a.base, strict=True)
    entete_ecriture(a.base)
    art = api("POST", "/articles", corps=corps)
    print(f"Brouillon créé : « {a.title} » ({art['id']})")
    if a.file: rehost(art["id"], Path(a.file).parent)
    if a.publish: publier_avec_accord(a, art["id"], {**art, "title": a.title}, canaux, None)
    else: print("Rien n'est en ligne : c'est un brouillon. Publiez avec : mindsay.py publish <id> --canaux …")


def blocs_perdus(ancien, nouveau):
    """Blocs riches de l'ancien contenu qui manquent dans le nouveau : {type: nombre perdu}."""
    import validate
    basiques = {"doc", "paragraph", "heading", "text", "hardBreak", "bulletList", "orderedList", "listItem", "blockquote",
                "horizontalRule", "table", "tableRow", "tableHeader", "tableCell", "image", "codeBlock",
                "step", "tab", "card", "apiLine"}
    def compte(doc):
        c = {}
        def rec(n):
            if isinstance(n, dict):
                t = n.get("type")
                if t and t not in basiques: c[t] = c.get(t, 0) + 1
                for x in n.get("content", []) or []: rec(x)
        rec(doc); return c
    a, b = compte(ancien), compte(nouveau)
    return {t: n - b.get(t, 0) for t, n in a.items() if n > b.get(t, 0)}


def cmd_update(a):
    aid = resoudre(a.article, a.base, strict=True)
    art = lire_article(aid)
    entete_ecriture(a.base, art)
    if art["status"] == "PUBLISHED" and art.get("hasDraftVersion") and not a.ecraser_brouillon:
        raise Echec("Cet article a un brouillon en cours, peut-être celui d'un collègue. Le remplacer l'effacerait.\n"
                    "Lisez-le d'abord (mindsay.py read <id>), puis, si vous voulez le remplacer, ajoutez --ecraser-brouillon.")
    nouveau = None
    if a.file:
        nouveau = doc_depuis(a.file)
        perdus = blocs_perdus(art.get("content"), nouveau)
        if perdus and not a.accepter_perte:
            raise Echec("Ce fichier ferait disparaître des blocs de l'article : "
                        + ", ".join(f"{n} × {t}" for t, n in sorted(perdus.items()))
                        + ".\nPartez du markdown actuel (mindsay.py read <id> --format md --out article.md), où ces blocs sont écrits en « ::: », "
                        "ou ajoutez --accepter-perte si leur perte est voulue.")
    publiee = api("GET", f"/articles/{aid}") if art["status"] == "PUBLISHED" else None
    sauvegarder(aid, publiee, art)
    corps = {"title": a.title or art["title"],
             "description": a.desc if a.desc is not None else art.get("description"),
             "content": nouveau if a.file else art["content"]}
    api("PUT", f"/articles/{aid}", corps=corps)
    print("Brouillon mis à jour.")
    if a.file: rehost(aid, Path(a.file).parent)
    if a.publish: publier_avec_accord(a, aid, {**art, "title": corps["title"]}, liste_canaux(a.canaux), None)
    else: print("Non publié : la version en ligne est inchangée. Pour publier : mindsay.py publish <id>")


def cmd_publish(a):
    aid = resoudre(a.article, a.base, strict=True)
    art = lire_article(aid)
    entete_ecriture(a.base, art)
    langues = [x.strip() for x in a.langues.split(",")] if a.langues else None
    publier_avec_accord(a, aid, art, liste_canaux(a.canaux), langues)


def cmd_channels(a):
    aid = resoudre(a.article, a.base, strict=True)
    art = lire_article(aid)
    entete_ecriture(a.base, art)
    if art["status"] != "PUBLISHED":
        raise Echec("Les canaux se règlent sur un article publié : publiez-le d'abord.")
    canaux = liste_canaux(a.canaux)
    confirmer(a, f"DIFFUSION de « {art['title']} » : {', '.join(CANAUX_NOMS.get(c, c) for c in canaux) or 'aucun canal (retiré de partout)'}.")
    appliquer_canaux(aid, canaux)


def cmd_move(a):
    aid = resoudre(a.article, a.base, strict=True)
    art = lire_article(aid)
    entete_ecriture(a.base, art)
    freres = [x for x in tous_articles(a.base) if x["parentId"] == art.get("parentId")
              and x["id"] != aid and x["section"]["id"] == art["sectionId"]]
    pos = a.position
    if a.first: pos = min([f["position"] for f in freres] or [0]) - 1
    if a.last: pos = max([f["position"] for f in freres] or [0]) + 1
    if pos is None: raise Echec("Précisez --position N, --first ou --last.")
    api("PUT", f"/articles/{aid}/move", corps={"position": pos})
    print(f"Déplacé en position {pos}.")


def cmd_delete(a):
    aid = resoudre(a.article, a.base, strict=True)
    art = lire_article(aid)
    enfants = [x for x in tous_articles(a.base) if x["parentId"] == aid]
    entete_ecriture(a.base, art)
    if enfants and not a.avec_enfants:
        raise Echec(f"« {art['title']} » a {len(enfants)} sous-article(s). Déplacez-les d'abord, "
                    "ou ajoutez --avec-enfants pour les supprimer aussi.")
    confirmer(a, f"SUPPRESSION DÉFINITIVE de « {art['title']} »"
                 + (f" et de ses {len(enfants)} sous-article(s)" if enfants else "")
                 + ". Une sauvegarde est faite avant, mais l'article disparaît de la base.")
    publiee = api("GET", f"/articles/{aid}") if art["status"] == "PUBLISHED" else None
    sauvegarder(aid, publiee, art)
    api("DELETE", f"/articles/{aid}")
    print("Supprimé.")


def cmd_restore(a):
    d = json.loads(Path(a.fichier).read_text(encoding="utf-8"))
    src = d["publiee"] if a.version == "publiee" and d.get("publiee") else d["brouillon"]
    entete_ecriture(a.base)
    corps = {"title": src["title"], "description": src.get("description"), "content": src["content"]}
    try:
        lire_article(d["id"])
        api("PUT", f"/articles/{d['id']}", corps=corps)
        print(f"Brouillon de « {src['title']} » restauré. Il n'est pas publié.")
    except ApiError as e:
        if e.status != 404: raise
        art = api("POST", "/articles", corps={**corps, "baseId": a.base, "sectionId": src["sectionId"],
                                                **({"parentId": src["parentId"]} if src.get("parentId") else {})})
        print(f"L'article n'existe plus : recréé en brouillon sous un nouvel identifiant ({art['id']}).")


# ---------- images ----------
def _sniff(b):
    if b[:8] == b"\x89PNG\r\n\x1a\n": return "image/png", ".png"
    if b[:3] == b"\xff\xd8\xff": return "image/jpeg", ".jpg"
    if b[:6] in (b"GIF87a", b"GIF89a"): return "image/gif", ".gif"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP": return "image/webp", ".webp"
    return None, None


def televerser(aid, data, nom):
    """POST multipart ; le Content-Type doit correspondre aux octets réels de l'image."""
    ct, sfx = _sniff(data)
    if not ct: raise Echec(f"Format d'image non accepté (png, jpeg, webp, gif) : {nom}")
    nom = (os.path.splitext(re.sub(r"[^A-Za-z0-9._-]", "_", nom))[0] or "image")[:70] + sfx
    limite = "----mindsay" + str(int(time.time() * 1000))
    corps = (f"--{limite}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{nom}\"\r\n"
             f"Content-Type: {ct}\r\n\r\n").encode() + data + f"\r\n--{limite}--\r\n".encode()
    h = entetes(); h["Content-Type"] = f"multipart/form-data; boundary={limite}"
    req = urllib.request.Request(f"{GW}/articles/{aid}/images", data=corps, headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return IMG_PUBLIC + json.loads(r.read())["id"]
    except urllib.error.HTTPError as e:
        print(f"  ! image refusée ({e.code}) {nom} : {e.read().decode()[:150]}", file=sys.stderr)
        return None


def image_locale(src, dossier):
    """Une image écrite « captures/menu.png » se lit à côté du fichier markdown, jamais en dehors de son dossier."""
    if not dossier or not src: return None
    racine = Path(dossier).resolve(); f = (racine / urllib.parse.unquote(src)).resolve()
    return f if f.is_file() and racine in f.parents else None


def rehost(aid, dossier=None):
    """Ré-héberge sur Mindsay chaque image encore servie par un domaine extérieur.
    Lit le brouillon (view=working) : sinon, sur un article publié qui a un brouillon, l'écriture finale
    écraserait ce brouillon par la version publiée."""
    art = lire_article(aid)
    doc = art["content"]; externes = []
    def rec(n):
        if isinstance(n, dict):
            if n.get("type") == "image" and not (n["attrs"].get("src") or "").startswith((IMG_PUBLIC, "/gw/public/article-images/")):
                externes.append(n)
            for c in n.get("content", []) or []: rec(c)
        elif isinstance(n, list):
            for c in n: rec(c)
    rec(doc)
    if not externes: return 0
    n = 0
    for node in externes:
        src = node["attrs"]["src"]
        if src.startswith("data:"):
            import base64
            data = base64.b64decode(src.split(",", 1)[1]); nom = "inline.png"
        elif not re.match(r"^https?://", src):
            f = image_locale(src, dossier)
            if not f: print(f"  ! image introuvable à côté du fichier markdown : {src[:70]}", file=sys.stderr); continue
            data, nom = f.read_bytes(), f.name
        else:
            try:
                with urllib.request.urlopen(urllib.request.Request(
                        src, headers={"User-Agent": "mindsay-knowledge-base"}), timeout=120) as r:
                    data = r.read()
            except Exception as e:
                print(f"  ! téléchargement impossible {src[:70]} ({e})", file=sys.stderr); continue
            nom = src.split("/")[-1].split("?")[0] or "image"
        url = televerser(aid, data, nom)
        if url: node["attrs"]["src"] = url; n += 1
    if n:
        api("PUT", f"/articles/{aid}", corps={"title": art["title"], "description": art.get("description"), "content": doc})
        print(f"  {n} image(s) hébergée(s) sur Mindsay.")
    return n


def cmd_image(a):
    aid = resoudre(a.article, a.base, strict=True)
    entete_ecriture(a.base, lire_article(aid))
    if a.rehost:
        rehost(aid); return
    if not a.file: raise Echec("Précisez --file <image> ou --rehost.")
    print(televerser(aid, Path(a.file).read_bytes(), os.path.basename(a.file)) or "Échec du téléversement.")


# ---------- ligne de commande ----------
def construire_parseur():
    commun = argparse.ArgumentParser(add_help=False)
    commun.add_argument("--base", default=argparse.SUPPRESS, help="identifiant de la base")
    commun.add_argument("--oui", action="store_true", default=argparse.SUPPRESS,
                        help="confirme l'action (seulement après l'accord de la personne)")
    p = argparse.ArgumentParser(prog="mindsay.py", parents=[commun], description="Client de la base de connaissance Mindsay")
    sub = p.add_subparsers(dest="cmd", required=True)
    def cmd(nom, f, aide):
        sp = sub.add_parser(nom, parents=[commun], help=aide); sp.set_defaults(f=f); return sp

    cmd("doctor", cmd_doctor, "vérifier la configuration et la connexion")
    cmd("bases", cmd_bases, "lister les bases")
    cmd("sections", cmd_sections, "lister les sections de la base")
    cmd("tree", cmd_tree, "afficher l'arborescence").add_argument("--section")
    cmd("find", cmd_find, "chercher par titre").add_argument("motif")
    cmd("link", cmd_link, "donner le lien interne prêt à coller vers un article").add_argument("motif")
    cmd("check", cmd_check, "contrôler un article : blocs, liens, images, page publique").add_argument("article")

    r = cmd("read", cmd_read, "lire un article (version de travail par défaut)")
    r.add_argument("article"); r.add_argument("--format", choices=["md", "json", "info"], default="info")
    r.add_argument("--out"); r.add_argument("--publiee", action="store_true", help="lire la version publiée")

    ex = cmd("export", cmd_export, "copier toute la base dans un dossier local, pour l'analyser")
    ex.add_argument("--out", required=True); ex.add_argument("--archives", action="store_true", help="inclure les articles archivés")

    c = cmd("create", cmd_create, "créer un brouillon depuis un fichier markdown")
    c.add_argument("--title", required=True); c.add_argument("--section", required=True, help="nom ou identifiant")
    c.add_argument("--parent"); c.add_argument("--desc"); c.add_argument("--file")
    c.add_argument("--publish", action="store_true"); c.add_argument("--canaux", help="centre-aide,agents,bots")

    u = cmd("update", cmd_update, "modifier un article (brouillon)")
    u.add_argument("article"); u.add_argument("--file"); u.add_argument("--title"); u.add_argument("--desc")
    u.add_argument("--publish", action="store_true"); u.add_argument("--canaux")
    u.add_argument("--ecraser-brouillon", dest="ecraser_brouillon", action="store_true")
    u.add_argument("--accepter-perte", dest="accepter_perte", action="store_true")

    pb = cmd("publish", cmd_publish, "publier le brouillon")
    pb.add_argument("article"); pb.add_argument("--langues", help="ex. fr,en (défaut : langue d'écriture)")
    pb.add_argument("--canaux", help="centre-aide,agents,bots")

    ch = cmd("channels", cmd_channels, "régler où un article publié est visible")
    ch.add_argument("article"); ch.add_argument("--canaux", required=True, help="centre-aide,agents,bots (vide : aucun)")

    m = cmd("move", cmd_move, "réordonner un article parmi ses frères")
    m.add_argument("article"); m.add_argument("--position", type=int)
    m.add_argument("--first", action="store_true"); m.add_argument("--last", action="store_true")

    i = cmd("image", cmd_image, "téléverser une image, ou ré-héberger les images externes")
    i.add_argument("article"); i.add_argument("--file"); i.add_argument("--rehost", action="store_true")

    d = cmd("delete", cmd_delete, "supprimer un article (définitif, avec sauvegarde)")
    d.add_argument("article"); d.add_argument("--avec-enfants", dest="avec_enfants", action="store_true")

    rs = cmd("restore", cmd_restore, "restaurer un article depuis une sauvegarde")
    rs.add_argument("fichier"); rs.add_argument("--version", choices=["brouillon", "publiee"], default="brouillon")
    return p


def main(argv=None):
    for flux in (sys.stdout, sys.stderr):      # Windows : accents et guillemets
        if hasattr(flux, "reconfigure"): flux.reconfigure(encoding="utf-8")
    a = construire_parseur().parse_args(argv)
    for k, v in (("base", None), ("oui", False)):
        if not hasattr(a, k): setattr(a, k, v)
    try:
        if a.cmd not in ("bases", "doctor") and not a.base:
            a.base = base_defaut()
        a.f(a)
    except Echec as e:
        print(str(e), file=sys.stderr); return 1
    except ApiError as e:
        print(expliquer(e), file=sys.stderr); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
