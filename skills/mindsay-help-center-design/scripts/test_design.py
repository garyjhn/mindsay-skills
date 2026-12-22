#!/usr/bin/env python3
"""Tests hors ligne du skill mindsay-help-center-design (aucune clé, aucun réseau).

    python3 -m unittest discover -s scripts -p 'test_*.py' -v      (depuis le dossier du skill)

Ils s'appuient sur l'exemple générique `examples/maison-lumen/` et sur le contrat de test
`scripts/tests/fixtures/contrat/` (extrait minimal de core.yaml et de public-names.ts).
"""
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

ICI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(ICI)
EX = os.path.join(SKILL, "examples", "maison-lumen")
CONTRAT = os.path.join(ICI, "tests", "fixtures", "contrat")
sys.path.insert(0, ICI)
import contraste  # noqa: E402
import controler_document as cd  # noqa: E402
import preflight  # noqa: E402
import preparer_css as pc  # noqa: E402


def lancer(script, *args, env=None, cwd=None):
    e = dict(os.environ)
    e.pop("MINDSAY_PROFILE", None)
    e.update(env or {})
    return subprocess.run([sys.executable, os.path.join(ICI, script), *args], capture_output=True, text=True, env=e, cwd=cwd)


DIRECTIONS = ("clair", "nuit")


def doc(d="clair"):
    return json.load(open(os.path.join(EX, d, "document.json"), encoding="utf-8"))


def css(d="clair"):
    return pc.substituer(open(os.path.join(EX, d, "style.css"), encoding="utf-8").read())


class TestRacineSeule(unittest.TestCase):
    def test_r_accolade(self):
        out = pc.substituer("R{--mindsay-pied-fond:#000}\nR .mindsay-pied{color:red}\n@media (max-width:1px){ R{--x:1} }")
        self.assertIn(".mindsay-centre[data-card][data-mode]{--mindsay-pied-fond:#000}", out)
        self.assertNotIn("R{", out)
        self.assertNotIn(" R ", out)


class TestPreflight(unittest.TestCase):
    def test_contrat_trouve_via_variable(self):
        os.environ["MINDSAY_CONTRACT_DIR"] = CONTRAT
        try:
            self.assertEqual(preflight.trouver_contrat()[0], CONTRAT)
        finally:
            del os.environ["MINDSAY_CONTRACT_DIR"]

    def test_la_copie_fournie_suffit(self):
        with tempfile.TemporaryDirectory() as home:
            r = lancer("preflight.py", env={"HOME": home, "MINDSAY_CONTRACT_DIR": ""})
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("copie fournie", r.stdout)

    def test_contrat_absent_dit_la_commande(self):
        # le skill copié seul, sans mindsay-api à côté : plus de contrat
        import shutil
        with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as tmp:
            dest = os.path.join(tmp, "mindsay-help-center-design")
            os.makedirs(dest)
            shutil.copytree(ICI, os.path.join(dest, "scripts"), ignore=shutil.ignore_patterns("__pycache__", "tests"))
            e = dict(os.environ, HOME=home, MINDSAY_CONTRACT_DIR="")
            r = subprocess.run([sys.executable, os.path.join(dest, "scripts", "preflight.py")], capture_output=True, text=True, env=e)
        self.assertEqual(r.returncode, 1)
        self.assertIn("❌ Contrat du Studio", r.stdout)
        self.assertIn("mindsay-api", r.stdout)

    def test_json_et_ecriture(self):
        with tempfile.TemporaryDirectory() as home:
            r = lancer("preflight.py", "--json", "--ecriture", env={"HOME": home, "MINDSAY_CONTRACT_DIR": CONTRAT})
        d = json.loads(r.stdout)
        noms = {c["nom"]: c for c in d["controles"]}
        self.assertTrue(noms["Contrat du Studio"]["ok"])
        self.assertFalse(noms["Clé d'API Mindsay"]["ok"])      # HOME vide : aucun profil
        self.assertTrue(noms["Clé d'API Mindsay"]["exige"])     # exigé avec --ecriture
        self.assertFalse(d["pret"])

    def test_option_inconnue(self):
        self.assertEqual(lancer("preflight.py", "--zzz").returncode, 2)

    def test_ne_lit_pas_le_contenu_des_profils(self):
        with tempfile.TemporaryDirectory() as home:
            os.makedirs(os.path.join(home, ".claude", "mindsay"))
            with open(os.path.join(home, ".claude", "mindsay", "demo.env"), "w") as fh:
                fh.write("MINDSAY_KEY=SECRET-NE-PAS-AFFICHER\n")
            r = lancer("preflight.py", "--json", env={"HOME": home, "MINDSAY_CONTRACT_DIR": CONTRAT})
        self.assertIn("demo", r.stdout)
        self.assertNotIn("SECRET", r.stdout)


