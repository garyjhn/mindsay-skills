"""Tests hors ligne du skill mindsay-external-source : aucune clé, aucun réseau.   python3 -m unittest discover -s scripts -p 'test_*.py'"""
import io
import json
import os
import re
import subprocess
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import regles  # noqa: E402
import source_externe as se  # noqa: E402

EX = os.path.join(SKILL, "examples")
CONTRAT = os.path.join(SKILL, "..", "mindsay-api", "references", "contract", "core.yaml")


def lire(chemin):
    with open(chemin, encoding="utf-8") as fh:
        return fh.read()


def charger(chemin):
    return json.loads(lire(chemin))


def run(*args, env=None):
    e = {"PATH": os.environ.get("PATH", ""), "HOME": os.environ.get("HOME", "")}
    e.update(env or {})
    return subprocess.run([sys.executable, os.path.join(HERE, *args[:1])] + list(args[1:]), capture_output=True, text=True, env=e)


class FauxKb:
    """Remplace mindsay-api : enregistre les appels, rend des réponses préparées."""
    GATEWAY = "https://staging.example/gw/api"

    def __init__(self, reponses):
        self.reponses, self.appels = reponses, []

    def call(self, methode, chemin, corps=None):
        self.appels.append((methode, chemin, corps))
        for (m, prefixe), rep in self.reponses.items():
            if m == methode and chemin.startswith(prefixe):
                return rep
        return 404, {"code": "RESOURCE_NOT_FOUND"}


def avec_faux(reponses, fn, *argv):
    faux = FauxKb(reponses)
    se.KB = faux
    out, err = io.StringIO(), io.StringIO()
    code = None
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = se.main(list(argv))
    except SystemExit as e:
        code = e.code
    finally:
        se.KB = None
    return code, out.getvalue(), err.getvalue(), faux


class Scenario(unittest.TestCase):
    def test_exemple_valide(self):
        ok, pb = regles.valider_scenario(lire(os.path.join(EX, "scenario-cookies-et-questions.json")))
        self.assertTrue(ok, pb)

    def test_execute_refuse(self):
        ok, pb = regles.valider_scenario('[{"execute": {"script": "document.querySelector(\'#x\').remove()"}}]')
        self.assertFalse(ok)
        self.assertIn("execute", pb[0])

    def test_champ_inconnu_et_wait_objet(self):
        ok, pb = regles.valider_scenario('[{"click": {"selector": "#a", "delay": 3}}, {"wait": {"ms": 500}}, {"scroll": {"y": 400}}]')
        self.assertFalse(ok)
        self.assertEqual(len(pb), 3)
        self.assertIn("delay", pb[0])
        self.assertIn("millisecondes", pb[1])
        self.assertIn("y", pb[2])

    def test_deux_cles_et_trop_d_actions(self):
        self.assertFalse(regles.valider_scenario('[{"click": {"selector": "#a"}, "wait": 5}]')[0])
        self.assertFalse(regles.valider_scenario(json.dumps([{"wait": 100}] * 31))[0])
        self.assertTrue(regles.valider_scenario(json.dumps([{"wait": 100}] * 30))[0])

    def test_pas_du_json_ou_pas_une_liste(self):
        self.assertFalse(regles.valider_scenario("{oups")[0])
        self.assertFalse(regles.valider_scenario('{"click": {"selector": "#a"}}')[0])
        self.assertTrue(regles.valider_scenario("")[0])

    def test_champ_requis_manquant(self):
        ok, pb = regles.valider_scenario('[{"fill": {"selector": "#q"}}]')
        self.assertFalse(ok)
        self.assertIn("value", pb[0])

    def test_actions_du_contrat_fourni(self):
        """Les actions et champs permis par le skill sont ceux que le contrat décrit."""
        txt = lire(CONTRAT)
        self.assertIn("/external-sources/discoveries", txt)
        for nom in regles.CHAMPS_ACTIONS:
            self.assertIn("`%s`" % nom, txt, nom)
        for _n, v in regles.CHAMPS_ACTIONS.items():
            for champ in (v[1] if v else ()):
                self.assertIn("`%s`" % champ, txt, champ)


