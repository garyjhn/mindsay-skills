#!/usr/bin/env python3
"""Vérifie une liste d'adresses : statut HTTP, redirections, pages introuvables. Doucement : 1 requête par seconde.

    python3 scripts/controle_liens.py urls.txt                  # une adresse par ligne
    python3 scripts/controle_liens.py https://exemple.org/a https://exemple.org/b
    python3 scripts/controle_liens.py urls.txt --json           # sortie lisible par rapport.py (liste de constats)

Une requête par seconde au plus : un centre d'aide public sert de vrais visiteurs.
Le délai ne descend sous 1 seconde que pour un serveur local (127.0.0.1, localhost).
Code de sortie : 0 = rien d'anormal, 1 = au moins une page introuvable ou en erreur, 2 = mauvaise utilisation.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

LOCAL = ("127.0.0.1", "localhost", "::1")
EN_DUR = re.compile(r"(/c/[0-9a-f]{8}-[0-9a-f-]{27}/|/article-[0-9a-f]{6,})", re.I)


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def une_requete(url, timeout):
    """Rend (statut, adresse de redirection ou None, message). Essaie HEAD puis GET si le serveur refuse HEAD."""
    opener = urllib.request.build_opener(SansRedirection)
    for methode in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=methode, headers={"User-Agent": "controle-liens/1.0 (verification d'un centre d'aide)"})
        try:
            with opener.open(req, timeout=timeout) as r:
                return r.status, None, ""
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308):
                return e.code, urllib.parse.urljoin(url, e.headers.get("Location", "")), ""
            if methode == "HEAD" and e.code in (400, 403, 405, 501):
                continue
            return e.code, None, ""
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            return 0, None, str(getattr(e, "reason", e))[:80]
    return 0, None, "aucune réponse"


def verifier(url, delai, timeout, pause):
    """Suit les redirections ; une erreur 5xx est retentée une fois après une pause (les serveurs ont des ratés passagers)."""
    chaine, courant, statut, msg = [], url, 0, ""
    passager = False
    for _ in range(6):
        statut, cible, msg = une_requete(courant, timeout)
        if statut >= 500 or statut == 0:
            time.sleep(0.3 if urllib.parse.urlparse(courant).hostname in LOCAL else 3.0)
            s2, c2, m2 = une_requete(courant, timeout)
            if s2 < 500 and s2 != 0:
                statut, cible, msg, passager = s2, c2, m2, True
        if cible and statut in (301, 302, 303, 307, 308):
            chaine.append((statut, cible))
            courant = cible
            pause()
            continue
        break
    return {"url": url, "statut": statut, "final": courant, "redirections": chaine, "erreur": msg, "passager": passager}


def constat(r):
    """Transforme un résultat en constat classé (ou None si tout va bien)."""
    u = r["url"]
    if r.get("passager"):
        return {"id": "NA-05", "gravite": "detail", "titre": "Erreur passagère du serveur (la seconde tentative a répondu)", "exemples": [u]}
    if r["statut"] == 0:
        return {"id": "NA-05", "gravite": "bloquant", "titre": "Adresse qui ne répond pas (%s)" % (r["erreur"] or "erreur réseau"), "exemples": [u]}
    if r["statut"] == 404 or r["statut"] == 410:
        return {"id": "NA-05", "gravite": "bloquant", "titre": "Page introuvable (%d)" % r["statut"], "exemples": [u]}
    if r["statut"] >= 500:
        return {"id": "NA-05", "gravite": "bloquant", "titre": "Erreur du serveur (%d)" % r["statut"], "exemples": [u]}
    if r["statut"] in (401, 403):
        return {"id": "NA-05", "gravite": "important", "titre": "Accès refusé (%d) : lien inutilisable pour un visiteur" % r["statut"], "exemples": [u]}
    if r["statut"] >= 400:
        return {"id": "NA-05", "gravite": "important", "titre": "Réponse en erreur (%d)" % r["statut"], "exemples": [u]}
    if len(r["redirections"]) >= 3:
        return {"id": "NA-06", "gravite": "detail", "titre": "Chaîne de %d redirections" % len(r["redirections"]), "exemples": [u]}
    if r["redirections"]:
        return {"id": "NA-06", "gravite": "detail", "titre": "Redirection : le lien pointe vers une ancienne adresse", "exemples": ["%s → %s" % (u, r["final"])]}
    if EN_DUR.search(u):
        return {"id": "NA-04", "gravite": "detail", "titre": "Adresse interne écrite en dur (préférer le lien interne du centre)", "exemples": [u]}
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("entrees", nargs="+", help="un fichier (une adresse par ligne) ou des adresses")
    ap.add_argument("--delai", type=float, default=1.0, help="secondes entre deux requêtes (1 au minimum, sauf serveur local)")
    ap.add_argument("--timeout", type=float, default=15.0)
    ap.add_argument("--json", action="store_true", help="rend les constats en JSON (à passer à rapport.py)")
    a = ap.parse_args()

    urls = []
    for e in a.entrees:
        if re.match(r"^https?://", e):
            urls.append(e)
        else:
            try:
                with open(e, encoding="utf-8") as f:
                    urls += [l.strip() for l in f if l.strip() and not l.startswith("#")]
            except OSError:
                sys.stderr.write("Fichier introuvable : %s. Donner un fichier d'adresses (une par ligne) ou des adresses https://…\n" % e)
                sys.exit(2)
    urls = list(dict.fromkeys(urls))
    if not urls:
        sys.stderr.write("Aucune adresse à vérifier.\n")
        sys.exit(2)
    local = all(urllib.parse.urlparse(u).hostname in LOCAL for u in urls)
    delai = a.delai
    if delai < 1.0 and not local:
        sys.stderr.write("Délai relevé à 1 seconde : un centre public ne doit pas recevoir plus d'une requête par seconde.\n")
        delai = 1.0
    if len(urls) > 150:
        sys.stderr.write("%d adresses : prévoir %d minutes. Vérifier par lots de 100 au plus.\n" % (len(urls), len(urls) // 60 + 1))
    dernier = [0.0]

    def pause():
        reste = delai - (time.time() - dernier[0])
        if reste > 0:
            time.sleep(reste)
        dernier[0] = time.time()

    resultats = []
    for u in urls:
        pause()
        resultats.append(verifier(u, delai, a.timeout, pause))
    constats = [c for c in (constat(r) for r in resultats) if c]
    mauvais = any(c["gravite"] == "bloquant" for c in constats)
    if a.json:
        print(json.dumps({"page": "liens", "constats": [dict(c, compte=1) for c in constats], "mesures": {"adresses": len(urls), "ok": len(urls) - len(constats)}}, ensure_ascii=False, indent=1))
    else:
        for r in resultats:
            print("%3s  %s%s" % (r["statut"] or "ERR", r["url"], ("  → " + r["final"]) if r["redirections"] else ""))
        print("\n%d adresse(s), %d sans problème, %d à regarder." % (len(urls), len(urls) - len(constats), len(constats)))
        for c in constats:
            print("  [%s] %s : %s" % (c["gravite"], c["titre"], c["exemples"][0]))
    sys.exit(1 if mauvais else 0)


if __name__ == "__main__":
    main()
