#!/usr/bin/env python3
"""Retrouver une information partout dans la base, puis la remplacer en brouillon.

  python3 rollout.py search <copie> --valeur "30 jours" --out plan.json    toutes les écritures : 30 jours, trente jours, 30-day…
  python3 rollout.py review plan.json                                      vérifie le plan rempli et montre avant / après
  python3 rollout.py apply plan.json --base <id> [--oui]                   écrit les brouillons, après accord
  python3 rollout.py recheck plan.json --base <id>                         relit les articles et cherche l'ancienne valeur

La copie vient de : mindsay.py --base <id> export --out <dossier>.
Seuls apply et recheck appellent Mindsay. Rien n'est jamais publié par ce script.
"""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path

VOISIN = Path(__file__).resolve().parents[2] / "mindsay-knowledge-base" / "scripts"
sys.path.insert(0, str(VOISIN))
try:
    from corpus import Corpus, Erreur, sans_accent, texte_nu, uniforme
except ImportError:
    sys.exit(f"Le skill mindsay-knowledge-base manque à côté de celui-ci ({VOISIN}). Installez tous les skills Mindsay.")

CLASSES = ("changer", "garder", "sans rapport")
UN = "zero un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf".split()
DIZ = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante", 8: "quatre-vingt"}
ONE = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TEN = {2: "twenty", 3: "thirty", 4: "forty", 5: "fifty", 6: "sixty", 7: "seventy", 8: "eighty", 9: "ninety"}
UNITES = [("heures?", "h", "hours?", "hrs?"), ("jours?", "j", "days?"), ("semaines?", "weeks?"), ("mois", "months?"), ("ans?", "annees?", "years?"), ("minutes?", "min"),
          ("€", "euros?", "eur"), (r"\$", "dollars?", "usd"), ("£", "livres?(?: sterling)?", "pounds?", "gbp"), ("chf", "francs? suisses?", "swiss francs?"), ("%", "pour cent", "percent")]
