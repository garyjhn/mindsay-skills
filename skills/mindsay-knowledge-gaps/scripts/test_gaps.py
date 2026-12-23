#!/usr/bin/env python3
"""Tests sur un export et une base inventés, sans réseau."""
import contextlib, io, json, sys, tempfile, unittest
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / "mindsay-knowledge-audit" / "scripts")]
import gaps
from test_audit import base

CSV = """Ticket ID;Requester email;Created at;First customer message
1;lea@exemple.fr;2026-11-02;"Bonjour, je veux changer mon adresse de livraison pour la commande CMD-88412. Mon numéro : 06 12 34 56 78
Cordialement
Léa Martin"
2;lea@exemple.fr;2026-11-02;"Bonjour, je veux changer mon adresse de livraison pour la commande CMD-88413."
2;lea@exemple.fr;2026-11-02;doublon de numéro
3;paul@exemple.fr;2026-11-05;Comment changer l'adresse ? paul@exemple.fr
4;ines@exemple.fr;2026-11-06;Merci
5;ines@exemple.fr;2026-11-09;Je m'appelle Ines Durand et je veux payer 150 € en 3 fois en 2026
"""


class Manques(unittest.TestCase):
    def setUp(self): self.t = tempfile.TemporaryDirectory(); self.d = Path(self.t.name); (self.d / "x.csv").write_text(CSV, encoding="utf-8")
    def tearDown(self): self.t.cleanup()
    def lancer(self, *a):
        o, e, av = io.StringIO(), io.StringIO(), sys.argv; sys.argv = ["gaps.py", *map(str, a)]
        try:
            with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e): code = gaps.main()
        finally: sys.argv = av
        return code, o.getvalue() + e.getvalue()

    def preparer(self):
        code, s = self.lancer("prepare", self.d / "x.csv", "--out", self.d / "d.json"); self.assertEqual(code, 0, s); return s, (self.d / "d.json").read_text(encoding="utf-8")

    def test_masque_et_compte(self):
        s, brut = self.preparer()
        for secret in ("lea@", "paul@", "06 12", "88412", "Durand", "Martin"): self.assertNotIn(secret, brut)
        d = json.loads(brut); self.assertEqual(d["lignes_lues"], 6); self.assertEqual(len(d["demandes"]), 4, d["demandes"])
        self.assertIn("150 € en 3 fois en 2026", brut); self.assertIn("du 2026-11-02 au 2026-11-09", s)

    def test_classement(self):
        self.preparer(); (self.d / "c").mkdir()
        base(self.d / "c", [("Payer en plusieurs fois", "Payez en 3 fois.", {}), ("Modifier le lieu de livraison", "Changez votre adresse avant l'envoi.", {"canaux": ["agents"]})])
        f = self.d / "s.json"; sujets = [{"sujet": "Adresse", "question": "Comment changer mon adresse de livraison ?", "demandes": [1, 2, 3]}, {"sujet": "Paiement", "question": "Peut-on payer en plusieurs fois ?", "demandes": [4]}]
        f.write_text(json.dumps(sujets)); code, s = self.lancer("count", self.d / "d.json", f, self.d / "c", "--out", self.d / "m.json"); self.assertEqual(code, 0, s)
        m = json.loads((self.d / "m.json").read_text())["sujets"]; self.assertEqual((m[0]["sujet"], m[0]["nb_personnes"]), ("Adresse", 2))
        self.assertEqual((m[0]["articles_proches"][0]["titre"], m[0]["articles_proches"][0]["canaux"]), ("Modifier le lieu de livraison", ["agents"]))
        sujets[1]["demandes"] = [2, 77]; f.write_text(json.dumps(sujets)); code, s = self.lancer("count", self.d / "d.json", f, self.d / "c")
        self.assertEqual(code, 1); self.assertIn("77 n'existe pas", s); self.assertIn("est dans", s)

    def test_colonne_absente(self):
        code, s = self.lancer("prepare", self.d / "x.csv", "--out", self.d / "d.json", "--col-texte", "Corps"); self.assertEqual(code, 1); self.assertIn("First customer message", s)


if __name__ == "__main__":
    unittest.main()
