#!/usr/bin/env python3
"""Des demandes de clients aux articles qui manquent.

  python3 gaps.py prepare tickets.csv --out demandes.json      lit l'export, masque les données personnelles, retire les répétitions
  python3 gaps.py show demandes.json --de 1 --a 150            affiche un lot à lire
  python3 gaps.py search <copie> "comment changer mon adresse" cherche dans la copie de la base
  python3 gaps.py titles <copie>                               liste tous les titres et leur description, par section
  python3 gaps.py count demandes.json sujets.json <copie>      vérifie le classement, compte, propose les articles proches

La copie vient de : mindsay.py --base <id> export --out <dossier>. Aucun appel réseau.
"""
import argparse, csv, hashlib, io, json, re, sys
from collections import Counter
from pathlib import Path

VOISIN = Path(__file__).resolve().parents[2] / "mindsay-knowledge-base" / "scripts"
sys.path.insert(0, str(VOISIN))
try:
    from corpus import Corpus, Erreur, Recherche, mots, sans_accent
except ImportError:
    sys.exit(f"Le skill mindsay-knowledge-base manque à côté de celui-ci ({VOISIN}). Installez tous les skills Mindsay.")

COLONNES = {  # du plus précis au plus vague ; comparées sans accent, en minuscules
    "texte": ["first customer message", "premier message", "message client", "customer message", "question", "description", "message", "body", "contenu", "content", "texte", "text", "demande", "comment", "subject", "sujet", "objet", "title"],
    "client": ["requester id", "requester email", "customer id", "customer email", "contact id", "user id", "id client", "requester", "customer", "client", "email", "contact", "user"],
    "id": ["ticket id", "conversation id", "id ticket", "numero", "ticket", "conversation", "id"],
    "date": ["created at", "created", "date de creation", "cree le", "date", "timestamp", "time"]}
MASQUES = [(re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"), "[e-mail]"), (re.compile(r"https?://\S+"), "[lien]"),
           (re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,4})?\b"), "[compte]"), (re.compile(r"\b(?:\d[ -]?){13,19}\b"), "[carte]"),
           (re.compile(r"(?<!\w)(?:\+|00)?\d(?:[ .\-]?\d){8,13}(?!\w)"), "[téléphone]"), (re.compile(r"(?<![\w-])(?:#\d{3,}|\d{5,}|(?=[A-Z0-9-]*[A-Z])(?=[A-Z0-9-]*\d{3})[A-Z0-9][A-Z0-9-]{4,})(?!\w)"), "[numéro]"),
           (re.compile(r"(?i)(je m'appelle|mon nom est|my name is|je suis (?:m\.|mme|monsieur|madame))\s+[^\s,.;]+(?:\s+[A-ZÀ-Ý][^\s,.;]*)?"), r"\1 [nom]"),
           (re.compile(r"(?i)\b(m\.|mme|monsieur|madame|mr|mrs|ms)\s+(?-i:[A-ZÀ-Ý])[\wÀ-ÿ'-]+"), r"\1 [nom]"),
           (re.compile(r"(?i)\b\d{1,4}(?: ?bis| ?ter)?,? (?:rue|avenue|av\.|boulevard|bd|place|chemin|allée|impasse|route|quai) [^,.\n]{2,60}"), "[adresse]")]
FIN = re.compile(r"(?im)^\s*(cordialement|bien (?:à|a) vous|sincères salutations|best regards|kind regards|regards|envoyé (?:de|depuis) mon|sent from my|le .{5,60} a écrit ?:|on .{5,60} wrote:|-{2,}\s*$|>).*")


def masquer(t):
    for motif, par in MASQUES: t = motif.sub(par, t)
    return t


def nettoyer(t):
    t = re.sub(r"<[^>]+>", " ", t or ""); m = FIN.search(t)
    if m and m.start() > 15: t = t[:m.start()]
    return re.sub(r"\s+", " ", masquer(t)).strip()


def lire(f):
    brut = Path(f).read_bytes()
    try: t = brut.decode("utf-8-sig")
    except UnicodeDecodeError: t = brut.decode("cp1252", "replace")
    ext = Path(f).suffix.lower()
    if ext in (".jsonl", ".ndjson"): return [json.loads(l) for l in t.splitlines() if l.strip()]
    if ext == ".json":
        d = json.loads(t)
        if isinstance(d, dict): d = next((v for v in d.values() if isinstance(v, list)), [])
        return [x if isinstance(x, dict) else {"texte": str(x)} for x in d]
    if ext in (".csv", ".tsv"):
        csv.field_size_limit(10 ** 8)
        try: sep = csv.Sniffer().sniff(t[:20000], delimiters=",;\t|").delimiter
        except csv.Error: sep = "\t" if ext == ".tsv" else ","
        return list(csv.DictReader(io.StringIO(t), delimiter=sep))
    if ext in (".txt", ".md"): return [{"texte": l} for l in t.splitlines() if l.strip()]
    raise Erreur(f"Format {ext or 'inconnu'} non lu. Exportez en CSV, TSV, JSON, JSONL ou TXT (une demande par ligne).")