DEVISES = ("€", r"\$", "£", "chf")
ADRESSE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|(?:https?://)?(?:[\w-]+\.)+[a-z]{2,}(?:/\S*)?")


def lettres(n):
    """Un nombre de 0 à 99 en français et en anglais."""
    if n < 20: return [UN[n], ONE[n]]
    if n > 99: return []
    d, u = divmod(n, 10); base, reste = (d - 1, u + 10) if d in (7, 9) else (d, u)
    fr = DIZ[base] + ("" if not reste else "-et-" + UN[reste] if reste in (1, 11) and base != 8 else "-" + UN[reste])
    if n == 80: fr = "quatre-vingts?"
    return [fr, TEN[d] + ("-" + ONE[u] if u else "")]


def est_adresse(valeur): return bool(ADRESSE.fullmatch(sans_accent(uniforme(valeur)).lower().strip()))


def motif(valeur):
    """Un motif qui reconnaît les écritures courantes d'une valeur, sur un texte sans accent en minuscules."""
    t = sans_accent(uniforme(valeur)).lower().strip()
    if est_adresse(valeur):                             # le site exemple.fr n'est ni contact@exemple.fr ni aide.exemple.fr
        if "@" in t: return rf"(?<![\w.+-]){re.escape(t)}(?![\w-]|\.\w)"
        t = re.sub(r"^(https?://)?(www\.)?", "", t).rstrip("/")
        return rf"(?<![\w.@-])(?:https?://)?(?:www\.)?{re.escape(t)}(?![\w-]|\.\w)"
    m = re.fullmatch(r"(?:de |from )?(\d{1,2}\s?(?:h|:)\s?(?:\d{2})?)\s?(?:-|a|to)\s?(\d{1,2}\s?(?:h|:)\s?(?:\d{2})?)", t)
    if m: return motif(m[1]) + r"\s?(?:-|—|a|et|to|and)\s?" + motif(m[2])      # une plage d'horaires
    m = re.fullmatch(r"(\d{1,2})\s?(?:h|:)\s?(\d{2})?", t)
    if m and not (m[2] is None and int(m[1]) >= 24):    # « 24h » est une durée, « 18h » une heure
        h, mn = int(m[1]), m[2]
        if mn and mn != "00": return rf"(?<![\d:])0?{h}\s?(?:h|:)\s?{mn}(?!\d)"
        noms = "|".join(x.replace("-", r"[\s-]") for x in lettres(h))
        return rf"(?:(?<![\d:])0?{h}\s?(?:h(?:\s?00)?(?!\s?\d)|:00|heures?|hours?)(?!\w)|(?<!\w)(?:{noms})\s(?:heures?|hours?)(?!\w))"
    chiffres = re.sub(r"[ .\-]", "", t)
    fr = re.fullmatch(r"(?:(?:\+|00)33(?:\(0\))?|0)([1-9]\d{8})", chiffres)
    if fr or re.fullmatch(r"\+?\d{8,}", chiffres):      # un numéro de téléphone, avec ou sans séparateurs ni indicatif
        debut = r"(?:(?:\+|00)33[ .\-]?(?:\(0\)[ .\-]?)?|0[ .\-]?)" if fr else ""
        return r"(?<![\d+])" + debut + r"[ .\-]?".join(re.escape(c) for c in (fr[1] if fr else chiffres)) + r"(?!\d)"
    m = re.fullmatch(r"([€$£]|chf)?\s*(\d[\d ]*)([.,]\d+)?[\s-]*(.*)", t)
    if not m: return r"(?<!\w)" + re.sub(r"\\?[ \-]+", r"[\\s-]+", re.escape(t)) + r"(?!\w)"
    ent, dec = m[2].replace(" ", ""), (m[3] or "")[1:].rstrip("0"); unite = (m[1] or "") + m[4].strip()
    num = r"[ .,]?".join(filter(None, [ent[:len(ent) % 3]] + [ent[i:i + 3] for i in range(len(ent) % 3, len(ent), 3)])) if len(ent) > 3 else ent
    num = rf"(?<![\d.,]){num}" + (rf"[.,]{dec}0*(?!\d)" if dec else r"(?:[.,]0+)?(?![.,]?\d)")
    noms = [] if dec else [x.replace("-", r"[\s-]") for x in lettres(int(ent))] if len(ent) < 3 else []
    if not unite: return rf"(?:{num}|(?<!\w)(?:{'|'.join(noms)})(?!\w))" if noms else num
    groupe = next((g for g in UNITES if any(re.fullmatch(x, unite) for x in g)), None)
    u = "|".join(groupe) if groupe else re.escape(unite)
    nb = rf"(?:{num}|(?<!\w)(?:{'|'.join(noms)})(?!\w))" if noms else num
    fin = rf"(?:\(\w+\)\s?)?(?:{u})(?!\w)"
    devise = groupe and groupe[0] in DEVISES
    # « 4,90 € », « 4€90 » et « €4.90 » ; « 30 jours », « trente (30) jours », « 30-day »
    return "(?:" + rf"{nb}[\s-]?{fin}" + (rf"|(?:{u})\s?{num}" + (rf"|(?<!\d){ent}\s?(?:{u})\s?{dec}0*(?!\d)" if dec else "") if devise else "") + ")"


def plat(ligne): return sans_accent(texte_nu(ligne)).lower()


def brut(ligne): return sans_accent(uniforme(ligne)).lower()


def lignes_d_un_article(v):
    """Titre, description, puis chaque ligne du texte. Les blocs bruts et les images ne se lisent pas."""
    yield "titre", v["titre"]
    if v["description"]: yield "description", v["description"]
    for n, l in enumerate(v["lignes"], 1): yield n, l


def chercher(versions, valeurs, contexte=None):
    motifs = [(v, re.compile(motif(v)), brut if est_adresse(v) else plat) for v in valeurs]     # une adresse se cherche aussi derrière un lien
    ctx = [sans_accent(c).lower() for c in contexte or []]
    for v in versions:
        entier = plat(v["titre"] + " " + (v["description"] or "") + " " + v["md"])
        for ou, l in lignes_d_un_article(v):
            vus = [(nom, m.group(0).strip()) for nom, r, lire in motifs for m in r.finditer(lire(l))]
            if vus:
                yield v, ou, l, sorted({e for _, e in vus}), (any(c in entier for c in ctx) if ctx else None)


def formes_courtes(versions, valeurs):
    """« Offre Éco Plus » s'écrit parfois « l'offre Éco » : les morceaux du nom présents ailleurs que dans le nom complet."""
    for valeur in valeurs:
        mots = uniforme(valeur).split()
        if len(mots) < 3 or re.search(r"\d", valeur) or est_adresse(valeur): continue
        complet = re.compile(motif(valeur))
        for court in (" ".join(mots[:-1]), " ".join(mots[1:])):
            r = re.compile(motif(court)); n = sum(len(r.findall(complet.sub(" ", plat(l)))) for v in versions for _, l in lignes_d_un_article(v))
            if n: yield court, n


def porte(valeurs, ligne):
    """La ligne contient-elle encore une des anciennes valeurs ?"""
    return any(re.search(motif(v), (brut if est_adresse(v) else plat)(ligne)) for v in valeurs)


def cmd_search(a):
    c = Corpus(a.copie); trouves = list(chercher(c.versions, a.valeur, a.contexte))
    en_attente = {(v["id"], v["langue"]) for v in c.versions if v["version"] == "brouillon"} & {(v["id"], v["langue"]) for v in c.versions if v["version"] == "publiee"}
    plan = {"base": c.index["base"], "copie_du": c.index["date"], "anciennes_valeurs": a.valeur, "nouvelle_valeur": a.nouvelle, "passages": [
        {"n": i, "article": v["id"], "titre": v["titre"], "langue": v["langue"], "langue_source": v["langue_source"], "version": v["version"],
         "brouillon_en_attente": (v["id"], v["langue"]) in en_attente, "section": v["section"], "ou": ou, "ecrit": ecrits, "parle_du_sujet": sujet,
         "avant": l, "classe": "", "apres": ""} for i, (v, ou, l, ecrits, sujet) in enumerate(trouves, 1)]}
    Path(a.out).write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len({v['id'] for v in c.versions})} articles lus, {len(trouves)} passages dans {len({t[0]['id'] for t in trouves})} articles.")
    formes = sorted({e for t in trouves for e in t[3]})
    if formes: print("Écritures trouvées : " + ", ".join(formes))
    for court, n in formes_courtes(c.versions, a.valeur): print(f"« {court} » apparaît aussi {n} fois sans le nom complet : relancez avec --valeur \"{court}\" si c'est la même chose.")
    for p in plan["passages"]:
        marque = " [brouillon en attente]" if p["brouillon_en_attente"] else ""
        hors = "  (l'article ne parle pas du sujet)" if p["parle_du_sujet"] is False else ""
        print(f"\n[{p['n']}] « {p['titre']} » ({p['langue']}, {p['version']}, {p['ou'] if isinstance(p['ou'], str) else 'l. ' + str(p['ou'])}){marque}{hors}\n    {p['avant'].strip()[:260]}")
    images = sum(1 for v in c.versions for l in v["lignes"] if re.search(r"!\[", l)); bruts = sum(v["md"].count(":::brut") for v in c.versions)
    print(f"\nÉcrit dans {a.out}. Non lus : le texte des images ({images}) et des blocs bruts ({bruts}).")
    if not trouves: print("Aucun passage : la valeur s'écrit peut-être autrement. Ajoutez une autre --valeur.")


