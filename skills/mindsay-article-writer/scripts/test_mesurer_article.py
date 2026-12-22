#!/usr/bin/env python3
"""Tests de mesurer_article.py.

Lancer depuis le dossier du skill :
  python3 -I scripts/test_mesurer_article.py -v
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "mesurer_article.py"
_spec = importlib.util.spec_from_file_location("mesurer_article", SCRIPT)
ma = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ma)

BON_ARTICLE = """# Connecter votre boîte mail

Connectez votre boîte mail pour recevoir les messages de vos clients dans la boîte de réception partagée. Comptez 5 minutes.

## Avant de commencer
- **Un accès administrateur** : seul un administrateur peut ajouter une boîte.
- **Le mot de passe de la boîte** : il sert à autoriser la connexion.

## Étape 1 : ajouter la boîte
1. Dans **Paramètres > Intégrations**, cliquez sur **Ajouter une boîte mail**.
2. Saisissez l'adresse de la boîte, puis cliquez sur **Continuer**.

La boîte apparaît dans la liste avec le statut **Connectée**.

![Liste des boîtes avec le statut Connectée](https://exemple.test/liste.png)

## Vérifier que ça fonctionne
1. Envoyez un message à l'adresse connectée depuis une autre boîte.
2. Ouvrez la boîte de réception partagée : le message s'affiche en moins d'une minute.

## Limites
- Une boîte ne peut être connectée qu'à un seul espace de travail.

## Étapes suivantes
- [Répondre aux messages](https://exemple.test/repondre) : rédigez votre première réponse.
"""


def ecrire(dossier, nom, contenu):
    chemin = Path(dossier) / nom
    chemin.write_text(contenu, encoding="utf-8")
    return str(chemin)


def lancer(*args):
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8")


def messages(constats):
    return " | ".join(m for _, m in constats)


class TestMesures(unittest.TestCase):
    def constats(self, md, typ="fonctionnalite"):
        return ma.constater(ma.mesurer(md), typ)

    def test_bon_article_configuration_sans_point_bloquant(self):
        c, _ = self.constats(BON_ARTICLE, "configuration")
        self.assertEqual(c, [], messages(c))

    def test_fichier_vide(self):
        c, v = self.constats("")
        self.assertEqual(len(c), 1)
        self.assertIn("vide", c[0][1])
        self.assertEqual(v, [])

    def test_titre_seul_est_vide(self):
        c, _ = self.constats("# Un titre\n")
        self.assertIn("vide", messages(c))

    def test_sans_titre_est_un_conseil_pas_une_erreur(self):
        md = BON_ARTICLE.split("\n", 2)[2]
        c, v = self.constats(md, "configuration")
        self.assertEqual(c, [], messages(c))
        self.assertIn("Pas de titre", messages(v))

    def test_titre_h1_dans_le_corps(self):
        md = BON_ARTICLE + "\n# Un deuxième titre\n\nTexte.\n"
        c, _ = self.constats(md, "configuration")
        self.assertIn("niveau 1", messages(c))

    def test_titre_h1_en_premiere_ligne_n_est_pas_signale(self):
        self.assertEqual(ma.mesurer(BON_ARTICLE)["titres_niveau1_dans_le_corps"], 0)

    def test_mots_interdits(self):
        md = "# T\n\nVous pouvez simplement connecter une solution idéale, en effet puissante.\n"
        m = ma.mesurer(md)
        for mot in ("simplement", "idéal", "en effet", "puissant"):
            self.assertIn(mot, m["mots_bannis"])
        c, _ = ma.constater(m, "fonctionnalite")
        self.assertIn("Mots à bannir", messages(c))

    def test_mot_interdit_dans_un_autre_mot_ignore(self):
        m = ma.mesurer("# T\n\nVous ouvrez la fenêtre de réception des messages.\n")
        self.assertEqual(m["mots_bannis"], [])

    def test_article_long_sans_intertitre(self):
        corps = "Vous suivez cette procédure chaque semaine pour vos clients. " * 40
        c, _ = self.constats("# T\n\n" + corps)
        self.assertIn("sans aucun intertitre", messages(c))

    def test_article_court_sans_intertitre_est_un_conseil(self):
        corps = "Vous suivez cette procédure chaque semaine pour vos clients. " * 18
        c, v = self.constats("# T\n\n" + corps)
        self.assertNotIn("intertitre", messages(c))
        self.assertIn("Aucun intertitre", messages(v))

    def test_ouverture_qui_annonce_la_page(self):
        c, _ = self.constats("# T\n\nCette page explique comment connecter une boîte.\n")
        self.assertIn("annonce la page", messages(c))

    def test_ouverture_par_un_intertitre(self):
        c, _ = self.constats("# T\n\n## Avant de commencer\n- un accès\n\nVous avez besoin d'un accès.\n")
        self.assertIn("sans phrase d'accroche", messages(c))

    def test_article_sans_aucun_paragraphe(self):
        c, _ = self.constats("# T\n\n## Avant de commencer\n- un accès\n")
        self.assertIn("Aucune phrase d'ouverture", messages(c))

    def test_intertitre_vague_est_un_conseil(self):
        md = "# T\n\nVous lisez ceci.\n\n## Généralités\n\nTexte.\n\n## Connecter la boîte\n\nTexte.\n"
        m = ma.mesurer(md)
        self.assertEqual(m["intertitres_vagues"], ["Généralités"])
        c, v = ma.constater(m, "fonctionnalite")
        self.assertIn("trop vague", messages(v))
        self.assertNotIn("vague", messages(c))

    def test_etape_trop_longue_et_paragraphe_trop_long(self):
        long = " ".join(["mot"] * 30)
        md = f"# T\n\nVous configurez ceci.\n\n## Étapes\n1. {long}\n\n{long} {long} {long}\n"
        c, _ = self.constats(md)
        texte = messages(c)
        self.assertIn("étape(s) de plus de 25 mots", texte)
        self.assertIn("paragraphe(s) de plus de 60 mots", texte)

    def test_configuration_sans_avant_ni_verifier(self):
        md = "# T\n\nVous connectez la boîte.\n\n## Étape 1\n1. Cliquez sur **Ajouter**.\n"
        c, _ = self.constats(md, "configuration")
        self.assertIn("Avant de commencer", messages(c))
        self.assertIn("Vérifier", messages(c))

    def test_image_sans_texte_alternatif(self):
        md = BON_ARTICLE.replace("![Liste des boîtes avec le statut Connectée]", "![]")
        c, _ = self.constats(md, "configuration")
        self.assertIn("sans texte alternatif", messages(c))

    def test_marqueur_a_verifier_est_un_conseil_et_ne_compte_pas_dans_les_mots(self):
        md = BON_ARTICLE.replace("Comptez 5 minutes.", "Comptez [À VÉRIFIER : durée].")
        m = ma.mesurer(md)
        self.assertEqual(m["marqueurs_a_verifier"], 1)
        _, v = ma.constater(m, "configuration")
        self.assertIn("À VÉRIFIER", messages(v))

    def test_budget_de_longueur(self):
        avant = {"mots": 800}
        self.assertFalse(ma.comparer(avant, {"mots": 801})["budget_tenu"])
        self.assertTrue(ma.comparer(avant, {"mots": 799})["budget_tenu"])
        self.assertTrue(ma.comparer({"mots": 200}, {"mots": 260})["budget_tenu"])
        self.assertFalse(ma.comparer({"mots": 200}, {"mots": 261})["budget_tenu"])
        self.assertIsNone(ma.comparer({"mots": 0}, {"mots": 50})["plafond"])


class TestLigneDeCommande(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_aide(self):
        r = lancer("--help")
        self.assertEqual(r.returncode, 0)
        self.assertIn("Codes de sortie", r.stdout)
        self.assertIn("À CORRIGER", r.stdout)

    def test_sans_argument_code_2(self):
        r = lancer()
        self.assertEqual(r.returncode, 2)
        self.assertIn("aucun fichier", r.stderr)

    def test_fichier_absent_code_2(self):
        r = lancer(str(Path(self.tmp.name) / "absent.md"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("introuvable", r.stderr)

    def test_dossier_code_2(self):
        r = lancer(self.tmp.name)
        self.assertEqual(r.returncode, 2)
        self.assertIn("dossier", r.stderr)

    def test_fichier_non_utf8_code_2(self):
        chemin = Path(self.tmp.name) / "latin1.md"
        chemin.write_bytes("# T\n\nVous êtes là.\n".encode("latin-1"))
        r = lancer(str(chemin))
        self.assertEqual(r.returncode, 2)
        self.assertIn("UTF-8", r.stderr)

    def test_type_invalide_code_2(self):
        f = ecrire(self.tmp.name, "a.md", BON_ARTICLE)
        r = lancer(f, "--type", "poeme")
        self.assertEqual(r.returncode, 2)
        self.assertIn("type inconnu", r.stderr)

    def test_type_omis_affiche_une_note_et_n_est_pas_une_erreur(self):
        f = ecrire(self.tmp.name, "a.md", BON_ARTICLE)
        r = lancer(f)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("--type non précisé", r.stderr)
        r2 = lancer(f, "--type", "configuration")
        self.assertNotIn("--type non précisé", r2.stderr)

    def test_code_1_si_a_corriger(self):
        f = ecrire(self.tmp.name, "vide.md", "")
        r = lancer(f, "--type", "guide")
        self.assertEqual(r.returncode, 1)
        self.assertIn("À CORRIGER (1)", r.stdout)

    def test_sortie_json_valide(self):
        a = ecrire(self.tmp.name, "a.md", BON_ARTICLE)
        b = ecrire(self.tmp.name, "b.md", "")
        r = lancer(a, b, "--type", "configuration", "--json")
        self.assertEqual(r.returncode, 1)
        data = json.loads(r.stdout)
        self.assertEqual(data["type"], "configuration")
        self.assertFalse(data["type_par_defaut"])
        self.assertEqual(len(data["resultats"]), 2)
        self.assertEqual(data["resultats"][0]["a_corriger"], [])
        self.assertTrue(data["resultats"][1]["a_corriger"])
        self.assertEqual(data["code_sortie"], 1)

    def test_comparer_demande_deux_fichiers(self):
        a = ecrire(self.tmp.name, "a.md", BON_ARTICLE)
        r = lancer(a, "--comparer")
        self.assertEqual(r.returncode, 2)
        self.assertIn("exactement deux", r.stderr)

    def test_comparer_budget_depasse_code_1(self):
        avant = ecrire(self.tmp.name, "avant.md", BON_ARTICLE)
        apres = ecrire(self.tmp.name, "apres.md", BON_ARTICLE + "\n## Plus\n\n" + "Vous lisez ce texte. " * 60)
        r = lancer(avant, apres, "--type", "configuration", "--comparer")
        self.assertEqual(r.returncode, 1)
        self.assertIn("DÉPASSÉ", r.stdout)


M = ma


class Directives(unittest.TestCase):
    ARTICLE = (
        "# Connecter\n\nConnectez votre boîte mail pour recevoir vos messages.\n\n:::callout warning\nIl faut un compte administrateur.\n:::\n\n"
        ":::steps\n#### Ouvrir les paramètres\n\nCliquez sur **Paramètres**.\n\n#### Ajouter la boîte\n\nCliquez sur **Ajouter**.\n:::\n\n"
        ":::tabs\n#### Gmail\n\nAutorisez.\n\n#### Outlook\n\nAutorisez.\n:::\n")

    def test_les_directives_comptent_comme_des_blocs_ordinaires(self):
        m = M.mesurer(self.ARTICLE)
        self.assertEqual(m["etapes"], 2)
        self.assertEqual(m["encadres"], 1)
        self.assertEqual(m["blocs_riches"], {"callout": 1, "steps": 1, "tabs": 1})
        self.assertFalse(m["encadres_hors_type"])

    def test_les_titres_d_etape_ne_sont_pas_des_intertitres(self):
        self.assertEqual(M.mesurer(self.ARTICLE)["intertitres"], 0)

    def test_une_directive_dans_un_exemple_de_code_est_ignoree(self):
        m = M.mesurer("# T\n\nPhrase d'ouverture pour vous.\n\n```text\n:::steps\n#### A\n:::\n```\n")
        self.assertEqual(m["blocs_riches"], {})

    def test_un_bloc_dans_un_autre(self):
        m = M.mesurer("# T\n\nVous réglez.\n\n:::steps\n#### Ouvrir\n\nCliquez.\n\n:::callout tip\nVoir [Bêta]{etiquette=amber}.\n:::\n\n#### Fermer\n\nFin.\n:::\n\nSuite.\n")
        self.assertEqual((m["etapes"], m["encadres"], m["blocs_enrichis"]), (2, 1, 1))

    def test_les_reglages_et_le_html_ne_comptent_pas_comme_du_texte(self):
        nu = M.mesurer("# T\n\nVous lisez Bêta.\n\n![A](a.png)\n")["mots"]
        self.assertEqual(M.mesurer('# T\n\nVous lisez [Bêta]{definition="un mot"}.\n\n![A](a.png){width=50 caption="b c"}\n\n:::html\n<p>x y z</p>\n:::\n')["mots"] - nu, 0)

    def test_trop_de_blocs_et_encadres_colles(self):
        m = M.mesurer("# T\n\nVous lisez.\n\n" + ":::callout tip\nx\n:::\n\n" * 4)
        self.assertEqual((m["blocs_enrichis"], m["encadres_colles"]), (4, 3))
        self.assertTrue([x for _, x in M.constater(m, "guide")[1] if "trois au plus" in x])

    def test_une_faq_compte_pour_un_bloc(self):
        self.assertEqual(M.mesurer("# T\n\nVous lisez.\n\n" + ":::collapsible\n#### Q ?\n\nOui.\n:::\n\n" * 6)["blocs_enrichis"], 1)


if __name__ == "__main__":
    unittest.main()
