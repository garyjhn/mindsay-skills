#!/usr/bin/env python3
"""Tests contre un faux serveur Mindsay, sur cette machine. Aucun appel à Mindsay, aucune vraie clé."""
import contextlib, io, json, os, re, sys, tempfile, threading, unittest
from http.server import HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "mindsay-knowledge-base" / "scripts")]
import rollout
from corpus import sans_accent, uniforme
from test_mindsay import BASE, Serveur as Base


class Serveur(Base):
    """Le faux serveur de mindsay-knowledge-base, avec un brouillon par langue au-dessus de la version publiée."""
    etat, appels = {}, []
    def traiter(self):
        u = urlparse(self.path); q = parse_qs(u.query); p = u.path.replace("/gw/api/core", ""); m = re.fullmatch(r"/articles/([0-9a-f-]{36})(?:/translations/(\w+))?", p)
        if not m or self.command not in ("GET", "PUT"): return super().traiter()
        a = self.etat[m[1]]; langue = m[2] or q.get("locale", [a["sourceLocale"]])[0]; tr = a.setdefault("textes", {})
        if self.command == "PUT":
            tr[langue]["travail"] = json.loads(self.rfile.read(int(self.headers["Content-Length"]))); self.appels.append(("PUT", p, None)); return self.rendre(204)
        t = tr[langue]; corps = t.get("travail") or t["ligne"] if q.get("view") == ["working"] else t["ligne"]
        self.rendre(200, {**{k: v for k, v in a.items() if k != "textes"}, **corps, "servedLocale": langue, "hasDraftVersion": "travail" in t})
    do_GET = do_PUT = do_POST = do_DELETE = traiter


class Motifs(unittest.TestCase):
    def voit(self, valeur, texte): return bool(re.search(rollout.motif(valeur), sans_accent(uniforme(texte)).lower()))
    def test_ecritures(self):
        for v, oui, non in [
            ("30 jours", ["30 jours", "30 jours", "trente jours", "trente (30) jours", "30j", "30-day return", "thirty days"], ["130 jours", "30 mois", "30,5 jours", "1.30 jours", "30 journaux"]),
            ("4,90 €", ["4,90 €", "4.90€", "€4.90", "4€90", "4,9 euros"], ["14,90 €", "4,95 €", "4 €", "4,90 kg"]),
            ("1 500 €", ["1500 €", "1 500 €", "1 500 euros", "1,500 €"], ["11 500 €", "1 500 km"]),
            ("18h", ["18h", "18 h", "18h00", "18:00", "18 heures"], ["18h30", "118h", "18:30"]),
            ("24h", ["24h", "24 heures", "vingt-quatre heures", "24-hour delivery", "24 hours"], ["124h", "24 €"]),
            ("12h", ["12 heures", "douze heures", "12 hours", "12:00"], ["12h30", "112 heures"]),
            ("9h30", ["9h30", "09:30", "9 h 30"], ["19h30", "9h"]),
            ("21 jours", ["vingt et un jours", "vingt-et-un jours"], ["vingt jours"]),
            ("5", ["le 5 mai", "cinq"], ["15", "5,5", "50"]),
            ("20 %", ["20%", "20 pour cent", "vingt pour cent"], ["120 %", "20 euros"]),
            ("01 23 45 67 89", ["01 23 45 67 89", "0123456789", "01.23.45.67.89", "+33 1 23 45 67 89", "+33 (0)1 23 45 67 89", "0033123456789"], ["01 23 45 67 80", "+44 1 23 45 67 89"]),
            ("+33 1 23 45 67 89", ["01 23 45 67 89", "+33123456789"], ["02 23 45 67 89"]),
            ("12 £", ["£12", "12 £", "12 pounds"], ["12 €", "112 £"]),
            ("CHF 20", ["20 CHF", "CHF 20.00", "20 francs suisses"], ["20 €"]),
            ("9h-18h", ["de 9h à 18h", "9 h – 18 h", "from 9:00 to 18:00", "entre 9h00 et 18h00"], ["9h à 17h", "9h30 - 18h", "19h à 18h"]),
            ("aide@exemple.fr", ["écrivez à aide@exemple.fr.", "[nous écrire](mailto:aide@exemple.fr)"], ["contre-aide@exemple.fr", "aide@exemple.fr.net"]),
            ("exemple.fr", ["https://www.exemple.fr/retours", "sur exemple.fr."], ["aide@exemple.fr", "aide.exemple.fr", "exemple.fr.net"]),
            ("Offre Éco", ["l'offre éco", "OFFRE ECO"], ["offre économique"])]:
            for t in oui: self.assertTrue(self.voit(v, t), (v, t))
            for t in non: self.assertFalse(self.voit(v, t), (v, t))