def colonne(lignes, genre, voulue):
    noms = list(dict.fromkeys(k for l in lignes[:200] for k in l if k))
    if voulue:
        if voulue not in noms: raise Erreur(f"Colonne « {voulue} » absente. Colonnes du fichier : {', '.join(noms)}")
        return voulue
    norm = {re.sub(r"[_\-.]+", " ", sans_accent(n)).lower().strip(): n for n in noms}
    for c in COLONNES[genre]:
        if c in norm: return norm[c]
    return None


def cmd_prepare(a):
    lignes = lire(a.fichier)
    if not lignes: raise Erreur("Le fichier ne contient aucune demande.")
    col = {g: colonne(lignes, g, getattr(a, "col_" + g)) for g in COLONNES}
    if not col["texte"]: raise Erreur("Colonne du message non trouvée. Précisez-la avec --col-texte. Colonnes : " + ", ".join(k for k in lignes[0] if k))
    out, vus, ids, ecartes = [], set(), set(), Counter()
    for l in lignes:
        t = l.get(col["texte"]); t = nettoyer(t if isinstance(t, str) else json.dumps(t, ensure_ascii=False) if t else "")
        i = str(l.get(col["id"]) or "").strip() if col["id"] else ""
        if i and i in ids: ecartes["même numéro de demande"] += 1; continue
        if i: ids.add(i)
        if len(mots(t)) < a.mots_min: ecartes["message vide ou trop court"] += 1; continue
        cl = str(l.get(col["client"]) or "").strip().lower() if col["client"] else ""
        cl = hashlib.sha256(cl.encode()).hexdigest()[:10] if cl else ""     # compter les personnes sans les nommer
        if cl and (cl, t) in vus: ecartes["même message de la même personne"] += 1; continue
        vus.add((cl, t)); out.append({"n": len(out) + 1, "client": cl or None, "date": str(l.get(col["date"]) or "")[:10] if col["date"] else None, "texte": t[:a.longueur]})
    dates = sorted(x["date"] for x in out if x["date"] and re.match(r"\d{4}-\d\d-\d\d", x["date"]))
    Path(a.out).write_text(json.dumps({"source": Path(a.fichier).name, "colonnes": col, "lignes_lues": len(lignes), "ecartees": dict(ecartes), "demandes": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(lignes)} lignes lues, {len(out)} demandes gardées, {len(lignes) - len(out)} écartées" + (" (" + ", ".join(f"{n} : {k}" for k, n in ecartes.items()) + ")" if ecartes else "") + ".")
    print("Colonnes : " + " ; ".join(f"{g} = {c or 'absente'}" for g, c in col.items()))
    if dates: print(f"Période : du {dates[0]} au {dates[-1]}.")
    if col["client"]: print(f"Personnes différentes : {len({x['client'] for x in out if x['client']})}.")
    else: print("Sans colonne client, le classement comptera des demandes, pas des personnes.")
    print(f"Écrit dans {a.out}. Les e-mails, téléphones, numéros, adresses et noms annoncés sont masqués ; un nom isolé peut rester : relisez avant de partager.")


def charger(f):
    try: return json.loads(Path(f).read_text(encoding="utf-8"))
    except FileNotFoundError: raise Erreur(f"Fichier introuvable : {f}")
    except json.JSONDecodeError as e: raise Erreur(f"{f} n'est pas un JSON valide (ligne {e.lineno}) : {e.msg}")


def cmd_show(a):
    d = charger(a.demandes)["demandes"]
    for x in d:
        if a.de <= x["n"] <= a.a: print(f"[{x['n']}] {x['texte']}")
    print(f"-- {len(d)} demandes en tout --")


def fiche(score, part, v):
    return f"{round(part * 100):3} % des mots  « {v['titre']} » [{v['section']}] {v['version']}, canaux : {', '.join(v['canaux']) or 'aucun'}  {v['fichier']}"


def cmd_search(a):
    r = Recherche(Corpus(a.copie).lus(a.langue)).chercher(a.question, a.n)
    print("\n".join(fiche(*x) for x in r) or "Aucun article ne partage un mot avec cette question.")


def cmd_count(a):
    prep = charger(a.demandes); d = {x["n"]: x for x in prep["demandes"]}; sujets = charger(a.sujets)
    if isinstance(sujets, dict): sujets = sujets.get("sujets", [])
    pris, err = {}, []
    for s in sujets:
        for c in ("sujet", "question", "demandes"):
            if not s.get(c): err.append(f"« {s.get('sujet', '?')} » : champ « {c} » absent ou vide")
        for n in s.get("demandes") or []:
            if n not in d: err.append(f"« {s.get('sujet')} » : la demande {n} n'existe pas")
            elif n in pris: err.append(f"la demande {n} est dans « {pris[n]} » et dans « {s.get('sujet')} »")
            else: pris[n] = s.get("sujet")
    if err: raise Erreur("Classement à corriger :\n" + "\n".join("  " + e for e in err[:30]))
    rech = Recherche(Corpus(a.copie).lus(a.langue)); clients = any(x["client"] for x in d.values())
    for s in sujets:
        s["nb_demandes"] = len(s["demandes"]); s["nb_personnes"] = len({d[n]["client"] or f"?{n}" for n in s["demandes"]}) if clients else None
        s["articles_proches"] = [{"part_des_mots": p, "titre": v["titre"], "id": v["id"], "section": v["section"], "version": v["version"], "canaux": v["canaux"], "fichier": v["fichier"]}
                                 for _, p, v in rech.chercher(s["question"], 4)]
    cle = "nb_personnes" if clients else "nb_demandes"
    sujets.sort(key=lambda s: (-s[cle], -s["nb_demandes"]))
    Path(a.out).write_text(json.dumps({"source": prep["source"], "demandes_lues": len(d), "classees": len(pris), "sujets": sujets}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(pris)} demandes classées sur {len(d)}, {len(d) - len(pris)} hors sujet ou non classées, {len(sujets)} sujets. Compté en {'personnes' if clients else 'demandes'}.")
    for s in sujets:
        petit = "  (moins de " + str(a.seuil) + " : à surveiller)" if s[cle] < a.seuil else ""
        print(f"\n{s[cle]:4}  {s['sujet']}{petit}\n      « {s['question']} »")
        for x in s["articles_proches"][:3]: print("      " + fiche(0, x["part_des_mots"], x))
        if not s["articles_proches"]: print("      aucun article proche")
    print(f"\nÉcrit dans {a.out}. Lisez les articles proches avant de conclure qu'un article manque.")


def cmd_titles(a):
    par = {}
    for v in Corpus(a.copie).lus(a.langue): par.setdefault(v["section"] or "Sans section", []).append(v)
    for section, vs in sorted(par.items()):
        print(f"\n{section}")
        for v in sorted(vs, key=lambda v: v["titre"]): print(f"  « {v['titre']} » ({v['langue']}, {', '.join(v['canaux']) or 'aucun canal'}{', brouillon' if v['version'] == 'brouillon' else ''}) : {(v['description'] or 'sans description')[:140]}  {v['fichier']}")


def main():
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"): f.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Des demandes de clients aux articles qui manquent"); sp = p.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("prepare"); x.set_defaults(f=cmd_prepare); x.add_argument("fichier"); x.add_argument("--out", required=True)
    for g in COLONNES: x.add_argument("--col-" + g)
    x.add_argument("--mots-min", type=int, default=1, help="mots utiles minimum par message (« Où est mon colis ? » en compte un)"); x.add_argument("--longueur", type=int, default=600)
    x = sp.add_parser("show"); x.set_defaults(f=cmd_show); x.add_argument("demandes"); x.add_argument("--de", type=int, default=1); x.add_argument("--a", type=int, default=150)
    x = sp.add_parser("search"); x.set_defaults(f=cmd_search); x.add_argument("copie"); x.add_argument("question"); x.add_argument("-n", type=int, default=5); x.add_argument("--langue")
    x = sp.add_parser("titles"); x.set_defaults(f=cmd_titles); x.add_argument("copie"); x.add_argument("--langue")
    x = sp.add_parser("count"); x.set_defaults(f=cmd_count); x.add_argument("demandes"); x.add_argument("sujets"); x.add_argument("copie"); x.add_argument("--langue")
    x.add_argument("--seuil", type=int, default=3); x.add_argument("--out", default="manques.json")
    a = p.parse_args()
    try: a.f(a)
    except Erreur as e: print(e, file=sys.stderr); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
