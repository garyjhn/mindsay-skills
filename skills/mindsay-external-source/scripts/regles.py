"""Règles pures du skill mindsay-external-source : aucune requête réseau, tout se teste hors ligne.

Ce que Mindsay refuse (ou facture) est contrôlé ICI, avant d'appeler l'API, pour échouer vite et expliquer pourquoi :
  - le scénario JavaScript (actions autorisées, champs autorisés, 30 actions, 8 000 caractères),
  - les sélecteurs CSS à exclure (un par élément, jamais de virgule, 50 au plus),
  - les chemins inclus / exclus (un chemin seul, joker *, jamais les deux listes à la fois, 50 au plus),
  - le tri des pages trouvées par l'analyse (ce qui ne sert à rien est écarté AVANT de créer la source),
  - le diagnostic du texte d'une page lue (menus, cookies, pieds de page, texte répété d'une page à l'autre).
"""
import json
import re
from collections import Counter
from urllib.parse import urlparse

# ---------------------------------------------------------------- scénario JavaScript
# Actions Scrapfly acceptées par Mindsay : une seule clé par action, uniquement ces champs. `execute` (JavaScript libre) est refusé.
CHAMPS_ACTIONS = {
    "click": ({"selector"}, {"selector", "ignore_if_not_visible", "multiple"}),
    "fill": ({"selector", "value"}, {"selector", "value", "clear"}),
    "wait": None,  # un nombre de millisecondes, pas un objet
    "wait_for_selector": (set(), {"selector", "state", "timeout", "ignore"}),
    "wait_for_navigation": (set(), {"timeout"}),
    "scroll": (set(), {"selector", "element", "infinite", "click_selector"}),
    "condition": (set(), {"status_code", "selector", "selector_state", "timeout", "action"}),
}
MAX_ACTIONS = 30
MAX_SCENARIO = 8000


def valider_scenario(texte):
    """Rend (ok, problèmes). `texte` : le JSON tel qu'on l'enverra. Chaque problème dit l'action (numéro à partir de 1) et pourquoi."""
    if texte is None or str(texte).strip() == "":
        return True, []
    if len(texte) > MAX_SCENARIO:
        return False, ["Le scénario fait %d caractères : %d au plus." % (len(texte), MAX_SCENARIO)]
    try:
        actions = json.loads(texte)
    except ValueError as e:
        return False, ["Ce n'est pas du JSON valide (%s)." % e]
    if not isinstance(actions, list):
        return False, ["Un scénario est une LISTE d'actions : [ {...}, {...} ]."]
    if len(actions) > MAX_ACTIONS:
        return False, ["%d actions : %d au plus." % (len(actions), MAX_ACTIONS)]
    pb = []
    for i, a in enumerate(actions, 1):
        if not isinstance(a, dict) or len(a) != 1:
            pb.append("Action %d : une seule clé par action (par exemple {\"click\": {\"selector\": \"#plus\"}})." % i)
            continue
        nom, val = next(iter(a.items()))
        if nom == "execute":
            pb.append("Action %d : « execute » (JavaScript libre) est refusé par Mindsay. Cliquer, déplier, attendre se font avec click, wait, scroll." % i)
        elif nom not in CHAMPS_ACTIONS:
            pb.append("Action %d : « %s » n'existe pas. Actions permises : %s." % (i, nom, ", ".join(sorted(CHAMPS_ACTIONS))))
        elif nom == "wait":
            if isinstance(val, bool) or not isinstance(val, (int, float)) or val < 0:
                pb.append("Action %d : wait attend un nombre de millisecondes (ex. {\"wait\": 1500}), pas un objet." % i)
        else:
            requis, permis = CHAMPS_ACTIONS[nom]
            if not isinstance(val, dict):
                pb.append("Action %d : %s attend un objet de champs." % (i, nom))
                continue
            inconnus = sorted(set(val) - permis - ({"y"} if nom == "scroll" else set()))
            if inconnus:
                pb.append("Action %d : champ(s) inconnu(s) pour %s : %s. Permis : %s. Un champ inconnu ferait échouer la lecture chez le moteur, crédits dépensés." % (i, nom, ", ".join(inconnus), ", ".join(sorted(permis))))
            manque = sorted(requis - set(val))
            if manque:
                pb.append("Action %d : %s demande aussi : %s." % (i, nom, ", ".join(manque)))
            if nom == "scroll" and "y" in val:
                pb.append("Action %d : scroll n'a pas de champ « y » ; utiliser selector (« bottom » ou un sélecteur)." % i)
    return not pb, pb