class Parcours(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Serveur); threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.tmp = tempfile.TemporaryDirectory(); cls.d = Path(cls.tmp.name)
        for k in [k for k in os.environ if k.startswith("MINDSAY_")]: del os.environ[k]
        os.environ.update(HOME=cls.tmp.name, MINDSAY_API_KEY="msk_test", MINDSAY_TENANT_ID="t1", MINDSAY_CORE_URL=f"http://127.0.0.1:{cls.srv.server_port}/gw/api/core", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
        sys.modules.pop("mindsay", None)
        import md2tiptap, mindsay
        cls.m, cls.md = mindsay, md2tiptap

    @classmethod
    def tearDownClass(cls): cls.srv.shutdown(); cls.srv.server_close(); cls.tmp.cleanup()

    def article(self, n, titre, md, **plus):
        f = self.d / "t.md"; f.write_text(md, encoding="utf-8"); i = f"{n:08d}-1111-4111-8111-111111111111"
        Serveur.etat[i] = {"id": i, "title": titre, "status": "PUBLISHED", "channels": ["HELP_CENTER"], "sourceLocale": "fr", "parentId": None, "tags": [], "wordCount": 9,
                           "textes": {"fr": {"ligne": {"title": titre, "description": "D.", "content": self.m.doc_depuis(str(f))}}}, **plus}
        return Serveur.etat[i]

    def lancer(self, module, *args):
        o, e, av, entree = io.StringIO(), io.StringIO(), sys.argv, sys.stdin; sys.argv, sys.stdin = ["x", *map(str, args)], io.StringIO("")
        try:
            with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e): code = module.main()
        finally: sys.argv, sys.stdin = av, entree
        return code, o.getvalue() + e.getvalue()

    def setUp(self): Serveur.etat.clear(); Serveur.appels.clear(); self.k = getattr(Parcours, "_k", 0) + 1; Parcours._k = self.k

    def copie(self):
        out = self.d / f"copie{self.k}"; self.assertEqual(self.lancer(self.m, "--base", BASE, "export", "--out", out)[0], 0); return out

    def test_de_bout_en_bout(self):
        a = self.article(1, "Se faire rembourser", ":::steps\n#### Demander\n\nVous avez **30 jours** pour demander.\n:::\n\n:::callout tip\nGardez le ticket.\n:::")
        b = self.article(2, "Garantie", "La garantie dure 30 jours.")
        c = self.article(3, "Retours", "Sous trente jours."); c["textes"]["fr"]["travail"] = {**c["textes"]["fr"]["ligne"], "title": "Retours, en cours"}
        a["textes"]["en"] = {"ligne": {"title": "Refunds", "description": "D.", "content": b["textes"]["fr"]["ligne"]["content"]}}
        a["textes"]["en"]["ligne"] = {**a["textes"]["en"]["ligne"], "content": json.loads(json.dumps(a["textes"]["en"]["ligne"]["content"]).replace("La garantie dure 30 jours.", "You have 30 days."))}
        a["locales"] = [{"locale": "fr", "coverageStatus": "EXISTS", "status": "PUBLISHED"}, {"locale": "en", "coverageStatus": "EXISTS", "status": "PUBLISHED"}]
        plan = self.d / "plan.json"; code, s = self.lancer(rollout, "search", self.copie(), "--valeur", "30 jours", "--contexte", "rembours", "--out", plan)
        self.assertEqual(code, 0, s); p = json.loads(plan.read_text()); self.assertEqual(len(p["passages"]), 5, s)
        self.assertEqual(self.lancer(rollout, "review", plan)[0], 1)                      # rien n'est classé
        for x in p["passages"]:
            x["classe"] = "garder" if x["titre"] == "Garantie" else "changer"
            if x["classe"] == "changer": x["apres"] = re.sub("30 jours|trente jours", "45 jours", x["avant"]).replace("30 days", "45 days")
        plan.write_text(json.dumps(p)); code, s = self.lancer(rollout, "review", plan); self.assertEqual(code, 0, s); self.assertIn("**45 jours**", s)
        code, s = self.lancer(rollout, "apply", plan); self.assertEqual(code, 1); self.assertIn("--oui", s); self.assertFalse([x for x in Serveur.appels if x[0] == "PUT"])
        code, s = self.lancer(rollout, "apply", plan, "--oui"); self.assertEqual(code, 1); self.assertIn("2 brouillons écrits", s); self.assertIn("brouillon est en attente", s)
        fr, en = a["textes"]["fr"], a["textes"]["en"]
        self.assertIn("45 jours", json.dumps(fr["travail"])); self.assertIn("30 jours", json.dumps(fr["ligne"])); self.assertIn("45 days", json.dumps(en["travail"]))
        self.assertEqual(json.dumps(fr["travail"]["content"]).replace("45 jours", "30 jours"), json.dumps(fr["ligne"]["content"]))   # aucun autre changement
        self.assertFalse([x for x in Serveur.appels if "publish" in x[1]])
        code, s = self.lancer(rollout, "recheck", plan); self.assertEqual(code, 1); self.assertIn("Retours", s); self.assertNotIn("Garantie", s)

    def test_article_modifie_entre_temps(self):
        a = self.article(1, "Délais", "Livré en 5 jours."); plan = self.d / "p2.json"; self.lancer(rollout, "search", self.copie(), "--valeur", "5 jours", "--out", plan)
        p = json.loads(plan.read_text()); p["passages"][0].update(classe="changer", apres="Livré en 7 jours."); plan.write_text(json.dumps(p))
        a["textes"]["fr"]["ligne"]["content"] = json.loads(json.dumps(a["textes"]["fr"]["ligne"]["content"], ensure_ascii=False).replace("Livré en", "Reçu sous"))
        code, s = self.lancer(rollout, "apply", plan, "--oui"); self.assertEqual(code, 1); self.assertIn("a changé depuis la copie", s); self.assertNotIn("travail", a["textes"]["fr"])

    def test_adresse_derriere_un_lien_et_nom_court(self):
        self.article(1, "Contact", "Écrivez [au service client](mailto:aide@exemple.fr)."); self.article(2, "Offres", "L'Offre Éco Plus et l'Offre Éco se valent.")
        copie = self.copie(); code, s = self.lancer(rollout, "search", copie, "--valeur", "aide@exemple.fr", "--out", self.d / "p4.json"); self.assertEqual(code, 0, s); self.assertIn("1 passages", s)
        code, s = self.lancer(rollout, "search", copie, "--valeur", "Offre Éco Plus", "--out", self.d / "p5.json"); self.assertIn("« Offre Éco » apparaît aussi 1 fois", s)

    def test_plan_refuse(self):
        self.article(1, "Délais", "Livré en 5 jours."); plan = self.d / "p3.json"; self.lancer(rollout, "search", self.copie(), "--valeur", "5 jours", "--out", plan)
        p = json.loads(plan.read_text()); p["passages"][0].update(classe="changer", apres="Livré en cinq jours."); plan.write_text(json.dumps(p))
        code, s = self.lancer(rollout, "review", plan); self.assertEqual(code, 1); self.assertIn("contient encore", s)


if __name__ == "__main__":
    unittest.main()