def charger(f):
    try: return json.loads(Path(f).read_text(encoding="utf-8"))
    except FileNotFoundError: raise Erreur(f"Fichier introuvable : {f}")
    except json.JSONDecodeError as e: raise Erreur(f"{f} n'est pas un JSON valide (ligne {e.lineno}) : {e.msg}")


def controler(plan):
    err = []
    for p in plan["passages"]:
        n = f"[{p['n']}]"
        if p["classe"] not in CLASSES: err.append(f"{n} classe « {p['classe']} » : attendu {', '.join(CLASSES)}"); continue
        if p["classe"] != "changer": continue
        if not p["apres"].strip() or p["apres"] == p["avant"]: err.append(f"{n} « changer » sans nouveau texte")
        elif "\n" in p["apres"]: err.append(f"{n} le nouveau texte doit tenir sur une ligne, comme l'ancien")
        elif porte(plan["anciennes_valeurs"], p["apres"]) and not p.get("ancienne_valeur_voulue"):
            err.append(f"{n} le nouveau texte contient encore l'ancienne valeur (si c'est voulu, ajoutez \"ancienne_valeur_voulue\": true)")
    if err: raise Erreur("Plan à corriger :\n" + "\n".join("  " + e for e in err[:40]))


def par_article(plan):
    d = {}
    for p in plan["passages"]:
        if p["classe"] == "changer": d.setdefault((p["article"], p["langue"]), []).append(p)
    return d