# ---------------------------------------------------------------- sélecteurs CSS à exclure
# Retirés d'office par le moteur : inutile de les ajouter.
RETIRES_D_OFFICE = {"script", "style", "header", "footer", "[role=dialog]", "[class*=modal]", "img"}
BASE_PAR_DEFAUT = ["nav", "aside", ".cookie-banner"]
# Retirer l'un d'eux retire le contenu lui-même.
DANGEREUX = {"html", "body", "main", "article", "#content", ".content", "#main", ".main", "[role=main]", "#page", ".page", "#root", "#app", "#__next", "section"}


def valider_selecteurs(liste):
    """Rend (ok, problèmes, avertissements). Un sélecteur par élément de la liste, jamais « #a, .b » dans un seul."""
    pb, av = [], []
    if liste is None:
        return True, pb, av
    if not isinstance(liste, list):
        return False, ["La liste des sélecteurs doit être une liste."], av
    if len(liste) > 50:
        pb.append("%d sélecteurs : 50 au plus." % len(liste))
    vus = set()
    for i, s in enumerate(liste):
        t = (s or "").strip() if isinstance(s, str) else ""
        if not t:
            pb.append("Sélecteur %d : vide." % (i + 1))
            continue
        if "," in t.replace("\\,", "") and not re.search(r"\[[^\]]*,[^\]]*\]|\([^)]*,[^)]*\)", t):
            pb.append("Sélecteur %d (« %s ») : une virgule. Un sélecteur par élément de la liste, pas « #a, .b » collé." % (i + 1, t))
        if t.count("[") != t.count("]") or t.count("(") != t.count(")") or t.count('"') % 2 or t.count("'") % 2:
            pb.append("Sélecteur %d (« %s ») : crochets, parenthèses ou guillemets non fermés." % (i + 1, t))
        if t.lower() in DANGEREUX:
            av.append("« %s » retire sans doute le contenu lui-même : le garder pour la fin, et le vérifier sur le texte relu." % t)
        if t.lower() in RETIRES_D_OFFICE:
            av.append("« %s » est déjà retiré d'office par le moteur : inutile." % t)
        if t in vus:
            av.append("« %s » est donné deux fois." % t)
        vus.add(t)
    return not pb, pb, av


# ---------------------------------------------------------------- chemins inclus / exclus
def valider_chemins(exclure, garder):
    """Rend (ok, problèmes). Un chemin seul (« /blog/* »), jamais une adresse complète ; l'une ou l'autre liste, pas les deux."""
    pb = []
    exclure, garder = exclure or [], garder or []
    if exclure and garder:
        pb.append("« chemins exclus » et « chemins gardés » ne se donnent pas ensemble : Mindsay refuse (EXTERNAL_SOURCE_PATHS_EXCLUSIVE). Remplir une seule des deux listes.")
    for nom, lst in (("exclu", exclure), ("gardé", garder)):
        if len(lst) > 50:
            pb.append("%d chemins %ss : 50 au plus." % (len(lst), nom))
        for c in lst:
            if not isinstance(c, str) or not c.startswith("/"):
                pb.append("Chemin %s « %s » : un chemin commence par « / » (ex. /blog/*), sans schéma ni nom de site." % (nom, c))
            elif "://" in c or c.startswith("//"):
                pb.append("Chemin %s « %s » : pas d'adresse complète, seulement le chemin." % (nom, c))
            elif "?" in c:
                pb.append("Chemin %s « %s » : pas de « ? » (les adresses à « ? » se règlent avec ignoreQueryUrls)." % (nom, c))
    return not pb, pb


