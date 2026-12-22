#!/usr/bin/env python3
"""Tests hors ligne du skill mindsay-help-center-setup, sur l'exemple générique « Maison Lumen » et un contrat de test.

    python3 scripts/test_setup.py          # ou : python3 -m unittest scripts/test_setup.py
Aucun réseau, aucune clé, aucune écriture dans Mindsay.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
EX = os.path.join(SKILL, "examples", "maison-lumen")
sys.path.insert(0, HERE)
import mindsay_paths as P  # noqa: E402


def run(*args, cwd=None, env=None):
    e = dict(os.environ, **(env or {}))
    return subprocess.run([sys.executable] + list(args), capture_output=True, text=True, cwd=cwd, env=e)


class Chaine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.brief = os.path.join(cls.tmp, "brief.json")
        cls.out = os.path.join(cls.tmp, "out")

    def test_1_brief(self):
        r = run(os.path.join(HERE, "make_brief.py"), "--recipe", "retail", "--probe", os.path.join(EX, "probe.json"),
                "--content", os.path.join(EX, "content.json"), "--name", "Aide Maison Lumen", "--out", self.brief)
        self.assertEqual(r.returncode, 0, r.stderr)
        brief = json.load(open(self.brief, encoding="utf-8"))
        kinds = [b["kind"] for b in brief["home"]]
        self.assertEqual(kinds, ["links", "sections", "articles", "contact"])  # pas d'« urgent » vide : le bloc message est retiré
        self.assertEqual(brief["css_preset"], "soft")

    def test_2_contraste(self):
        run(os.path.join(HERE, "make_brief.py"), "--recipe", "retail", "--probe", os.path.join(EX, "probe.json"),
            "--content", os.path.join(EX, "content.json"), "--name", "x", "--out", self.brief)
        self.assertEqual(run(os.path.join(HERE, "contrast.py"), self.brief).returncode, 0)

    def test_3_contraste_insuffisant_est_detecte(self):
        run(os.path.join(HERE, "make_brief.py"), "--recipe", "retail", "--probe", os.path.join(EX, "probe.json"),
            "--content", os.path.join(EX, "content.json"), "--name", "x", "--out", self.brief)
        b = json.load(open(self.brief, encoding="utf-8"))
        b["brand"]["primary"] = "#F2A07B"  # clair : blanc dessus < 4,5:1
        bad = os.path.join(self.tmp, "bad.json")
        json.dump(b, open(bad, "w"))
        r = run(os.path.join(HERE, "contrast.py"), bad)
        self.assertEqual(r.returncode, 1)
        self.assertIn("TROP BAS", r.stdout)

    def test_4_document_valide_contre_contrat_de_test(self):
        run(os.path.join(HERE, "make_brief.py"), "--recipe", "retail", "--probe", os.path.join(EX, "probe.json"),
            "--content", os.path.join(EX, "content.json"), "--name", "Aide Maison Lumen", "--out", self.brief)
        r = run(os.path.join(HERE, "build_document.py"), self.brief, self.out)
        self.assertEqual(r.returncode, 0, r.stderr)
        v = run(os.path.join(HERE, "validate_document.py"), os.path.join(self.out, "document.json"), "--contrat-test")
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        self.assertIn("PASS", v.stdout)
        # le résultat committé dans l'exemple ne dérive pas
        att = json.load(open(os.path.join(EX, "attendu", "document.json"), encoding="utf-8"))
        cur = json.load(open(os.path.join(self.out, "document.json"), encoding="utf-8"))
        self.assertEqual(att, cur, "examples/maison-lumen/attendu est périmé : relancer build_document.py")

    def test_5_document_invalide_est_refuse(self):
        doc = json.load(open(os.path.join(EX, "attendu", "document.json"), encoding="utf-8"))
        doc["unknownKey"] = 1
        doc["code"] = {"css": ".mindsay-centre .x{} a{color:red}"}
        bad = os.path.join(self.tmp, "bad-doc.json")
        json.dump(doc, open(bad, "w"))
        r = run(os.path.join(HERE, "validate_document.py"), bad, "--contrat-test")
        self.assertEqual(r.returncode, 1)
        self.assertIn("ÉCHEC", r.stdout)


class Outils(unittest.TestCase):
    def test_blocs_vides_retires(self):
        import doc_tools
        doc = {"components": {"blc_A": {"type": "articles", "name": "FAQ", "settings": {"mode": "manual", "pins": []}},
                              "blc_B": {"type": "contact", "name": "Contact", "settings": {"channels": [{"label": "x"}]}}},
               "componentOrder": ["blc_A", "blc_B"], "pages": {"home": {"components": ["blc_A", "blc_B"]}}}
        self.assertEqual(doc_tools.prune_empty(doc), ["FAQ"])
        self.assertEqual(doc["componentOrder"], ["blc_B"])
        self.assertEqual(doc["pages"]["home"]["components"], ["blc_B"])


class Messages(unittest.TestCase):
    def test_fichier_absent(self):
        r = run(os.path.join(HERE, "validate_document.py"), "/nope/document.json", "--contrat-test")
        self.assertEqual(r.returncode, 2)
        self.assertIn("build_document.py", r.stderr)  # dit quoi faire

    def test_la_copie_fournie_suffit(self):
        r = run(os.path.join(HERE, "validate_document.py"), os.path.join(EX, "attendu", "document.json"),
                env={"MINDSAY_CONTRACT_DIR": "/nope", "HOME": tempfile.mkdtemp()})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("fourni", r.stdout)
        self.assertIn("PASS", r.stdout)

    def test_recette_inconnue(self):
        r = run(os.path.join(HERE, "make_brief.py"), "--recipe", "nimporte", "--probe", os.path.join(EX, "probe.json"),
                "--content", os.path.join(EX, "content.json"), "--name", "x")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Choisir parmi", r.stderr)

    def test_apply_refuse_la_production_sans_accord(self):
        # passerelle de production, document présent, aucune écriture tentée : refus avec la marche à suivre
        env = {"MINDSAY_KEY": "x", "MINDSAY_TENANT": "t", "MINDSAY_GATEWAY": "https://app.mindsay.io/gw/api", "HOME": tempfile.mkdtemp()}
        out = os.path.join(EX, "attendu")
        r = run(os.path.join(HERE, "apply_centre.py"), "--run", "t", "--name", "n", "--base", "b", "--out", out, env=env)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("--production-ok", r.stderr)

    def test_nom_dans_google(self):
        sys.path.insert(0, HERE)
        import doc_tools
        b = doc_tools.seo_body("Aide Maison Lumen", "Livraison, retours et entretien.", "fr")
        self.assertEqual(b["seo"]["byLocale"]["fr"]["title"], "Aide Maison Lumen")
        self.assertEqual(list(b["seo"]["byLocale"]), ["fr"])
        with self.assertRaises(ValueError):
            doc_tools.seo_body("x" * 61, None, "fr")
        with self.assertRaises(ValueError):
            doc_tools.seo_body("  ", None, "fr")
        with self.assertRaises(ValueError):
            doc_tools.seo_body("Aide", "y" * 301, "fr")

    def test_preflight_json(self):
        r = run(os.path.join(HERE, "preflight.py"), "--json", "--hors-ligne", env={"MINDSAY_CONTRACT_DIR": "/nope"})
        data = json.loads(r.stdout)
        self.assertIn("checks", data)
        names = [c["name"] for c in data["checks"]]
        self.assertTrue(any("Contrat" in n for n in names))
        contrat = [c for c in data["checks"] if "Contrat" in c["name"]][0]
        self.assertTrue(contrat["ok"], contrat)  # la copie fournie avec mindsay-api suffit



if __name__ == "__main__":
    unittest.main(verbosity=2)