def cmd_review(a):
    plan = charger(a.plan); controler(plan); d = par_article(plan)
    for (_, langue), ps in d.items():
        print(f"\n« {ps[0]['titre']} » ({langue})" + ("  BROUILLON EN ATTENTE : ne sera pas modifié" if ps[0]["brouillon_en_attente"] else ""))
        vus = set()
        for p in ps:
            if (p["avant"], p["apres"]) in vus: continue
            vus.add((p["avant"], p["apres"])); print(f"  - {p['avant'].strip()}\n  + {p['apres'].strip()}")
    n = {c: sum(p["classe"] == c for p in plan["passages"]) for c in CLASSES}
    print(f"\n{n['changer']} passages à changer dans {len(d)} versions d'articles, {n['garder']} à garder, {n['sans rapport']} sans rapport.")


def remplacer(md, passages):
    """Remplace les lignes exactes du plan. S'arrête si l'article a changé depuis la copie."""
    lignes = md.split("\n")
    for avant, apres in {(p["avant"], p["apres"]) for p in passages if not isinstance(p["ou"], str)}:
        ou = [i for i, l in enumerate(lignes) if l == avant]
        if not ou: raise Erreur("le texte a changé depuis la copie")
        prevus = {p["ou"] for p in passages if p["avant"] == avant and p["apres"] == apres}
        cibles = [i for i in ou if i + 1 in prevus] or (ou if len(ou) <= len(prevus) else [])
        if not cibles: raise Erreur("le passage a changé de place depuis la copie")
        for i in cibles: lignes[i] = apres
    return "\n".join(lignes)


def client():
    """Le client de mindsay-knowledge-base. Si son convertisseur n'est installé que par setup.sh, ce script est relancé avec lui."""
    import mindsay
    try: import md2tiptap  # noqa: F401
    except ImportError:
        py = mindsay.python_du_venv()
        if py and Path(sys.prefix) != VOISIN / ".venv":
            sys.stdout.flush(); sys.exit(subprocess.call([str(py), str(Path(__file__).resolve())] + sys.argv[1:]))
        raise Erreur(f"Le convertisseur markdown manque. Lancez une fois : bash {VOISIN / 'setup.sh'}")
    return mindsay