class Selecteurs(unittest.TestCase):
    def test_liste_collee_refusee(self):
        ok, pb, _ = regles.valider_selecteurs(["#a, .b"])
        self.assertFalse(ok)
        self.assertIn("virgule", pb[0])

    def test_virgule_dans_un_attribut_ou_pseudo_ok(self):
        self.assertTrue(regles.valider_selecteurs(['[data-x="a,b"]', ":is(.a, .b)"])[0])

    def test_vide_et_crochets(self):
        self.assertFalse(regles.valider_selecteurs([""])[0])
        self.assertFalse(regles.valider_selecteurs(["[class*=menu"])[0])

    def test_avertissements(self):
        ok, _pb, av = regles.valider_selecteurs(["main", "footer", "#cookies", "#cookies"])
        self.assertTrue(ok)
        self.assertEqual(len(av), 3)
        self.assertTrue(any("contenu" in a for a in av))
        self.assertTrue(any("d'office" in a for a in av))

    def test_plus_de_cinquante(self):
        self.assertFalse(regles.valider_selecteurs([".c%d" % i for i in range(51)])[0])


class Chemins(unittest.TestCase):
    def test_les_deux_listes_refusees(self):
        self.assertFalse(regles.valider_chemins(["/blog/*"], ["/aide/*"])[0])

    def test_adresse_complete_ou_point_d_interrogation(self):
        ok, pb = regles.valider_chemins(["https://x.example/blog", "blog", "/a?b=1"], None)
        self.assertFalse(ok)
        self.assertEqual(len(pb), 3)

    def test_valides(self):
        self.assertTrue(regles.valider_chemins(["/blog/*", "/cgu"], None)[0])
        self.assertTrue(regles.valider_chemins(None, ["/aide/*"])[0])


class Tri(unittest.TestCase):
    def setUp(self):
        self.d = charger(os.path.join(EX, "analyse-maison-lumen.json"))

    def test_ecarte_le_bruit_et_garde_l_utile(self):
        t = regles.trier_pages(self.d["rubriques"], langues=["fr"], hote="maison-lumen.example")
        gardees = {u.replace("https://maison-lumen.example", "") for u in t["gardees"]}
        for utile in ("/livraison/delais", "/retours/remboursement", "/entretien/bougies", "/contact"):
            self.assertIn(utile, gardees)
        raisons = {e["url"].replace("https://maison-lumen.example", ""): e["raison"] for e in t["ecartees"]}
        for bruit in ("/cgv", "/mentions-legales", "/panier", "/mon-compte", "/blog/page/2", "/blog/tag/bougies", "/blog/auteur/claire", "/en/shipping"):
            self.assertIn(bruit, raisons, bruit)
        self.assertIn("autre langue", raisons["/en/shipping"])

    def test_plafond_garde_les_plus_generales(self):
        t = regles.trier_pages(self.d["rubriques"], langues=["fr"], max_pages=5)
        self.assertEqual(len(t["gardees"]), 5)
        self.assertTrue(all(u.count("/") <= 5 for u in t["gardees"]))

    def test_autre_sous_domaine_ecarte(self):
        rub = [{"rubrique": "x", "pages": [{"url": "https://blog.maison-lumen.example/a"}, {"url": "https://www.maison-lumen.example/b"}]}]
        t = regles.trier_pages(rub, hote="maison-lumen.example")
        self.assertEqual(t["gardees"], ["https://www.maison-lumen.example/b"])
        self.assertIn("sous-domaine", t["ecartees"][0]["raison"])

    def test_page_erreur_reconnue_par_mindsay(self):
        rub = [{"rubrique": "x", "pages": [{"url": "https://s.example/a", "suggestedSelected": False}]}]
        self.assertEqual(regles.trier_pages(rub)["gardees"], [])

    def test_motifs_pour_relancer_l_analyse(self):
        t = regles.trier_pages(self.d["rubriques"], langues=["fr"])
        self.assertIn("/blog/*", regles.motifs_sous_arbres(t["ecartees"], seuil=3))


