#!/usr/bin/env python3
"""Tests de l'audit sur une petite base inventée, sans réseau."""
import json, sys, tempfile, unittest
from datetime import date
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import audit

LONG = ("Ouvrez votre compte client, choisissez la commande concernée, puis cliquez sur le bouton Retourner. Imprimez l'étiquette, collez-la sur le colis "
        "et déposez le tout dans un point relais proche de chez vous avant la fermeture.")


def ident(n): return f"{n:08d}-1111-4111-8111-111111111111"


def base(dossier, articles):
    d = Path(dossier); (d / "articles").mkdir(); versions = []
    for n, (titre, md, plus) in enumerate(articles, 1):
        f = f"articles/{n}.md"; (d / f).write_text(md, encoding="utf-8")
        versions.append({"id": ident(n), "titre": titre, "description": "Une phrase.", "langue": "fr", "langue_source": "fr", "version": "publiee", "statut": "PUBLISHED", "fichier": f,
                         "section": "Aide", "canaux": ["centre-aide"], "cree": None, "modifie": "2026-06-01T10:00:00Z", "verification": "NOT_REQUIRED", "expire": None,
                         "votes_utile": 0, "votes_pas_utile": 0, "mots": 40, **plus})
    (d / "index.json").write_text(json.dumps({"base": {"id": "b", "nom": "Essai"}, "date": "2026-12-01T00:00:00", "articles_dans_la_base": len(articles), "versions": versions, "echecs": []}))
    return audit.Corpus(d)


class Audit(unittest.TestCase):
    def lancer(self, *articles):
        with tempfile.TemporaryDirectory() as t: return audit.auditer(base(t, articles), date(2026, 12, 23))[0]

    def test_liens(self):
        r = self.lancer(("A", f"[B](#/article/{ident(2)}) et [C](#/article/{ident(9)})", {}), ("B", "Texte.", {"version": "brouillon"}))
        self.assertEqual([x["raison"] for x in r["lien_mort"]], ["article non publié", "article absent de cette base"])

    def test_dates(self):
        r = self.lancer(("A", "L'offre est valable jusqu'au 31 mars 2025.", {}), ("B", "La société est née le 3 mai 2012.", {}), ("C", "Valable jusqu'au 31 mars 2027.", {}))
        self.assertEqual([x["titre"] for x in r["date_passee"]], ["A"])

    def test_valeurs(self):
        r = self.lancer(("A", "Le remboursement arrive sous 5 jours sur votre compte bancaire.", {}), ("B", "Votre remboursement arrive sur le compte bancaire en **10 jours**.", {}),
                        ("C", "La batterie se recharge en 3 jours.", {}), ("D", "Le remboursement arrive sous 5 jours sur votre compte.", {}))
        self.assertEqual({(x["a"]["ecrit"], x["b"]["ecrit"]) for x in r["valeurs_opposees"]}, {("5 jours", "10 jours"), ("10 jours", "5 jours")})

    def test_doublons(self):
        r = self.lancer(("Retourner un article", LONG, {}), ("Faire un retour", "Bonjour. " + LONG, {}), ("Payer en plusieurs fois", "Choisissez le paiement en trois fois au moment de valider le panier.", {}),
                        ("Retourner un article", "Contactez le magasin.", {}))
        self.assertEqual(len(r["doublon_possible"]), 2); self.assertGreater(r["doublon_possible"][0]["texte_commun"], .9); self.assertTrue(r["doublon_possible"][1]["meme_titre"])

    def test_meme_sujet_autres_mots(self):
        r = self.lancer(("Retourner un article", "Vous avez 30 jours après la livraison pour renvoyer un article. Ouvrez Mon compte, puis Retours. Le remboursement arrive sous 5 jours.", {}),
                        ("Faire un retour", "Après la livraison, trente jours pour renvoyer votre article : dans Mon compte, ouvrez Retours. Le remboursement est versé en 10 jours.", {}),
                        ("Garantie", "Une réparation prend 30 jours au plus, avec une photo du défaut.", {}), ("Livraison", "Un colis standard arrive en 3 jours. Le suivi change chaque soir.", {}))
        self.assertEqual([(x["a"]["titre"], x["b"]["titre"]) for x in r["doublon_possible"]], [("Retourner un article", "Faire un retour")])
        self.assertEqual([(x["a"]["ecrit"], x["b"]["ecrit"]) for x in r["valeurs_opposees"]], [("5 jours", "10 jours")])

    def test_etats(self):
        r = self.lancer(("A", LONG, {"canaux": []}), ("B", LONG[:60], {"votes_pas_utile": 4, "votes_utile": 2}), ("C", "x", {"verification": "EXPIRED", "expire": "2026-11-01T00:00:00Z", "mots": 1}),
                        ("D", "y", {"version": "brouillon", "modifie": "2026-01-01T00:00:00Z"}), ("E", "z", {"expire": "2027-01-05T00:00:00Z"}))
        for g, t in (("invisible", "A"), ("mal_note", "B"), ("verification_expiree", "C"), ("presque_vide", "C"), ("brouillon_oublie", "D"), ("verification_proche", "E")):
            self.assertEqual([x["titre"] for x in r[g]], [t], g)


if __name__ == "__main__":
    unittest.main()
