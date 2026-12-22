#!/usr/bin/env python3
"""Tests du client contre un faux serveur Mindsay, sur cette machine. Aucun appel à Mindsay, aucune vraie clé."""
import contextlib, io, json, os, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
BASE, SECTION = "b" * 8 + "-1111-4111-8111-111111111111", "c" * 8 + "-1111-4111-8111-111111111111"
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 20


class Serveur(BaseHTTPRequestHandler):
    etat, appels = {}, []
    def log_message(self, *a): pass
    def rendre(self, code, corps=None):
        self.send_response(code); self.end_headers()
        if corps is not None: self.wfile.write(json.dumps(corps).encode())
    def traiter(self):
        u = urlparse(self.path); q = parse_qs(u.query); p = u.path.replace("/gw/api", ""); m = self.command
        brut = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        corps = json.loads(brut) if brut and "json" in (self.headers.get("Content-Type") or "") else brut
        self.appels.append((m, p, corps))
        if self.headers.get("X-Api-Key") != "msk_test": return self.rendre(401, {"detail": "clé"})
        arts = self.etat
        if p == "/rbac/company": return self.rendre(200, {"id": "t1", "name": "Essai"})
        if self.headers.get("X-Tenant-Id") != "t1": return self.rendre(403, {"detail": "espace"})
        if p == "/core/bases": return self.rendre(200, {"content": [{"id": BASE, "name": "Aide", "articleCount": len(arts), "sectionCount": 1, "visibility": "PUBLIC"}]})
        if p.endswith("/sections"): return self.rendre(200, [{"id": SECTION, "name": "Guides", "position": 0, "articleCount": len(arts)}])
        if p == "/core/admin/help-centers": return self.rendre(200, [])
        if p == "/core/articles" and m == "GET":
            return self.rendre(200, {"totalPages": 1, "content": [{**{k: v for k, v in a.items() if k != "content"}, "section": {"id": SECTION, "name": "Guides"}} for a in arts.values()]})
        if p == "/core/articles":
            i = f"{len(arts) + 1:08d}-1111-4111-8111-111111111111"
            arts[i] = {"id": i, "status": "DRAFT", "channels": [], "parentId": None, "position": len(arts), "wordCount": 3, "sourceLocale": "fr", "hasDraftVersion": False, **corps}
            return self.rendre(201, arts[i])
        a = arts.get(p.split("/")[3]) if p.count("/") >= 3 else None
        if not a: return self.rendre(404, {"detail": "absent"})
        if p.endswith("/publish"):
            if not isinstance(corps, dict): return self.rendre(415)
            if a["status"] == "DRAFT": return self.rendre(409, {"code": "INVALID_STATUS_TRANSITION"})
            if a["title"] == "Vide": return self.rendre(207, {"results": [{"locale": "fr", "status": "SKIPPED", "reason": "NO_CONTENT"}]})
            a["status"] = "PUBLISHED"; return self.rendre(207, {"results": [{"locale": x, "status": "PUBLISHED"} for x in corps["locales"]]})
        if p.endswith("/submit-review"): a["status"] = "IN_REVIEW"; return self.rendre(204)
        if p.endswith("/channels"): a["channels"] = corps["channels"]; return self.rendre(200, a)
        if p.endswith("/images"): return self.rendre(201, {"id": "img1"})
        if m == "PUT": a.update(corps); return self.rendre(200, a)
        if m == "DELETE": del arts[a["id"]]; return self.rendre(204)
        return self.rendre(200, a)
    do_GET = do_POST = do_PUT = do_DELETE = traiter