class TestContraste(unittest.TestCase):
    def test_palette_exemple_passe(self):
        r = lancer("contraste.py", os.path.join(EX, "clair", "palette.json"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("PASS", r.stdout)

    def test_insuffisant_corrige_jusqu_a_pass(self):
        # boucle « corriger puis relancer » : la correction proposée doit elle-même passer
        res = contraste.evaluer({"bg": "#FFFFFF", "text": "#9CA3AF"})[0]
        self.assertFalse(res["ok"])
        self.assertGreaterEqual(contraste.ratio(res["correction"], "#FFFFFF"), 4.5)
        self.assertEqual(contraste.evaluer({"bg": "#FFFFFF", "text": res["correction"]})[0]["ok"], True)

    def test_blanc_sur_couleur_d_action_corrige_le_fond(self):
        r = [x for x in contraste.evaluer({"bg": "#FFFFFF", "primary": "#F59E0B"}) if x["nom"].startswith("blanc")][0]
        self.assertFalse(r["ok"])
        self.assertGreaterEqual(contraste.ratio("#FFFFFF", r["correction"]), 4.5)

    def test_codes_de_sortie(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "p.json")
            json.dump({"bg": "#FFFFFF", "text": "#BBBBBB"}, open(p, "w"))
            self.assertEqual(lancer("contraste.py", p).returncode, 1)
            json.dump({"bg": "rouge", "text": "#111111"}, open(p, "w"))
            self.assertEqual(lancer("contraste.py", p).returncode, 2)

    def test_fichier_absent_message(self):
        r = lancer("contraste.py", "/nulle/part.json")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("introuvable", r.stderr)


class TestCss(unittest.TestCase):
    def test_substitution_de_la_racine(self):
        s = pc.substituer("/* c */ R .a{x:y}\nR:has(.b) .c{x:y}\nR *{x:y}")
        self.assertNotIn("R ", s.replace(".mindsay-centre[data-card][data-mode] ", ""))
        self.assertIn(".mindsay-centre[data-card][data-mode]:has(.b)", s)

    def test_exemple_passe_avec_noms_publics(self):
        noms = pc.lire_noms(os.path.join(CONTRAT, pc.NOMS_REL))
        for d in DIRECTIONS:
            self.assertEqual(pc.controler(css(d), noms, ("je-veux", "demarrer", "rubriques", "nouveautes", "contact", "parcours", "parcours-suite", "parcours-recherche", "commencer", "courantes", "parcourir")), [], d)

    def test_regles_refusees(self):
        racine = pc.RACINE
        cas = {
            "hors racine": ".mindsay-bandeau{x:y}",
            "import": racine + " .mindsay-bandeau{x:y}@import url(a.css);",
            "url externe": racine + ' .mindsay-bandeau{background:url("https://x.fr/a.png")}',
            "gw": racine + ' .mindsay-bandeau{background:url("/gw/public/assets/abc")}',
            "classe interne": racine + " ._abc{x:y}",
            "at-rule": "@font-feature-values X{}",
            "chevron": racine + " .mindsay-bandeau{content:'<'}".replace("'<'", "<"),
        }
        for nom, c in cas.items():
            with self.subTest(nom):
                self.assertTrue(pc.controler(c), nom)

    def test_selecteur_non_prefixe_dans_une_liste(self):
        self.assertTrue(pc.controler(pc.RACINE + " .mindsay-lien, .mindsay-bandeau{x:y}"))

    def test_url_fichier_du_centre_acceptee(self):
        self.assertEqual(pc.controler(pc.RACINE + ' .mindsay-bandeau{background:url("/public/assets/1b2c-3d")}'), [])

    def test_nom_inconnu_et_style_name(self):
        noms = pc.lire_noms(os.path.join(CONTRAT, pc.NOMS_REL))
        c = pc.RACINE + " .mindsay-inconnu{x:y}"
        self.assertTrue(pc.controler(c, noms))
        c2 = pc.RACINE + " .mindsay-nom-parcours{x:y}"
        self.assertTrue(pc.controler(c2, noms, ()))
        self.assertEqual(pc.controler(c2, noms, ("parcours",)), [])

    def test_poids(self):
        gros = pc.RACINE + " .mindsay-bandeau{x:y}" * 6000
        self.assertTrue(any("trop lourd" in p for p in pc.controler(gros)))

    def test_cli(self):
        r = lancer("preparer_css.py", os.path.join(EX, "clair", "style.css"), "--style-names", "je-veux,demarrer,rubriques,nouveautes,contact,parcours,parcours-suite,parcours-recherche,commencer,courantes,parcourir",
                   env={"MINDSAY_CONTRACT_DIR": CONTRAT})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(lancer("preparer_css.py", "/nulle/part.css").returncode, 2)


class TestDocument(unittest.TestCase):
    def verifier(self, d, c=None):
        return cd.controler(d, c, CONTRAT)[0]

    def test_exemple_passe(self):
        for d in DIRECTIONS:
            self.assertEqual(self.verifier(doc(d), css(d)), [], d)

    def test_cles_du_contrat_lues(self):
        self.assertIn("componentOrder", cd.cles_contrat(CONTRAT))

    def test_cle_inconnue(self):
        d = doc(); d["monChamp"] = 1
        self.assertTrue(any("monChamp" in e for e in self.verifier(d)))

    def test_component_order_incomplet(self):
        d = doc(); d["componentOrder"].pop()
        self.assertTrue(any("componentOrder" in e for e in self.verifier(d)))

    def test_cible_sous_la_mauvaise_cle(self):
        d = doc()
        it = d["components"]["blc_JeVeux"]["settings"]["items"][1]
        it["articleId"] = it.pop("article")
        self.assertTrue(any("cible" in e for e in self.verifier(d)))

    def test_adresse_de_page_reservee(self):
        d = doc(); d["pages"]["custom"][0]["slug"] = "article"
        self.assertTrue(any("refusée" in e for e in self.verifier(d)))

    def test_style_name_avec_majuscule(self):
        d = doc(); d["components"]["blc_Demarrer"]["styleName"] = "Demarrer"
        self.assertTrue(any("styleName" in e for e in self.verifier(d)))

    def test_page_inexistante(self):
        d = doc(); d["components"]["blc_JeVeux"]["settings"]["items"][0]["page"] = "pg_nulle"
        self.assertTrue(any("n'existe pas" in e for e in self.verifier(d)))

    def test_contact_sans_https(self):
        d = doc(); d["components"]["blc_Contact"]["settings"]["channels"][0]["href"] = "http://x.fr"
        self.assertTrue(any("href" in e for e in self.verifier(d)))

    def test_cli_codes(self):
        ok = lancer("controler_document.py", os.path.join(EX, "clair", "document.json"), "--css", os.path.join(EX, "clair", "style.css"), env={"MINDSAY_CONTRACT_DIR": CONTRAT})
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertEqual(lancer("controler_document.py", "/nulle/part.json").returncode, 2)


class TestDirections(unittest.TestCase):
    """Les deux directions de l'exemple : mêmes composants, deux feuilles de style complètes."""

    def test_memes_composants_et_pages(self):
        c, n = doc("clair"), doc("nuit")
        self.assertEqual(sorted(c["components"]), sorted(n["components"]))
        self.assertEqual({k: v.get("styleName") for k, v in c["components"].items()}, {k: v.get("styleName") for k, v in n["components"].items()})
        self.assertEqual([p["slug"] for p in c["pages"]["custom"]], [p["slug"] for p in n["pages"]["custom"]])
        self.assertGreaterEqual(len(c["pages"]["custom"]), 3)   # 2 pages de parcours + 1 page d'entrée de rubrique

    def test_deux_feuilles_differentes_mais_completes(self):
        c, n = css("clair"), css("nuit")
        self.assertNotEqual(c, n)
        for feuille in (c, n):
            for geste in ("mindsay-nom-je-veux", "mindsay-nom-demarrer", "mindsay-nom-rubriques", "mindsay-nom-nouveautes", "mindsay-nom-contact",
                          "mindsay-nom-parcours", "mindsay-nom-commencer", "mindsay-fil-barre", "mindsay-sommaire", "mindsay-pied", "prefers-reduced-motion"):
                self.assertIn(geste, feuille)
            self.assertLess(len(feuille.encode()), 80 * 1024)   # sous l'alerte des 80 Ko
        self.assertIn("1C0F18", n)        # la nuit a son encre sombre
        self.assertNotIn("1C0F18", c)     # le clair n'en a pas

    def test_contrastes_des_deux_palettes(self):
        for d in DIRECTIONS:
            r = lancer("contraste.py", os.path.join(EX, d, "palette.json"))
            self.assertEqual(r.returncode, 0, d + r.stdout)


class TestExemple(unittest.TestCase):
    def test_essai_sans_ecriture(self):
        for direction in DIRECTIONS:
            with tempfile.TemporaryDirectory() as out:
                r = subprocess.run([sys.executable, os.path.join(EX, "exemple-ecrire-brouillon.py"), "--direction", direction, "--sortie", out],
                                   capture_output=True, text=True, env=dict(os.environ, MINDSAY_CONTRACT_DIR=CONTRAT))
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("rien n'a été envoyé", r.stdout)
                d = json.load(open(os.path.join(out, "document.json"), encoding="utf-8"))
            self.assertEqual(d["schemaVersion"], 2)
            self.assertFalse([k for k in d if k.startswith("_")])
            self.assertIn(".mindsay-centre[data-card][data-mode]", d["code"]["css"])
            self.assertNotIn("FICHIER", d["code"]["css"])   # plus aucune marque non remplacée

    def test_ecrire_exige_un_centre(self):
        with tempfile.TemporaryDirectory() as out:
            r = subprocess.run([sys.executable, os.path.join(EX, "exemple-ecrire-brouillon.py"), "--sortie", out, "--ecrire"],
                               capture_output=True, text=True, env=dict(os.environ, MINDSAY_CONTRACT_DIR=CONTRAT))
        self.assertEqual(r.returncode, 2)
        self.assertIn("--centre", r.stderr)

    def test_le_script_ne_publie_jamais(self):
        src = open(os.path.join(EX, "exemple-ecrire-brouillon.py"), encoding="utf-8").read()
        self.assertNotIn("/publish", src.replace("ne publie JAMAIS", "").replace("route de publication", "").replace("Ne publie", ""))

    def test_icones_presentes(self):
        for d in DIRECTIONS:
            for s in ("colis", "retour", "bougie", "panier", "compte", "cadeau"):
                self.assertTrue(os.path.isfile(os.path.join(EX, d, "icons", s + ".svg")), (d, s))

if __name__ == "__main__":
    unittest.main()
