#!/usr/bin/env python3
"""Tests hors ligne du skill mindsay-help-center-review : aucun réseau (sauf un serveur local), aucune clé.

    python3 scripts/test_review.py
"""
import http.server
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
EX = os.path.join(SKILL, "examples")


def run(*args, env=None):
    return subprocess.run([sys.executable] + list(args), capture_output=True, text=True, env=dict(os.environ, **(env or {})))


def lire(*p):
    with open(os.path.join(SKILL, *p), encoding="utf-8") as f:
        return f.read()


class Grille(unittest.TestCase):
    def ids_de_la_grille(self):
        return set(re.findall(r"^\| ([A-Z]{2}-\d\d) \|", lire("references", "grille.md"), re.M))

    def test_les_ids_des_sondes_existent_dans_la_grille(self):
        grille = self.ids_de_la_grille()
        for f in ("scripts/sondes.js", "scripts/controle_liens.py", "scripts/rapport.py"):
            for i in set(re.findall(r"[\"']([A-Z]{2}-\d\d)[\"']", lire(*f.split("/")))):
                self.assertIn(i, grille, "%s emploie %s, absent de grille.md" % (f, i))

    def test_defauts_attendus_coherents_avec_la_page(self):
        attendus = json.loads(lire("examples", "defauts-attendus.json"))
        page = lire("examples", "page-avec-defauts.html")
        marques = set(re.findall(r'data-defaut="([A-Z]{2}-\d\d)"', page))
        self.assertTrue(marques <= set(attendus["page-avec-defauts.html"]), marques - set(attendus["page-avec-defauts.html"]))
        # défauts sans marque : métadonnées absentes de la page
        implicites = set(attendus["page-avec-defauts.html"]) - marques
        self.assertEqual(implicites, {"AC-01", "SE-01", "SE-02"})
        self.assertTrue(set(attendus["page-avec-defauts.html"]) <= self.ids_de_la_grille())
        self.assertNotIn("data-defaut", lire("examples", "page-propre.html"))
        self.assertEqual(attendus["page-propre.html"], [])

    def test_sondes_min_a_jour(self):
        r = run(os.path.join(HERE, "compacter_sondes.py"), "--verifier")
        self.assertEqual(r.returncode, 0, "sondes.min.js est périmé : python3 scripts/compacter_sondes.py")

    def test_sondes_syntaxe(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node absent : la syntaxe de sondes.js n'est pas testée ici")
        r = subprocess.run([node, "--check", os.path.join(HERE, "sondes.js")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


class Rapport(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def ecrire(self, nom, contenu):
        p = os.path.join(self.tmp, nom)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(contenu, f)
        return p

    def sondes(self, constats, page="accueil"):
        return self.ecrire("s-%s.json" % page, {"page": page, "viewport": "1440x900", "mesures": {}, "constats": constats})

    def test_page_propre_note_10_sans_bloquant(self):
        p = self.sondes([])
        r = run(os.path.join(HERE, "rapport.py"), p, "--nom", "Essai")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("10 / 10", r.stdout)
        self.assertIn("Non vérifié", r.stdout)

    def test_bloquant_plafonne_la_note_et_code_1(self):
        p = self.sondes([{"id": "MO-01", "gravite": "bloquant", "titre": "Défilement horizontal", "compte": 1, "exemples": ["div.large → 1824 px"]}])
        out = os.path.join(self.tmp, "r.md")
        r = run(os.path.join(HERE, "rapport.py"), p, "--out", out)
        self.assertEqual(r.returncode, 1)
        with open(out, encoding="utf-8") as fh:
            texte = fh.read()
        self.assertIn("Bloquants", texte)
        self.assertIn("1824 px", texte)
        self.assertIn("Correction proposée", texte)
        self.assertLessEqual(float(re.search(r"Note : ([\d,]+) / 10", texte).group(1).replace(",", ".")), 6.0)

    def test_note_calculee(self):
        # 2 importants (1,0) + 4 détails (0,4) = 1,4 -> 8,6 ; sans bloquant, pas de plafond
        cs = [{"id": "X-%d" % i, "gravite": "important", "titre": "i%d" % i} for i in range(2)] + \
             [{"id": "D-%d" % i, "gravite": "detail", "titre": "d%d" % i} for i in range(4)]
        r = run(os.path.join(HERE, "rapport.py"), self.sondes(cs))
        self.assertIn("8,6 / 10", r.stdout)

    def test_meme_defaut_sur_plusieurs_pages_pese_un_peu_plus(self):
        c = {"id": "TY-03", "gravite": "important", "titre": "coupé", "exemples": ["a"]}
        une = run(os.path.join(HERE, "rapport.py"), self.sondes([c], "p1"))
        deux = run(os.path.join(HERE, "rapport.py"), self.sondes([c], "p1"), self.sondes([c], "p2"))
        self.assertIn("9,5 / 10", une.stdout)   # 0,5
        self.assertIn("9,4 / 10", deux.stdout)  # 0,5 x 1,2 = 0,6

    def test_un_bloquant_plafonne_a_6(self):
        r = run(os.path.join(HERE, "rapport.py"), self.sondes([{"id": "MO-01", "gravite": "bloquant", "titre": "a"}]))
        self.assertIn("6 / 10", r.stdout)  # 10 - 1,5 = 8,5 -> plafonné

    def test_constats_a_la_main_et_fusion(self):
        main = self.ecrire("main.json", [{"id": "TY-05", "gravite": "important", "titre": "Titre coupé", "page": "accueil 390", "preuve": "capture.png", "correction": "Trait d'union insécable."}])
        r = run(os.path.join(HERE, "rapport.py"), self.sondes([]), main, "--non-verifie", "version anglaise")
        self.assertIn("capture.png", r.stdout)
        self.assertIn("Trait d'union insécable.", r.stdout)
        self.assertIn("version anglaise", r.stdout)

    def test_erreurs_qui_disent_quoi_faire(self):
        r = run(os.path.join(HERE, "rapport.py"), "/nope.json")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Produire", r.stderr)
        mauvais = os.path.join(self.tmp, "m.json")
        with open(mauvais, "w") as fh:
            fh.write("pas du json")
        r = run(os.path.join(HERE, "rapport.py"), mauvais)
        self.assertEqual(r.returncode, 2)
        self.assertIn("JSON", r.stderr)
        r = run(os.path.join(HERE, "rapport.py"), self.ecrire("g.json", [{"gravite": "enorme", "titre": "x"}]))
        self.assertEqual(r.returncode, 2)
        self.assertIn("bloquant, important ou detail", r.stderr)


class Liens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class H(http.server.BaseHTTPRequestHandler):
            def _rep(self):
                if self.path == "/ok":
                    self.send_response(200)
                elif self.path == "/redir":
                    self.send_response(301); self.send_header("Location", "/ok")
                elif self.path == "/boom":
                    self.send_response(500)
                elif self.path.startswith("/fr/c/"):
                    self.send_response(200)
                else:
                    self.send_response(404)
                self.send_header("Content-Length", "0")
                self.end_headers()
            do_GET = do_HEAD = _rep

            def log_message(self, *a):
                pass
        cls.srv = socketserver.TCPServer(("127.0.0.1", 0), H)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def u(self, p):
        return "http://127.0.0.1:%d%s" % (self.port, p)

    def test_statuts_classes(self):
        r = run(os.path.join(HERE, "controle_liens.py"), self.u("/ok"), self.u("/redir"), self.u("/absent"), self.u("/boom"), "--delai", "0", "--json")
        self.assertEqual(r.returncode, 1, r.stderr)
        d = json.loads(r.stdout)
        titres = " | ".join(c["titre"] for c in d["constats"])
        self.assertIn("Page introuvable (404)", titres)
        self.assertIn("Erreur du serveur (500)", titres)
        self.assertIn("Redirection", titres)
        self.assertEqual(d["mesures"]["adresses"], 4)
        self.assertEqual(d["mesures"]["ok"], 1)

    def test_tout_va_bien_code_0(self):
        r = run(os.path.join(HERE, "controle_liens.py"), self.u("/ok"), "--delai", "0")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("1 sans problème", r.stdout)

    def test_adresse_interne_en_dur_signalee(self):
        r = run(os.path.join(HERE, "controle_liens.py"), self.u("/fr/c/0a1b2c3d-0a1b-0a1b-0a1b-0a1b2c3d4e5f/article-x"), "--delai", "0", "--json")
        self.assertIn("en dur", r.stdout)

    def test_fichier_absent_dit_quoi_faire(self):
        r = run(os.path.join(HERE, "controle_liens.py"), "/nope/urls.txt")
        self.assertEqual(r.returncode, 2)
        self.assertIn("une par ligne", r.stderr)

    def test_fichier_d_adresses(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "urls.txt")
        with open(p, "w") as fh:
            fh.write("# commentaire\n%s\n%s\n" % (self.u("/ok"), self.u("/ok")))
        r = run(os.path.join(HERE, "controle_liens.py"), p, "--delai", "0")
        self.assertIn("1 adresse(s)", r.stdout)  # les doublons sont retirés




if __name__ == "__main__":
    unittest.main(verbosity=2)
