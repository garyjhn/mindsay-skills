"""Tests hors ligne de hc_clone.py et de preflight.py : ni réseau, ni clé réelle, une passerelle simulée.

    python3 -m unittest discover -s scripts -p "test_*.py"     # depuis le dossier du skill

Le contrat est un extrait de test (scripts/tests/fixtures/contract).
Le plan d'exemple est celui de la marque fictive Maison Lumen (examples/plan-maison-lumen.json).
"""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
FIXTURE_CONTRACT = os.path.join(HERE, "tests", "fixtures", "contract")
PLAN = os.path.join(SKILL, "examples", "plan-maison-lumen.json")

TMP_HOME = tempfile.mkdtemp(prefix="hc-test-home-")
os.environ.update(HOME=TMP_HOME, USERPROFILE=TMP_HOME, MINDSAY_KEY="cle-de-test", MINDSAY_TENANT="org-test",
                  MINDSAY_GATEWAY="https://gw.example/gw/api", MINDSAY_CONTRACT_DIR=FIXTURE_CONTRACT)
os.environ.pop("MINDSAY_PROFILE", None)


def load(name, path, argv):
    saved = sys.argv
    sys.argv = argv
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.argv = saved


hc = load("hc_clone_under_test", os.path.join(HERE, "hc_clone.py"), ["hc_clone.py", "--run", "test-lumen", "run-log"])
pre = load("preflight_under_test", os.path.join(HERE, "preflight.py"), ["preflight.py"])
kb = hc.kb


def load_plan():
    with open(PLAN, encoding="utf-8") as fh:
        return json.load(fh)


class FakeGateway:
    """Une passerelle qui crée des objets et compte chaque appel d'écriture."""

    def __init__(self):
        self.writes = []
        self.n = 0

    def __call__(self, method, path, body=None, tries=4, with_tenant=True):
        if method != "GET":
            self.writes.append((method, path))
        self.n += 1
        return 201, {"id": "id-%d" % self.n}