def cmd_apply(a):
    plan = charger(a.plan); controler(plan); d = par_article(plan)
    if not d: raise Erreur("Aucun passage classé « changer ».")
    m, tiptap2md = client(), __import__("tiptap2md")
    a.base = a.base or plan["base"]["id"]
    if a.base != plan["base"]["id"]: raise Erreur("Ce plan a été préparé pour une autre base.")
    m.entete_ecriture(a.base)
    m.confirmer(a, f"{sum(map(len, d.values()))} passages dans {len(d)} versions d'articles vont être écrits EN BROUILLON. La version en ligne ne change pas.")
    faits, laisses = [], []
    for (aid, langue), ps in d.items():
        titre, source = ps[0]["titre"], langue == ps[0]["langue_source"]; loc = {} if source else {"locale": langue}
        try:
            ligne = m.api("GET", f"/articles/{aid}", params={"view": "current", **loc}); art = m.api("GET", f"/articles/{aid}", params={"view": "working", **loc})
            if not source and art.get("servedLocale") != langue: raise Erreur("cette langue n'a pas été servie")
            cle = ("title", "description", "content")
            if ligne["status"] == "PUBLISHED" and [ligne.get(k) for k in cle] != [art.get(k) for k in cle]:
                raise Erreur("un brouillon est en attente, peut-être celui d'un collègue")
            md, _ = tiptap2md.convertir(art.get("content")); corps = {"title": art["title"], "description": art.get("description"), "content": art["content"]}
            for p in ps:
                champ = {"titre": "title", "description": "description"}.get(p["ou"]) if isinstance(p["ou"], str) else None
                if champ:
                    if corps[champ] != p["avant"]: raise Erreur(f"{p['ou']} : le texte a changé depuis la copie")
                    corps[champ] = p["apres"]
            if any(not isinstance(p["ou"], str) for p in ps):
                with tempfile.TemporaryDirectory() as t:
                    f = Path(t) / "a.md"; f.write_text(remplacer(md, ps), encoding="utf-8"); corps["content"] = m.doc_depuis(str(f))
                if m.blocs_perdus(art["content"], corps["content"]): raise Erreur("un bloc disparaîtrait : modifiez cet article dans l'éditeur")
            m.sauvegarder(aid, ligne if ligne["status"] == "PUBLISHED" else None, art)
            m.api("PUT", f"/articles/{aid}" if source else f"/articles/{aid}/translations/{langue}", corps=corps)
            faits.append((aid, titre, langue))
        except (Erreur, m.Echec) as e: laisses.append(f"« {titre} » ({langue}) : {e}")
        except m.ApiError as e: laisses.append(f"« {titre} » ({langue}) : {m.expliquer(e)}")
    print(f"\n{len(faits)} brouillons écrits :"); [print(f"  {aid[:8]}  « {t} » ({l})") for aid, t, l in faits]
    if laisses: print(f"{len(laisses)} non modifiés, à traiter à la main :"); [print("  " + x) for x in laisses]
    print("Rien n'est publié. Contrôlez avec recheck, puis publiez article par article, après accord : mindsay.py publish <id> --canaux …")
    return 1 if laisses else 0


def cmd_recheck(a):
    plan = charger(a.plan); m, tiptap2md = client(), __import__("tiptap2md")
    prevus = {(p["article"], p["langue"], p["apres"] if p["classe"] == "changer" else p["avant"]) for p in plan["passages"]}
    reste, lus = [], {}
    for p in plan["passages"]: lus.setdefault((p["article"], p["langue"]), p)
    for (aid, langue), p in lus.items():
        art = m.api("GET", f"/articles/{aid}", params={"view": "working", **({} if langue == p["langue_source"] else {"locale": langue})})
        md, _ = tiptap2md.convertir(art.get("content"))
        for l in [art["title"], art.get("description") or ""] + md.split("\n"):
            if porte(plan["anciennes_valeurs"], l) and (aid, langue, l) not in prevus: reste.append(f"« {art['title']} » ({langue}) : {l.strip()[:200]}")
    print(f"{len(lus)} versions relues.")
    if reste: print(f"{len(reste)} passages portent encore l'ancienne valeur sans avoir été classés « garder » ou « sans rapport » :\n" + "\n".join("  " + r for r in reste)); return 1
    print("L'ancienne valeur ne reste que là où vous avez choisi de la garder."); return 0


def main():
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"): f.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Retrouver une information partout dans la base et la remplacer en brouillon"); sp = p.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("search"); x.set_defaults(f=cmd_search); x.add_argument("copie"); x.add_argument("--valeur", action="append", required=True, help="ancienne valeur ; répétable")
    x.add_argument("--nouvelle"); x.add_argument("--contexte", action="append", help="mot du sujet, pour repérer les passages sans rapport ; répétable"); x.add_argument("--out", required=True)
    x = sp.add_parser("review"); x.set_defaults(f=cmd_review); x.add_argument("plan")
    for nom, f in (("apply", cmd_apply), ("recheck", cmd_recheck)):
        x = sp.add_parser(nom); x.set_defaults(f=f); x.add_argument("plan"); x.add_argument("--base"); x.add_argument("--oui", action="store_true", help="seulement après l'accord de la personne")
    a = p.parse_args()
    try: return a.f(a) or 0
    except Erreur as e: print(e, file=sys.stderr); return 1
    except Exception as e:
        m = sys.modules.get("mindsay")
        if m and isinstance(e, m.Echec): print(e, file=sys.stderr); return 1
        if m and isinstance(e, m.ApiError): print(m.expliquer(e), file=sys.stderr); return 1
        raise


if __name__ == "__main__":
    sys.exit(main())
