#!/usr/bin/env python3
"""Monter une source externe Mindsay (un site web lu page par page) : analyser, trier, créer, régler, synchroniser, contrôler.

    python3 scripts/source_externe.py analyser <site> [--base ID] [--exclure /blog/* ...] [--garder /aide/* ...] [--sous-domaines] [--dry-run]
    python3 scripts/source_externe.py suivre <analyse>                  # attend la fin de l'analyse et résume
    python3 scripts/source_externe.py trier <analyse> [--langues fr] [--max 150] [--sortie plan.json]
    python3 scripts/source_externe.py creer plan.json --base ID --nom "Nom" [--frequence WEEKLY] [--dry-run]
    python3 scripts/source_externe.py etat <source>
    python3 scripts/source_externe.py reglages <source> [--selecteur "#cookies" ...] [--scenario fichier.json] [--attente 5] [--dry-run]
    python3 scripts/source_externe.py synchroniser <source> [--portee ALL|FAILED] [--attendre]
    python3 scripts/source_externe.py auditer <source> [--echantillon 8]   # lit le texte de quelques pages et dit s'il est propre
    python3 scripts/source_externe.py diffuser <source> --bots           # ajoute les Bots aux pages, APRÈS le contrôle

Le profil de la clé se choisit comme pour mindsay-api : MINDSAY_PROFILE=$HOME/.claude/mindsay/<profil>.env.
Écrire sur la passerelle de production (app.mindsay.io) demande --production-ok : à n'ajouter qu'après l'accord de la personne.
Une analyse et chaque page lue sont FACTURÉES (crédits du moteur de lecture) : toujours un --dry-run d'abord, jamais d'analyse « pour voir ».
Bibliothèque standard seulement, Python 3.9 ou plus.
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import regles  # noqa: E402

KB = None  # le client mindsay-api, chargé à la demande (les tests y mettent un faux)


def dire(*a):
    print(*a, flush=True)


def mourir(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def charger_kb():
    global KB
    if KB is not None:
        return KB
    for c in (os.environ.get("MINDSAY_API_DIR"), os.path.join(HERE, "..", "..", "mindsay-api", "scripts"),
              os.path.join(os.path.expanduser("~"), ".claude", "skills", "mindsay-api", "scripts")):
        if c and os.path.isfile(os.path.join(c, "kb.py")):
            sys.path.insert(0, os.path.normpath(c))
            import kb  # noqa: E402
            KB = kb
            return KB
    mourir("Le skill mindsay-api est introuvable à côté de celui-ci.\nInstaller le plugin « mindsay » (il contient mindsay-api), puis : python3 scripts/preflight.py")


def appeler(methode, chemin, corps=None):
    kb = charger_kb()
    return kb.call(methode, chemin, corps)


def ecrire_ok(args):
    """Refuse d'écrire sur la production sans accord."""
    gw = getattr(charger_kb(), "GATEWAY", "")
    if "app.mindsay.io" in gw and not args.production_ok:
        mourir("Écriture refusée : la passerelle (%s) est la PRODUCTION.\n"
               "Annoncer à la personne « Écrit en PRODUCTION : <organisation> », obtenir son accord, puis relancer avec --production-ok." % gw)


def exiger(statut, corps, quoi, attendus=(200, 201, 204)):
    if statut in attendus:
        return corps
    code = corps.get("code") or corps.get("errorCode") if isinstance(corps, dict) else None
    aide = {
        403: "La clé n'a pas le droit de gérer les sources externes (portée « content_write » ou administrateur de la base).",
        404: "Introuvable : vérifier l'identifiant, et que la clé est bien celle de la bonne organisation.",
        409: "Refusé car la source est occupée (création, analyse ou synchronisation en cours) ou existe déjà : relire son état, attendre, réessayer.",
        422: "Plafond de pages de l'organisation dépassé : choisir moins de pages (le message donne les chiffres).",
    }.get(statut, "")
    mourir("%s : HTTP %s %s %s\n%s" % (quoi, statut, code or "", json.dumps(corps, ensure_ascii=False)[:500] if corps else "", aide), 1)