class Client(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Serveur)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.tmp = tempfile.TemporaryDirectory()
        for k in [k for k in os.environ if k.startswith("MINDSAY_")]: del os.environ[k]
        os.environ.update(HOME=cls.tmp.name, MINDSAY_CORE_URL=f"http://127.0.0.1:{cls.srv.server_port}/gw/api/core", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
        cfg = Path(cls.tmp.name) / ".config" / "mindsay"; cfg.mkdir(parents=True)
        (cfg / ".env").write_text("MINDSAY_API_KEY=msk_test\n")
        sys.modules.pop("mindsay", None)
        import mindsay
        cls.m = mindsay

    @classmethod
    def tearDownClass(cls): cls.srv.shutdown(); cls.srv.server_close(); cls.tmp.cleanup()

    def setUp(self): Serveur.etat.clear(); Serveur.appels.clear()

    def lancer(self, *args):
        o, e = io.StringIO(), io.StringIO()
        entree, sys.stdin = sys.stdin, io.StringIO("")
        try:
            with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e): code = self.m.main(list(args))
        finally: sys.stdin = entree
        return code, o.getvalue() + e.getvalue()

    def fichier(self, texte, nom="a.md"):
        f = Path(self.tmp.name) / nom; f.write_text(texte, encoding="utf-8"); return str(f)

    def creer(self, texte="Bonjour.\n\n:::callout tip\nUne astuce.\n:::\n"):
        code, s = self.lancer("create", "--title", "Essai", "--section", "Guides", "--file", self.fichier(texte))
        self.assertEqual(code, 0, s)
        return next(iter(Serveur.etat.values()))

    def test_doctor(self):
        code, s = self.lancer("doctor"); self.assertEqual(code, 0, s); self.assertIn("Tout est prêt", s); self.assertNotIn("msk_test", s)

    def test_creer_lire_modifier_sans_rien_perdre(self):
        a = self.creer(); self.assertEqual(a["status"], "DRAFT")
        f = str(Path(self.tmp.name) / "lu.md")
        self.assertEqual(self.lancer("read", "Essai", "--format", "md", "--out", f)[0], 0)
        self.assertIn(":::callout tip", Path(f).read_text(encoding="utf-8"))
        avant = json.dumps(a["content"], sort_keys=True)
        self.assertEqual(self.lancer("update", "Essai", "--file", f)[0], 0)
        self.assertEqual(json.dumps(a["content"], sort_keys=True), avant)
        self.assertTrue(list((Path(self.tmp.name) / "mindsay-sauvegardes").glob("*.json")))

    def test_refuse_de_perdre_un_bloc(self):
        self.creer(); code, s = self.lancer("update", "Essai", "--file", self.fichier("Texte seul."))
        self.assertEqual(code, 1); self.assertIn("1 × callout", s)

    def test_publier_demande_l_accord(self):
        a = self.creer(); code, s = self.lancer("publish", "Essai", "--canaux", "centre-aide")
        self.assertEqual((code, a["status"]), (1, "DRAFT")); self.assertIn("--oui", s)
        code, s = self.lancer("publish", "Essai", "--canaux", "centre-aide", "--oui")
        self.assertEqual((code, a["status"], a["channels"]), (0, "PUBLISHED", ["HELP_CENTER"]), s)

    def test_publier_dit_ce_qui_reste_hors_ligne(self):
        a = self.creer(); a["title"] = "Vide"
        code, s = self.lancer("publish", "Vide", "--canaux", "centre-aide", "--oui")
        self.assertEqual((code, a["channels"]), (1, [])); self.assertIn("NO_CONTENT", s)

    def test_supprimer_demande_l_accord_et_se_restaure(self):
        self.creer(); self.assertEqual(self.lancer("delete", "Essai")[0], 1); self.assertEqual(len(Serveur.etat), 1)
        self.assertEqual(self.lancer("delete", "Essai", "--oui")[0], 0); self.assertEqual(len(Serveur.etat), 0)
        sauvegarde = max((Path(self.tmp.name) / "mindsay-sauvegardes").glob("*.json"), key=lambda f: f.stat().st_mtime_ns)
        self.assertEqual(self.lancer("restore", str(sauvegarde))[0], 0); self.assertEqual(len(Serveur.etat), 1)

    def test_un_bloc_mal_ecrit_n_est_jamais_envoye(self):
        code, s = self.lancer("create", "--title", "X", "--section", "Guides", "--file", self.fichier(":::steps\nsans titre\n:::"))
        self.assertEqual(code, 1); self.assertIn("ligne 2", s)
        self.assertFalse([x for x in Serveur.appels if x[0] == "POST"])

    def test_image_a_cote_du_fichier(self):
        (Path(self.tmp.name) / "menu.png").write_bytes(PNG)
        a = self.creer("Voici.\n\n![Le menu](menu.png){width=50}\n")
        self.assertEqual(a["content"]["content"][1]["attrs"]["src"], self.m.IMG_PUBLIC + "img1")
        self.assertIsNone(self.m.image_locale("../secret.png", self.tmp.name))

    def test_check_signale(self):
        self.creer("Texte. [Voir](#/article/99999999-1111-4111-8111-111111111111)")
        code, s = self.lancer("check", "Essai"); self.assertEqual(code, 1); self.assertIn("ne mène à aucun article", s)

    def test_cle_refusee(self):
        os.environ.update(MINDSAY_API_KEY="msk_faux", MINDSAY_TENANT_ID="t1")
        try: code, s = self.lancer("bases")
        finally: os.environ.pop("MINDSAY_API_KEY"); os.environ.pop("MINDSAY_TENANT_ID")
        self.assertEqual(code, 1); self.assertIn("401", s); self.assertNotIn("msk_faux", s)


if __name__ == "__main__":
    unittest.main()