class Base(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp(prefix="hc-test-run-")
        kb.MANIFEST_PATH = os.path.join(d, "run.json")
        hc.PLAN_ONLY_FLAG = os.path.join(d, "run.plan-only")
        self.gw = FakeGateway()
        self._call = kb.call
        kb.call = self.gw
        self._sleep = kb.time.sleep
        kb.time.sleep = lambda s: None

    def tearDown(self):
        kb.call = self._call
        kb.time.sleep = self._sleep


class TestPlan(unittest.TestCase):
    def test_plan_exemple_est_coherent(self):
        plan = load_plan()
        rubrics = {r["name"] for r in plan["rubrics"]}
        folders = {f["path"] for r in plan["rubrics"] for f in r["folders"]}
        self.assertTrue(plan["source"].endswith(".example/"), "l'exemple ne doit viser aucun vrai site")
        for a in plan["articles"]:
            self.assertTrue(set(a["rubrics"]) <= rubrics, a["title"])
            if a["folder"]:
                self.assertIn(a["folder"], folders)
            self.assertTrue(set(a["urls"]) <= set(plan["languages"]))


class TestReprise(Base):
    def run_plan(self):
        plan = load_plan()
        base = kb.step("base", "POST", "/core/bases", {"name": plan["baseName"], "icon": "BookOpen"})
        sections = {}
        for r in plan["rubrics"]:
            sections[r["name"]] = kb.step("section:" + r["name"], "POST", "/core/bases/%s/sections" % base, {"name": r["name"]})
        for a in plan["articles"]:
            kb.step("article:" + a["url"], "POST", "/core/articles", {"title": a["title"], "sectionId": sections[a["rubrics"][0]]})
        return base

    def test_reprise_sans_doublon(self):
        first = self.run_plan()
        n = len(self.gw.writes)
        self.assertEqual(n, 1 + 2 + 3)
        second = self.run_plan()
        self.assertEqual(first, second, "la reprise doit rendre les identifiants déjà créés")
        self.assertEqual(len(self.gw.writes), n, "aucune écriture de plus à la reprise")

    def test_reprise_apres_plantage_au_milieu(self):
        plan = load_plan()
        kb.step("base", "POST", "/core/bases", {"name": "x", "icon": "BookOpen"})
        kb.step("section:" + plan["rubrics"][0]["name"], "POST", "/core/bases/b/sections", {"name": "x"})
        before = len(self.gw.writes)
        self.run_plan()
        self.assertEqual(len(self.gw.writes) - before, 1 + 3, "seul ce qui manquait est écrit")


class TestPlanOnly(Base):
    def test_verrou_refuse_chaque_ecriture(self):
        open(hc.PLAN_ONLY_FLAG, "w").close()
        for what in ("step x", "publish x", "if-match PUT /x", "article-image a", "centre-file c"):
            with self.assertRaises(SystemExit) as cm:
                hc._refuse_write(what)
            self.assertEqual(cm.exception.code, 3)
        self.assertEqual(self.gw.writes, [])

    def test_verrou_retire_laisse_passer(self):
        hc._refuse_write("step x")  # pas de verrou : ne lève pas

    def run_cli(self, *args, gateway="http://127.0.0.1:9/gw/api"):
        env = dict(os.environ, MINDSAY_GATEWAY=gateway)
        return subprocess.run([sys.executable, "-I", os.path.join(HERE, "hc_clone.py"), "--run", "test-cli", *args],
                              capture_output=True, text=True, env=env, timeout=60)

    def test_cli_plan_only_de_bout_en_bout(self):
        self.run_cli("plan-only", "off")
        self.assertIn("ACTIF", self.run_cli("plan-only", "on").stdout)
        r = self.run_cli("step", "base", "POST", "/core/bases", '{"name":"x","icon":"BookOpen"}')
        self.assertEqual(r.returncode, 3, r.stderr)
        self.assertIn("REFUSÉ", r.stderr)
        self.assertEqual(self.run_cli("plan-only", "status").stdout.strip(), "plan-only actif")
        self.run_cli("plan-only", "off")
        self.assertEqual(self.run_cli("plan-only", "status").stdout.strip(), "plan-only inactif")


class TestMessages(Base):
    def test_json_invalide_dit_quoi_faire(self):
        with self.assertRaises(SystemExit) as cm:
            hc._read_body("{pas du json")
        self.assertIn("JSON invalide", str(cm.exception))

    def test_fichier_corps_manquant(self):
        with self.assertRaises(SystemExit) as cm:
            hc._read_body("@/chemin/qui/n/existe/pas.json")
        self.assertIn("introuvable", str(cm.exception))

    def test_fichier_a_envoyer_manquant(self):
        with self.assertRaises(SystemExit) as cm:
            hc._local("/chemin/qui/n/existe/pas.png")
        self.assertIn("introuvable", str(cm.exception))

    def test_echec_serveur_nomme_la_cle(self):
        kb.call = lambda *a, **k: (400, {"code": "INVALID_ARGUMENT"})
        with self.assertRaises(SystemExit) as cm:
            kb.step("base", "POST", "/core/bases", {})
        self.assertIn("base", str(cm.exception))

    def test_front_complet_et_incomplet(self):
        self.assertEqual(hc._contract_dir(), FIXTURE_CONTRACT)
        self.assertEqual(hc._contract_missing(FIXTURE_CONTRACT), [])
        self.assertEqual(len(hc._contract_missing(tempfile.mkdtemp())), 4)


class TestPreflight(unittest.TestCase):
    def test_memes_fichiers_du_contrat(self):
        self.assertEqual(tuple(pre.CONTRACT_FILES), tuple(hc.CONTRACT_FILES))

    def test_contrat_de_test_reconnu(self):
        state, msg, cmd = pre.check_contract()
        self.assertEqual(state, "ok", msg)

    def test_la_copie_fournie_est_utilisee(self):
        saved = os.environ.pop("MINDSAY_CONTRACT_DIR")
        try:
            folder, origin = hc._contract_with_source()   # rien de choisi
            state, msg, cmd = pre.check_contract()
        finally:
            os.environ["MINDSAY_CONTRACT_DIR"] = saved
        self.assertEqual(origin, "fourni")
        self.assertTrue(os.path.isfile(os.path.join(folder, "core.yaml")))
        self.assertEqual(state, "ok", msg)
        self.assertIn("fourni", msg)
        self.assertEqual(hc._contract_missing(folder), [])

    def test_rien_de_trouve_donne_la_marche_a_suivre(self):
        saved = os.environ.pop("MINDSAY_CONTRACT_DIR")
        old = (hc.BUNDLED_CONTRACT, pre.BUNDLED_CONTRACT)
        hc.BUNDLED_CONTRACT = pre.BUNDLED_CONTRACT = os.path.join(tempfile.mkdtemp(), "vide")
        try:
            with self.assertRaises(SystemExit) as cm:
                hc._contract_with_source()
            state, msg, cmd = pre.check_contract()
        finally:
            os.environ["MINDSAY_CONTRACT_DIR"] = saved
            hc.BUNDLED_CONTRACT, pre.BUNDLED_CONTRACT = old
        self.assertIn("mindsay-api", str(cm.exception))
        self.assertEqual(state, "bloquant")
        self.assertIn("mindsay", cmd)

    def test_profil_jamais_affiche(self):
        d = os.path.join(TMP_HOME, ".claude", "mindsay")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "demo.env"), "w", encoding="utf-8") as fh:
            fh.write("MINDSAY_KEY=SECRET-NE-PAS-AFFICHER\nMINDSAY_TENANT=t\nMINDSAY_GATEWAY=https://gw.example/gw/api\nMINDSAY_ORG_NAME=Org démo\n")
        saved = {k: os.environ.pop(k) for k in ("MINDSAY_KEY", "MINDSAY_TENANT")}
        pre.HOME = TMP_HOME
        try:
            state, msg, cmd = pre.check_profile()
        finally:
            os.environ.update(saved)
        self.assertEqual(state, "ok")
        self.assertIn("demo", msg)
        self.assertNotIn("SECRET", msg)

    def test_json_complet(self):
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "preflight.py"), "--rapide", "--json"],
                           capture_output=True, text=True, env=dict(os.environ), timeout=120)
        data = json.loads(r.stdout)
        self.assertGreaterEqual(len(data), 8)
        self.assertNotIn("cle-de-test", r.stdout)


if __name__ == "__main__":
    unittest.main()