# ---------------------------------------------------------------- tri des pages trouvées par l'analyse
# Pages qui ne répondent à aucune question d'un visiteur : écartées d'avance, avec la raison.
BRUIT = [
    (r"/(cgu|cgv|cgvu|conditions[-_]generales[^/]*|terms[^/]*|mentions[-_]legales|legal[^/]*|privacy[^/]*|politique[-_]de[-_]confidentialite|confidentialite|cookies?|rgpd|gdpr)(/|\?|$)", "mentions légales, conditions ou cookies"),
    (r"/(login|log-in|signin|sign-in|connexion|inscription|register|signup|mon-compte|my-account|account|compte|espace-client|logout|deconnexion|password|mot-de-passe)(/|\?|$)", "connexion ou compte"),
    (r"/(cart|panier|basket|checkout|commande|paiement|payment|wishlist|favoris)(/|\?|$)", "panier ou paiement"),
    (r"/(search|recherche|resultats?|results?)(/|\?|$)", "page de résultats de recherche"),
    (r"/(tags?|etiquettes?|categories|category|auteurs?|authors?|archives?|archive)(/|\?|$)", "liste générée (étiquettes, auteurs, archives)"),
    (r"/page/\d+(/|\?|$)|[?&]page=\d+", "page 2, 3… d'une liste"),
    (r"/(feed|rss|atom|wp-json|wp-admin|wp-content|wp-includes|xmlrpc\.php|sitemap[^/]*\.xml|robots\.txt)(/|\?|$)", "technique (flux, administration)"),
    (r"/(plan-du-site|sitemap|accessibilite|accessibility)(/|\?|$)", "plan du site ou déclaration d'accessibilité"),
    (r"/(newsletter|unsubscribe|desinscription|merci|thank-you|thanks|confirmation)(/|\?|$)", "inscription ou page de remerciement"),
    (r"\.(pdf|jpe?g|png|gif|svg|webp|zip|mp4|mp3|docx?|xlsx?|pptx?)(\?|$)", "fichier, pas une page (un PDF se téléverse comme document)"),
    (r"/(404|403|500|erreur|error|introuvable|not-found)(/|\?|$)", "page d'erreur"),
    (r"/(print|imprimer|amp)(/|\?|$)|[?&](print|amp)=", "version imprimable ou AMP (doublon)"),
]
_BRUIT = [(re.compile(p, re.I), why) for p, why in BRUIT]


def trier_pages(rubriques, langues=None, max_pages=None, hote=None):
    """Classe les pages d'une analyse prête.

    rubriques : la liste `rubriques` de l'analyse ([{rubrique, pages: [{url, suggestedSelected, fromSitemap}]}]).
    langues   : codes de langue à garder (ex. ["fr"]) ; une page dont le chemin commence par un autre code de langue connu est écartée.
    max_pages : plafond voulu ; au-delà, les pages les moins profondes (les plus générales) passent d'abord.
    hote      : si donné, une page d'un autre hôte est écartée (les sous-domaines ne se suivent pas par défaut).
    Rend {"gardees": [url], "ecartees": [{url, raison}], "par_rubrique": {nom: {gardees, ecartees}}}.
    """
    connues = {"fr", "en", "es", "de", "it", "pt", "nl", "pl", "ru", "ja", "zh", "ar", "tr", "sv", "da", "no", "fi", "cs", "ro", "el", "hu", "ko"}
    langues = [l.lower() for l in langues] if langues else None
    gardees, ecartees, rub = [], [], {}
    vu = set()
    for r in rubriques or []:
        nom = r.get("rubrique") or "(accueil)"
        for p in r.get("pages", []):
            url = p["url"] if isinstance(p, dict) else p
            sug = p.get("suggestedSelected", True) if isinstance(p, dict) else True
            u = urlparse(url)
            chemin = u.path or "/"
            raison = None
            if url in vu:
                raison = "adresse en double"
            elif hote and u.hostname and u.hostname.lower().removeprefix("www.") != hote.lower().removeprefix("www."):
                raison = "autre sous-domaine ou autre site"
            elif not sug:
                raison = "page d'erreur reconnue par Mindsay"
            else:
                for rx, why in _BRUIT:
                    if rx.search(chemin + (("?" + u.query) if u.query else "")):
                        raison = why
                        break
            if not raison and langues:
                m = re.match(r"^/([a-z]{2})(?:[-_][a-zA-Z]{2})?(/|$)", chemin)
                if m and m.group(1).lower() in connues and m.group(1).lower() not in langues:
                    raison = "autre langue (%s)" % m.group(1).lower()
            vu.add(url)
            b = rub.setdefault(nom, {"gardees": 0, "ecartees": 0})
            if raison:
                ecartees.append({"url": url, "raison": raison})
                b["ecartees"] += 1
            else:
                gardees.append(url)
                b["gardees"] += 1
    if max_pages and len(gardees) > max_pages:
        gardees.sort(key=lambda u: (urlparse(u).path.rstrip("/").count("/"), len(u)))
        for u in gardees[max_pages:]:
            ecartees.append({"url": u, "raison": "au-delà de %d pages voulues (les plus profondes passent après)" % max_pages})
        gardees = gardees[:max_pages]
    return {"gardees": gardees, "ecartees": ecartees, "par_rubrique": rub}