def lire_json(chemin, quoi):
    if not os.path.isfile(chemin):
        mourir("%s introuvable : %s" % (quoi, chemin))
    try:
        with open(chemin, encoding="utf-8") as fh:
            return json.load(fh)
    except ValueError as e:
        mourir("%s n'est pas du JSON valide (%s)" % (quoi, e))


def texte_fichier(chemin, quoi):
    if not os.path.isfile(chemin):
        mourir("%s introuvable : %s" % (quoi, chemin))
    return open(chemin, encoding="utf-8").read().strip()


# ------------------------------------------------------------------ commandes
def cmd_analyser(a):
    corps = {"url": a.site, "includeSubdomains": bool(a.sous_domaines), "ignoreQueryUrls": not a.garder_points_interrogation}
    if a.base:
        corps["baseId"] = a.base
    if a.exclure:
        corps["excludePatterns"] = a.exclure
    if a.garder:
        corps["includePatterns"] = a.garder
    ok, pb = regles.valider_chemins(a.exclure, a.garder)
    if not ok:
        mourir("Chemins refusés :\n- " + "\n- ".join(pb))
    if a.selecteur is not None:
        ok, pb, av = regles.valider_selecteurs(a.selecteur)
        if not ok:
            mourir("Sélecteurs refusés :\n- " + "\n- ".join(pb))
        for w in av:
            dire("ATTENTION", w)
        corps["excludeSelectors"] = a.selecteur
    if a.scenario:
        t = texte_fichier(a.scenario, "Le scénario")
        ok, pb = regles.valider_scenario(t)
        if not ok:
            mourir("Scénario refusé :\n- " + "\n- ".join(pb))
        corps["jsScenario"] = json.dumps(json.loads(t), ensure_ascii=False, separators=(",", ":"))
    if a.attente is not None:
        if not 0 <= a.attente <= 25:
            mourir("--attente : de 0 à 25 secondes.")
        corps["renderingWaitSeconds"] = a.attente
    if a.attendre_element:
        corps["waitForSelector"] = a.attendre_element
    if a.defilement:
        corps["autoScroll"] = True
    if a.dry_run:
        dire("ESSAI (rien n'est lancé, rien n'est facturé). Corps qui serait envoyé à POST /core/external-sources/discoveries :")
        dire(json.dumps(corps, ensure_ascii=False, indent=2))
        dire("Rappel : un hôte = un site (sous-domaines non suivis) ; les chemins exclus ne se posent QU'ICI pour économiser la lecture.")
        return 0
    ecrire_ok(a)
    s, r = appeler("POST", "/core/external-sources/discoveries", corps)
    r = exiger(s, r, "Lancement de l'analyse")
    dire("Analyse lancée : %s (adresse retenue : %s)" % (r.get("id"), r.get("url")))
    if r.get("enteredUrl") and r.get("enteredUrl") != r.get("url"):
        dire("ATTENTION : adresse saisie %s, adresse analysée %s (%s)." % (r["enteredUrl"], r["url"], r.get("urlChangeReason")))
    dire("Suite : python3 scripts/source_externe.py suivre %s" % r.get("id"))
    return 0


def resume_analyse(d):
    lignes = ["Analyse %s : %s" % (d.get("id"), d.get("status")),
              "  site : %s | pages trouvées : %s | doublons fusionnés : %s | adresses à « ? » mises de côté : %s" % (
                  d.get("url"), d.get("pagesFound"), d.get("duplicatesMerged"), d.get("ignoredQueryUrls")),
              "  plan du site (sitemap) trouvé : %s | sous-domaines suivis : %s | plafond de l'organisation : %s pages" % (
                  d.get("sitemapFound"), d.get("includeSubdomains"), d.get("pageLimit"))]
    if d.get("exceedsPageLimit"):
        lignes.append("  ⚠ le site dépasse le plafond de l'organisation : choisir moins de pages (ou exclure des chemins et relancer).")
    if d.get("engineLimitReached"):
        lignes.append("  ⚠ le moteur s'est arrêté à sa limite (5 000 pages) : le site en compte peut-être davantage.")
    if d.get("crawlIncomplete"):
        lignes.append("  ⚠ analyse incomplète (%s) : relancer repart de zéro avec le même budget ; réduire le périmètre (chemins) plutôt que relancer." % d.get("incompleteReason"))
    if d.get("errorCode"):
        lignes.append("  échec : %s" % d["errorCode"])
    return "\n".join(lignes)