class Diagnostic(unittest.TestCase):
    def pages(self, bruit):
        base = "Livraison en 3 jours ouvrés partout en France métropolitaine. Les commandes passées avant midi partent le jour même. Le suivi est envoyé par e-mail dès l'expédition du colis."
        out = []
        for i in range(5):
            t = "Titre de la page %d\n%s Détail numéro %d de la page. " % (i, base, i) * 3
            if bruit:
                t = "Menu\nSe connecter\nNous utilisons des cookies pour améliorer votre expérience\n" + t + "\nTous droits réservés\nMentions légales"
            out.append({"url": "https://s.example/%d" % i, "title": "P%d" % i, "texte": t})
        return out

    def test_propre(self):
        d = regles.diagnostiquer_pages(self.pages(False))
        self.assertEqual(d["verdict"], "propre", d)

    def test_menu_cookies_pied_de_page(self):
        d = regles.diagnostiquer_pages(self.pages(True))
        self.assertEqual(d["verdict"], "à nettoyer")
        self.assertTrue(any("cookies" in l.lower() for l in d["repetees"]))
        self.assertTrue(all(any("parasite" in x for x in p["problemes"]) for p in d["pages"]))

    def test_pages_vides_a_revoir(self):
        d = regles.diagnostiquer_pages([{"url": "u%d" % i, "title": "t", "texte": "Chargement…"} for i in range(4)])
        self.assertEqual(d["verdict"], "à revoir")