def motifs_sous_arbres(ecartees, seuil=5):
    """Suggère des chemins à exclure À L'ANALYSE quand beaucoup de pages écartées partagent un préfixe (ex. /blog/*).
    C'est la seule façon d'économiser le crédit : les exclusions données après l'analyse n'économisent rien."""
    cpt = Counter()
    for e in ecartees:
        segs = [s for s in urlparse(e["url"]).path.split("/") if s]
        if len(segs) >= 2:
            cpt["/" + segs[0] + "/*"] += 1
    return [c for c, n in cpt.most_common() if n >= seuil]


# ---------------------------------------------------------------- diagnostic du texte lu
BRUIT_TEXTE = re.compile(
    r"(accepter (tous )?les cookies|tout accepter|tout refuser|param[eé]trer (les )?cookies|gestion des cookies|cookies?\b.{0,40}(consentement|accepter|refuser)|"
    r"nous utilisons des cookies|we use cookies|accept all|reject all|"
    r"abonnez[- ]vous|inscrivez[- ]vous (à|a) (notre|la) newsletter|subscribe to our newsletter|"
    r"partager (sur|cette)|share (on|this)|suivez[- ]nous|follow us|"
    r"retour (en haut|au début)|back to top|aller au contenu|skip to (main )?content|"
    r"tous droits réservés|all rights reserved|©\s?\d{4}|mentions légales|plan du site|"
    r"menu\b|se connecter|mon compte|panier\b|my account|log in|sign in)", re.I)


def diagnostiquer_pages(pages, seuil_repetition=0.6, min_pages=3):
    """Cherche ce qui pollue le texte relu.

    pages : [{"url", "title", "texte"}] (le texte brut de chaque page, tel que rendu par /passages).
    Rend {"pages": [...], "repetees": [lignes présentes sur >= 60 % des pages], "verdict": "propre"|"à nettoyer"|"à revoir"}.
    Une ligne qui revient sur la plupart des pages est presque toujours un menu, un bandeau ou un pied de page à exclure.
    """
    n = len(pages)
    lignes_par_page = []
    for p in pages:
        ls = [re.sub(r"\s+", " ", l).strip() for l in (p.get("texte") or "").splitlines()]
        lignes_par_page.append({l for l in ls if 3 <= len(l) <= 200})
    cpt = Counter(l for s in lignes_par_page for l in s)
    repetees = []
    if n >= min_pages:
        repetees = [l for l, c in cpt.most_common() if c / n >= seuil_repetition]
    res = []
    for p, ls in zip(pages, lignes_par_page):
        texte = p.get("texte") or ""
        mots = len(texte.split())
        bruit = sorted({m.group(0).lower() for m in BRUIT_TEXTE.finditer(texte)})
        part_repetee = (sum(1 for l in ls if l in repetees) / len(ls)) if ls else 0
        pb = []
        if mots < 40:
            pb.append("très court (%d mots) : page vide, bloquée ou chargée après coup (voir attendre / défilement / scénario)" % mots)
        if bruit:
            pb.append("texte parasite : " + ", ".join(bruit[:6]))
        if part_repetee > 0.3:
            pb.append("%d %% des lignes sont répétées sur la plupart des pages (menus ou pied de page)" % round(part_repetee * 100))
        res.append({"url": p.get("url"), "title": p.get("title"), "mots": mots, "problemes": pb})
    mauvaises = sum(1 for r in res if r["problemes"])
    if not res:
        verdict = "à revoir"
    elif mauvaises == 0 and not repetees:
        verdict = "propre"
    elif mauvaises / len(res) > 0.5 and any(r["mots"] < 40 for r in res):
        verdict = "à revoir"
    else:
        verdict = "à nettoyer"
    return {"pages": res, "repetees": repetees[:20], "verdict": verdict}