def cmd_suivre(a):
    debut = time.time()
    while True:
        s, d = appeler("GET", "/core/external-sources/discoveries/%s" % a.analyse)
        d = exiger(s, d, "Lecture de l'analyse")
        if d.get("status") != "RUNNING" or not a.attendre_max or time.time() - debut > a.attendre_max:
            break
        dire("  en cours… %s pages trouvées" % d.get("pagesFound"))
        time.sleep(a.pause)
    dire(resume_analyse(d))
    if d.get("status") == "READY":
        dire("Suite : python3 scripts/source_externe.py trier %s --langues <fr> --max <N>" % a.analyse)
        dire("Une analyse prête expire au bout de 24 h (expiresAt : %s)." % d.get("expiresAt"))
    return 0 if d.get("status") in ("READY", "CONSUMED") else 1


def cmd_trier(a):
    s, d = appeler("GET", "/core/external-sources/discoveries/%s" % a.analyse)
    d = exiger(s, d, "Lecture de l'analyse")
    if d.get("status") != "READY":
        mourir("L'analyse n'est pas prête (état : %s). Lancer « suivre » d'abord." % d.get("status"), 1)
    hote = None
    if not d.get("includeSubdomains"):
        from urllib.parse import urlparse
        hote = urlparse(d.get("url") or "").hostname
    t = regles.trier_pages(d.get("rubriques") or [], langues=a.langues, max_pages=a.max, hote=hote)
    dire("Pages trouvées : %d | gardées : %d | écartées : %d" % (len(t["gardees"]) + len(t["ecartees"]), len(t["gardees"]), len(t["ecartees"])))
    dire("\nPar rubrique (premier segment de l'adresse) :")
    for nom, c in sorted(t["par_rubrique"].items(), key=lambda kv: -(kv[1]["gardees"] + kv[1]["ecartees"])):
        dire("  %-28s gardées %4d | écartées %4d" % (nom[:28], c["gardees"], c["ecartees"]))
    raisons = {}
    for e in t["ecartees"]:
        raisons[e["raison"]] = raisons.get(e["raison"], 0) + 1
    dire("\nPourquoi écartées :")
    for r, n in sorted(raisons.items(), key=lambda kv: -kv[1]):
        dire("  %4d  %s" % (n, r))
    motifs = regles.motifs_sous_arbres(t["ecartees"])
    if motifs:
        dire("\nSi vous relancez l'analyse, ces chemins économisent la lecture (à poser à l'analyse seulement) : " + ", ".join(motifs))
    pl = d.get("pageLimit")
    if pl and len(t["gardees"]) > pl:
        dire("⚠ %d pages gardées pour un plafond de %d : en choisir moins (--max %d)." % (len(t["gardees"]), pl, pl))
    plan = {"analyse": a.analyse, "site": d.get("url"), "selectedUrls": t["gardees"], "ecartees": t["ecartees"]}
    if a.sortie:
        with open(a.sortie, "w", encoding="utf-8") as fh:
            json.dump(plan, fh, ensure_ascii=False, indent=1)
        dire("\nPlan écrit : %s. Le relire (retirer ou ajouter des pages à la main) avant « creer »." % a.sortie)
    return 0


def cmd_creer(a):
    plan = lire_json(a.plan, "Le plan")
    urls = plan.get("selectedUrls") or []
    if not urls:
        mourir("Le plan ne garde aucune page : rien à créer.")
    if len(a.nom) > 100:
        mourir("Le nom de la source fait plus de 100 caractères.")
    canaux = a.canaux or ["INTERNAL_AGENTS"]
    for c in canaux:
        if c not in ("INTERNAL_AGENTS", "EXTERNAL_CONNECTORS"):
            mourir("Canal inconnu : %s (INTERNAL_AGENTS ou EXTERNAL_CONNECTORS)." % c)
    corps = {"discoveryId": plan.get("analyse"), "baseId": a.base, "name": a.nom, "frequency": a.frequence, "defaultChannels": canaux, "selectedUrls": urls}
    if a.dry_run:
        dire("ESSAI : %d pages seraient créées dans la base %s, fréquence %s, canaux %s (les Bots restent éteints tant qu'ils ne sont pas demandés)." % (len(urls), a.base, a.frequence, canaux))
        return 0
    ecrire_ok(a)
    s, r = appeler("POST", "/core/external-sources", corps)
    r = exiger(s, r, "Création de la source")
    dire("Source créée : %s (%s). Ses pages arrivent en arrière-plan (état CREATING puis READY)." % (r.get("id"), r.get("name")))
    dire("Suite : python3 scripts/source_externe.py etat %s   puis   synchroniser %s --attendre" % (r.get("id"), r.get("id")))
    return 0