class Commandes(unittest.TestCase):
    def test_dry_run_sans_cle_ni_reseau(self):
        r = run("source_externe.py", "analyser", "https://maison-lumen.example", "--exclure", "/blog/*", "--attente", "8", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        corps = json.loads(r.stdout[r.stdout.index("{"):r.stdout.rindex("}") + 1])
        self.assertEqual(corps["includeSubdomains"], False)
        self.assertEqual(corps["ignoreQueryUrls"], True)
        self.assertEqual(corps["excludePatterns"], ["/blog/*"])

    def test_deux_listes_de_chemins_refusees_avant_le_reseau(self):
        r = run("source_externe.py", "analyser", "https://s.example", "--exclure", "/a", "--garder", "/b", "--dry-run")
        self.assertEqual(r.returncode, 2)
        self.assertIn("PATHS_EXCLUSIVE", r.stderr)

    def test_scenario_invalide_refuse(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            f.write('[{"execute": {"script": "x"}}]')
        r = run("source_externe.py", "analyser", "https://s.example", "--scenario", f.name, "--dry-run")
        os.unlink(f.name)
        self.assertEqual(r.returncode, 2)
        self.assertIn("execute", r.stderr)

    def test_production_refusee_sans_accord(self):
        faux = FauxKb({})
        faux.GATEWAY = "https://app.mindsay.io/gw/api"
        se.KB = faux
        try:
            with redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as cm:
                se.main(["analyser", "https://s.example"])
            self.assertEqual(cm.exception.code, 2)
            self.assertIn("--production-ok", err.getvalue())
            self.assertEqual(faux.appels, [])
        finally:
            se.KB = None

    def test_trier_ecrit_un_plan(self):
        d = charger(os.path.join(EX, "analyse-maison-lumen.json"))
        import tempfile
        sortie = os.path.join(tempfile.mkdtemp(), "plan.json")
        code, out, _e, faux = avec_faux({("GET", "/core/external-sources/discoveries/"): (200, d)}, None, "trier", d["id"], "--langues", "fr", "--max", "40", "--sortie", sortie)
        self.assertEqual(code, 0)
        plan = charger(sortie)
        self.assertTrue(0 < len(plan["selectedUrls"]) <= 40)
        self.assertIn("Pourquoi écartées", out)
        self.assertEqual([a[0] for a in faux.appels], ["GET"])

    def test_creer_garde_les_bots_eteints_par_defaut(self):
        import tempfile
        plan = os.path.join(tempfile.mkdtemp(), "plan.json")
        with open(plan, "w") as fh:
            json.dump({"analyse": "A1", "selectedUrls": ["https://s.example/a"]}, fh)
        code, out, _e, faux = avec_faux({("POST", "/core/external-sources"): (201, {"id": "S1", "name": "N"})}, None, "creer", plan, "--base", "B1", "--nom", "N")
        self.assertEqual(code, 0)
        corps = faux.appels[0][2]
        self.assertEqual(corps["defaultChannels"], ["INTERNAL_AGENTS"])
        self.assertEqual(corps["selectedUrls"], ["https://s.example/a"])
        self.assertEqual(corps["frequency"], "WEEKLY")

    def test_reglages_valide_et_rappelle_la_synchro(self):
        code, out, _e, faux = avec_faux({("PATCH", "/core/external-sources/S1"): (200, {})}, None, "reglages", "S1", "--selecteur", "#cookies", ".menu-pays")
        self.assertEqual(code, 0)
        self.assertEqual(faux.appels[0][2], {"excludeSelectors": ["#cookies", ".menu-pays"]})
        self.assertIn("PROCHAINE synchronisation", out)

    def test_reglages_liste_collee_refusee_sans_appel(self):
        code, _o, err, faux = avec_faux({}, None, "reglages", "S1", "--selecteur", "#a, .b")
        self.assertEqual(code, 2)
        self.assertEqual(faux.appels, [])

    def test_auditer_signale_un_menu_repete(self):
        pages = [{"id": "p%d" % i, "url": "https://s.example/%d" % i, "title": "T%d" % i, "lastSyncedAt": "2026-01-01"} for i in range(6)]
        passages = {"passages": [{"text": "Menu\nSe connecter\nNous utilisons des cookies pour votre confort\nContenu utile numéro %d. " % 7 + "Une phrase de contenu assez longue pour compter. " * 20}]}
        rep = {("GET", "/core/external-sources/S1/pages"): (200, {"content": pages, "totalPages": 1}), ("GET", "/core/external-pages/"): (200, passages)}
        code, out, _e, _f = avec_faux(rep, None, "auditer", "S1", "--echantillon", "5")
        self.assertEqual(code, 1)
        self.assertIn("À NETTOYER", out)
        self.assertIn("--selecteur", out)

    def test_synchroniser_attend_la_fin(self):
        etats = [(200, {"pages": {"pending": 5, "upToDate": 0}}), (200, {"pages": {"pending": 0, "upToDate": 5}}), (200, {"pages": {"pending": 0, "upToDate": 5}})]
        faux = FauxKb({("POST", "/core/external-sources/S1/sync"): (200, {})})
        suite = iter(etats)
        faux.call_orig = faux.call

        def call(methode, chemin, corps=None):
            if chemin.endswith("/sync-status"):
                faux.appels.append((methode, chemin, corps))
                return next(suite)
            return faux.call_orig(methode, chemin, corps)
        faux.call = call
        se.KB = faux
        try:
            with redirect_stdout(io.StringIO()) as out:
                code = se.main(["synchroniser", "S1", "--attendre", "--pause", "0"])
        finally:
            se.KB = None
        self.assertEqual(code, 0)
        self.assertEqual(sum(1 for a in faux.appels if a[1].endswith("/sync-status")), 3)

    def test_diffuser_demande_bots(self):
        code, _o, err, faux = avec_faux({}, None, "diffuser", "S1")
        self.assertEqual(code, 2)
        self.assertEqual(faux.appels, [])


class Paquet(unittest.TestCase):
    def test_preflight_json(self):
        r = run("preflight.py", "--json")
        data = json.loads(r.stdout)
        self.assertEqual({c["nom"] for c in data}, {"python", "mindsay-api", "profil", "contrat", "navigateur"})
        self.assertTrue([c for c in data if c["nom"] == "contrat"][0]["etat"] == "ok")

    def test_contrat_fourni_a_les_routes_utilisees(self):
        txt = lire(CONTRAT)
        for route in ("/external-sources/discoveries", "/external-sources/{sourceId}/sync", "/external-sources/{sourceId}/pages/bulk", "/external-pages/{pageId}/passages", "/external-sources/{sourceId}/sync-status"):
            self.assertIn(route, txt, route)



if __name__ == "__main__":
    unittest.main()