def cmd_etat(a):
    s, r = appeler("GET", "/core/external-sources/%s" % a.source)
    r = exiger(s, r, "Lecture de la source")
    p = r.get("pages") or {}
    dire("Source %s « %s » : %s" % (r.get("id"), r.get("name"), r.get("rootUrl")))
    dire("  création : %s | pages gardées : %s | sous-domaines : %s | fréquence : %s | canaux par défaut : %s" % (
        r.get("creationStatus"), r.get("pageCount"), r.get("includeSubdomains"), r.get("frequency"), r.get("defaultChannels")))
    dire("  pages : à jour %s, en attente %s, en échec %s, annulées %s, retirées %s" % (p.get("upToDate"), p.get("pending"), p.get("failed"), p.get("cancelled"), p.get("excluded")))
    dire("  sélecteurs exclus : %s | attente : %s s | élément attendu : %s | défilement : %s | scénario : %s | « ? » ignorés : %s" % (
        r.get("excludeSelectors"), r.get("renderingWaitSeconds"), r.get("waitForSelector"), r.get("autoScroll"), "oui" if r.get("jsScenario") else "non", r.get("ignoreQueryUrls")))
    dire("  synchro en cours : %s | analyse en cours : %s | dernière synchro : %s" % (r.get("syncRunning"), r.get("discoveryRunning"), r.get("lastSyncedAt")))
    return 0


def cmd_reglages(a):
    corps = {}
    if a.selecteur is not None:
        ok, pb, av = regles.valider_selecteurs(a.selecteur)
        if not ok:
            mourir("Sélecteurs refusés :\n- " + "\n- ".join(pb))
        for w in av:
            dire("ATTENTION", w)
        if a.selecteur and not {"nav", "aside", ".cookie-banner"} <= set(a.selecteur):
            dire("ATTENTION : cette liste REMPLACE la liste de base du moteur (nav, aside, .cookie-banner) et les anciens sélecteurs. Les redonner ici si on les veut encore.")
        corps["excludeSelectors"] = a.selecteur
    if a.scenario is not None:
        if a.scenario == "aucun":
            corps["jsScenario"] = None
        else:
            t = texte_fichier(a.scenario, "Le scénario")
            ok, pb = regles.valider_scenario(t)
            if not ok:
                mourir("Scénario refusé :\n- " + "\n- ".join(pb))
            corps["jsScenario"] = json.dumps(json.loads(t), ensure_ascii=False, separators=(",", ":"))
    if a.attente is not None:
        if not 0 <= a.attente <= 25:
            mourir("--attente : de 0 à 25 secondes.")
        corps["renderingWaitSeconds"] = a.attente
    if a.attendre_element is not None:
        corps["waitForSelector"] = a.attendre_element or None
    if a.defilement is not None:
        corps["autoScroll"] = a.defilement == "oui"
    if a.frequence:
        corps["frequency"] = a.frequence
    if not corps:
        mourir("Rien à régler : donner au moins un réglage (--selecteur, --scenario, --attente, --attendre-element, --defilement, --frequence).")
    if a.dry_run:
        dire("ESSAI : PATCH /core/external-sources/%s avec :" % a.source)
        dire(json.dumps(corps, ensure_ascii=False, indent=2))
        return 0
    ecrire_ok(a)
    s, r = appeler("PATCH", "/core/external-sources/%s" % a.source, corps)
    exiger(s, r, "Réglage de la source")
    dire("Réglages enregistrés. Ils ne s'appliquent qu'à la PROCHAINE synchronisation : lancer « synchroniser %s --attendre », puis « auditer »." % a.source)
    return 0


def cmd_synchroniser(a):
    ecrire_ok(a)
    s, r = appeler("POST", "/core/external-sources/%s/sync" % a.source, {"scope": a.portee})
    exiger(s, r, "Synchronisation")
    dire("Synchronisation lancée (portée %s). Chaque page lue est facturée." % a.portee)
    if a.attendre:
        debut, calmes = time.time(), 0
        while time.time() - debut < a.attendre_max:
            time.sleep(a.pause)
            s, st = appeler("GET", "/core/external-sources/%s/sync-status" % a.source)
            st = exiger(s, st, "Suivi de la synchronisation")
            p = st.get("pages") or {}
            dire("  à jour %s | en attente %s | en échec %s" % (p.get("upToDate"), p.get("pending"), p.get("failed")))
            calmes = calmes + 1 if not p.get("pending") else 0
            if calmes >= 2:  # deux lectures de suite sans page en attente : fini
                break
        else:
            dire("Toujours en cours après %d s : relire plus tard avec « etat »." % a.attendre_max)
    return 0


def toutes_les_pages(source, exclues=False):
    out, page = [], 0
    while True:
        s, r = appeler("GET", "/core/external-sources/%s/pages?size=100&page=%d&excluded=%s" % (source, page, "true" if exclues else "false"))
        r = exiger(s, r, "Liste des pages")
        out.extend(r.get("content", []))
        page += 1
        if page >= r.get("totalPages", 1):
            return out


def echantillon(pages, n):
    """n pages réparties dans la liste (début, milieu, fin), pas les n premières."""
    pages = [p for p in pages if p.get("lastSyncedAt")]
    if len(pages) <= n:
        return pages
    pas = len(pages) / n
    return [pages[int(i * pas)] for i in range(n)]


def cmd_auditer(a):
    pages = toutes_les_pages(a.source)
    lues = [p for p in pages if p.get("lastSyncedAt")]
    dire("Pages gardées : %d | déjà lues : %d | en échec : %d" % (len(pages), len(lues), sum(1 for p in pages if p.get("syncState") == "FAILED")))
    if not lues:
        mourir("Aucune page n'a encore été lue : lancer « synchroniser %s --attendre » d'abord." % a.source, 1)
    textes = []
    for p in echantillon(pages, a.echantillon):
        s, r = appeler("GET", "/core/external-pages/%s/passages" % p["id"])
        if s != 200:
            dire("  (page %s : passages illisibles, HTTP %s)" % (p["id"], s))
            continue
        texte = "\n".join(x.get("text", "") for x in r.get("passages", []))
        textes.append({"url": p.get("url"), "title": p.get("title"), "texte": texte})
    d = regles.diagnostiquer_pages(textes)
    dire("\nVerdict : %s (sur %d pages lues)" % (d["verdict"].upper(), len(textes)))
    for r in d["pages"]:
        dire("  %s %s (%d mots)%s" % ("✗" if r["problemes"] else "✓", (r["title"] or r["url"] or "")[:60], r["mots"], "".join("\n      - " + x for x in r["problemes"])))
    if d["repetees"]:
        dire("\nLignes qui reviennent sur la plupart des pages (menus, bandeaux, pied de page) :")
        for l in d["repetees"][:10]:
            dire("  « %s »" % l[:100])
        dire("→ trouver l'élément qui porte ce texte dans la page (outils du navigateur) et l'ajouter : reglages %s --selecteur \"<sélecteur>\" ; puis synchroniser et auditer à nouveau." % a.source)
    if d["verdict"] != "propre":
        dire("Ne pas diffuser aux Bots tant que le verdict n'est pas « propre ».")
    return 0 if d["verdict"] == "propre" else 1


def cmd_diffuser(a):
    ecrire_ok(a)
    if not a.bots:
        mourir("Rien à faire : ajouter --bots pour donner les pages aux Bots (connecteurs externes).")
    ids = [p["id"] for p in toutes_les_pages(a.source)]
    if not ids:
        mourir("Aucune page dans la source.", 1)
    for i in range(0, len(ids), 500):
        s, r = appeler("POST", "/core/external-sources/%s/pages/bulk" % a.source,
                       {"pageIds": ids[i:i + 500], "action": "SET_CHANNELS", "channels": ["INTERNAL_AGENTS", "EXTERNAL_CONNECTORS"]})
        exiger(s, r, "Changement des canaux")
    dire("%d pages sont maintenant servies à l'Espace agents ET aux Bots." % len(ids))
    return 0


def parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = p.add_subparsers(dest="cmd", required=True)

    def ajoute(nom, fn, *args):
        q = sp.add_parser(nom)
        q.set_defaults(fn=fn)
        q.add_argument("--production-ok", action="store_true", help="la personne a validé l'écriture sur la production")
        return q

    q = ajoute("analyser", cmd_analyser)
    q.add_argument("site")
    q.add_argument("--base")
    q.add_argument("--sous-domaines", action="store_true", help="suivre aussi les sous-domaines (non par défaut : un hôte, un site)")
    q.add_argument("--exclure", nargs="*", help="chemins que l'analyse ne rapporte pas (ex. /blog/* /cgu) : posés ICI pour économiser la lecture")
    q.add_argument("--garder", nargs="*", help="seuls chemins rapportés (à la place de --exclure, jamais les deux)")
    q.add_argument("--garder-points-interrogation", action="store_true", help="garder les adresses à « ? » (ignorées par défaut)")
    q.add_argument("--selecteur", nargs="*", help="sélecteurs CSS à exclure du texte, un par élément")
    q.add_argument("--scenario", help="fichier JSON d'actions (click, wait, scroll…)")
    q.add_argument("--attente", type=int, help="secondes d'attente avant lecture (0 à 25)")
    q.add_argument("--attendre-element")
    q.add_argument("--defilement", action="store_true")
    q.add_argument("--dry-run", action="store_true")

    q = ajoute("suivre", cmd_suivre)
    q.add_argument("analyse")
    q.add_argument("--attendre-max", type=int, default=600, help="secondes d'attente au plus (0 = une seule lecture)")
    q.add_argument("--pause", type=int, default=10)

    q = ajoute("trier", cmd_trier)
    q.add_argument("analyse")
    q.add_argument("--langues", nargs="*", help="langues à garder, ex. fr")
    q.add_argument("--max", type=int, help="nombre de pages voulu au plus")
    q.add_argument("--sortie", help="écrire le plan (JSON) ici")

    q = ajoute("creer", cmd_creer)
    q.add_argument("plan")
    q.add_argument("--base", required=True)
    q.add_argument("--nom", required=True)
    q.add_argument("--frequence", default="WEEKLY", choices=["MANUAL", "HOURLY", "DAILY", "WEEKLY", "MONTHLY", "QUARTERLY"])
    q.add_argument("--canaux", nargs="*", help="par défaut INTERNAL_AGENTS seulement : les Bots viennent après le contrôle")
    q.add_argument("--dry-run", action="store_true")

    q = ajoute("etat", cmd_etat)
    q.add_argument("source")

    q = ajoute("reglages", cmd_reglages)
    q.add_argument("source")
    q.add_argument("--selecteur", nargs="*", help="REMPLACE la liste des sélecteurs exclus (la liste vide les retire tous)")
    q.add_argument("--scenario", help="fichier JSON d'actions, ou « aucun » pour l'enlever")
    q.add_argument("--attente", type=int)
    q.add_argument("--attendre-element")
    q.add_argument("--defilement", choices=["oui", "non"])
    q.add_argument("--frequence", choices=["MANUAL", "HOURLY", "DAILY", "WEEKLY", "MONTHLY", "QUARTERLY"])
    q.add_argument("--dry-run", action="store_true")

    q = ajoute("synchroniser", cmd_synchroniser)
    q.add_argument("source")
    q.add_argument("--portee", default="ALL", choices=["ALL", "FAILED"])
    q.add_argument("--attendre", action="store_true")
    q.add_argument("--attendre-max", type=int, default=900)
    q.add_argument("--pause", type=int, default=15)

    q = ajoute("auditer", cmd_auditer)
    q.add_argument("source")
    q.add_argument("--echantillon", type=int, default=8)

    q = ajoute("diffuser", cmd_diffuser)
    q.add_argument("source")
    q.add_argument("--bots", action="store_true")
    return p


def main(argv=None):
    a = parser().parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
