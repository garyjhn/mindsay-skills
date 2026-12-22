#!/usr/bin/env python3
"""Tests des blocs : écriture en « ::: », relecture à l'identique, contrôles. Aucun réseau.
Lancer : .venv/bin/python test_blocs.py (ou python3, si markdown-it-py est installé)."""
import json, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import md2tiptap, tiptap2md, validate

ID = "11111111-1111-4111-8111-111111111111"
T = lambda t, *marques: {"type": "text", "text": t, **({"marks": list(marques)} if marques else {})}
P = lambda *c, **a: {"type": "paragraph", **({"attrs": a} if a else {}), "content": [T(x) if isinstance(x, str) else x for x in c]}
H = lambda t, n=4: {"type": "heading", "attrs": {"level": n}, "content": [T(t)]}
M = lambda ty, **a: {"type": ty, **({"attrs": a} if a else {})}


def cellule(ty, *blocs, **a): return {"type": ty, "attrs": {"colspan": 1, "rowspan": 1, **a}, "content": list(blocs)}


# Un exemple de chaque bloc et de chaque marque de l'éditeur.
BLOCS = {
    "paragraphe": P("Cliquez sur ", T("Enregistrer", M("bold")), "."),
    "paragraphe centré": P("Au centre", textAlign="center"),
    "titre": H("Une partie", 2),
    "liste à puces": {"type": "bulletList", "content": [{"type": "listItem", "content": [P("a"), {"type": "bulletList", "content": [{"type": "listItem", "content": [P("b")]}]}]}, {"type": "listItem", "content": [P("c")]}]},
    "liste numérotée": {"type": "orderedList", "attrs": {"start": 3}, "content": [{"type": "listItem", "content": [P("a"), {"type": "image", "attrs": {"src": "https://x.fr/a.png", "alt": "A"}}]}]},
    "citation": {"type": "blockquote", "content": [P("un"), P("deux")]},
    "séparateur": {"type": "horizontalRule"},
    "encadré": {"type": "callout", "attrs": {"type": "danger"}, "content": [P("Sans retour."), {"type": "codeBlock", "attrs": {"language": "bash"}, "content": [T("rm x\n:::\n#### y")]}]},
    "étapes": {"type": "steps", "content": [{"type": "step", "content": [H("Ouvrir"), P("Texte"), {"type": "callout", "attrs": {"type": "tip"}, "content": [P("Astuce")]}]}, {"type": "step", "content": [H("Fermer"), P("Fin")]}]},
    "onglets": {"type": "tabs", "content": [{"type": "tab", "content": [H("Mac"), P("a")]}, {"type": "tab", "content": [H("Windows"), P("b")]}]},
    "repliable": {"type": "collapsible", "content": [H("Combien ?"), P("Deux."), {"type": "apiCall", "content": [{"type": "apiLine", "content": [T("GET /a")]}, P("x")]}]},
    "agent": {"type": "agentBlock", "content": [P("Note interne")]},
    "code": {"type": "codeBlock", "attrs": {"language": "json"}, "content": [T('{"a": "```"}\n\nfin')]},
    "appel d'API": {"type": "apiCall", "content": [{"type": "apiLine", "content": [T("GET /v1/velos")]}, P("Liste les vélos."), {"type": "tabs", "content": [{"type": "tab", "content": [H("cURL"), {"type": "codeBlock", "attrs": {"language": "bash"}, "content": [T("curl x")]}]}]}, {"type": "codeBlock", "attrs": {"language": "json"}, "content": [T("[]")]}]},
    "HTML": {"type": "customHtml", "attrs": {"html": "<p>a</p>\n\n<b>:::x</b>"}},
    "bouton": {"type": "button", "attrs": {"href": "https://a.fr", "variant": "secondary"}, "content": [T("Voir *tout*")]},
    "bouton vers un article": {"type": "button", "attrs": {"href": "", "articleId": ID, "variant": "primary"}, "content": [T("Voir")]},
    "cartes": {"type": "cards", "content": [{"type": "card", "attrs": {"icon": "rocket", "href": "https://a.fr"}, "content": [H("Démarrer"), P("Une phrase.")]}, {"type": "card", "attrs": {"icon": "lightning", "articleId": ID}, "content": [H("Suite"), P("Une phrase.")]}]},
    "tableau": {"type": "table", "content": [{"type": "tableRow", "content": [cellule("tableHeader", P("a|b")), cellule("tableHeader", {"type": "paragraph"})]}, {"type": "tableRow", "content": [cellule("tableCell", P(T("x", M("bold")))), cellule("tableCell", P("y"))]}]},
    "tableau aux colonnes réglées": {"type": "table", "content": [{"type": "tableRow", "content": [cellule("tableHeader", P("a"), colwidth=[90]), cellule("tableHeader", P("b"))]}, {"type": "tableRow", "content": [cellule("tableCell", P("x"), colwidth=[90]), cellule("tableCell", P("y"))]}]},
    "image": {"type": "image", "attrs": {"src": "https://x.fr/a(1).png", "alt": "Le [menu]", "width": 50, "align": "left", "caption": 'Le menu "Plus"'}},
    "vidéo": {"type": "videoEmbed", "attrs": {"provider": "youtube", "id": "abc", "url": "https://www.youtube.com/watch?v=abc", "start": 30}},
    "marques": P(T("a", M("bold"), M("italic")), " ", T("b", M("strike")), " ", T("c", M("underline")), " ", T("d", M("highlight")), " ", T("e", M("code")), " ",
                 T("SLA", M("definition", text='Délai "garanti" {x}')), " ", T("lien", M("link", href="#/article/" + ID))),
    "étiquette": P("Export ", {"type": "etiquette", "attrs": {"color": "green"}, "content": [T("Nouveau")]}, " disponible"),
    "mention": P("Demandez à ", {"type": "mention", "attrs": {"id": "u1", "label": "Ana B."}}),
    "caractères du markdown": P("2 * 3, snake_case, _x_, [a](b), <b>, &amp;, `q`, ~~n~~, {x}, \\"),
    "début de ligne": P("1. ce n'est pas une liste"),
}
# Sans écriture lisible : recopiés en JSON, jamais perdus.
BRUTS = {
    "cellules fusionnées": {"type": "table", "content": [{"type": "tableRow", "content": [cellule("tableHeader", P("a"), colspan=2)]}, {"type": "tableRow", "content": [cellule("tableCell", P("x")), cellule("tableCell", P("y"))]}]},
    "encadré dans une liste": {"type": "bulletList", "content": [{"type": "listItem", "content": [P("a"), {"type": "callout", "attrs": {"type": "tip"}, "content": [P("b")]}]}]},
    "ancienne vidéo": {"type": "youtube", "attrs": {"src": "https://youtu.be/x", "start": 0, "width": 640, "height": 360}},
}


class Relecture(unittest.TestCase):
    def aller_retour(self, bloc):
        doc = {"type": "doc", "content": [bloc]}
        md, bruts = tiptap2md.convertir(doc)
        self.assertEqual(tiptap2md.normaliser(md2tiptap.convert(md)), tiptap2md.normaliser(doc), md)
        return md, bruts

    def test_chaque_bloc_se_relit_a_l_identique(self):
        for nom, bloc in BLOCS.items():
            with self.subTest(nom):
                md, bruts = self.aller_retour(bloc)
                self.assertEqual(bruts, [], md)
                self.assertEqual(validate.erreurs(validate.valider({"type": "doc", "content": [bloc]})), [])

    def test_un_bloc_sans_ecriture_lisible_est_recopie(self):
        for nom, bloc in BRUTS.items():
            with self.subTest(nom): self.assertEqual(self.aller_retour(bloc)[1], [bloc["type"]])

    def test_sans_bibliotheque_les_cas_non_lisibles_sont_reconnus(self):
        for nom, bloc in BRUTS.items():
            with self.subTest(nom): self.assertEqual(tiptap2md.convertir({"content": [bloc]}, verifier=None)[1], [bloc["type"]])

    def test_tous_les_blocs_a_la_suite(self):
        doc = {"type": "doc", "content": list(BLOCS.values()) + list(BRUTS.values())}
        self.assertEqual(tiptap2md.normaliser(md2tiptap.convert(tiptap2md.convert(doc))), tiptap2md.normaliser(doc))

    def test_deux_listes_voisines_restent_separees(self):
        l = lambda x: {"type": "bulletList", "content": [{"type": "listItem", "content": [P(x)]}]}
        self.assertEqual(len(md2tiptap.convert(tiptap2md.convert({"content": [l("a"), l("b")]}))["content"]), 2)


class Ecriture(unittest.TestCase):
    def test_l_exemple_de_la_reference(self):
        import re
        ref = (Path(__file__).resolve().parent.parent / "references" / "blocs.md").read_text(encoding="utf-8")
        exemples = re.findall(r"^````markdown\n(.*?)^````$", ref, re.M | re.S)
        self.assertGreaterEqual(len(exemples), 15)
        for ex in exemples:
            with self.subTest(ex[:40]): self.assertEqual(validate.erreurs(validate.valider(md2tiptap.convert(ex))), [])

    def refuse(self, md, extrait):
        with self.assertRaises(md2tiptap.DirectiveError) as e: md2tiptap.convert(md)
        self.assertIn(extrait, str(e.exception))

    def test_erreurs_avec_le_numero_de_ligne(self):
        self.refuse("a\n\n:::callout tip\nx", "ligne 3")
        self.refuse(":::steps\ntexte\n:::", "ligne 2")
        self.refuse(":::steps\n#### A\n\n:::tabs\n#### B\n\nx\n:::\n:::", "tabs")
        self.refuse(":::tabs\n#### A\n\n:::api GET /x\ny\n:::\n:::", "apiCall")
        self.refuse(":::steps\n#### A\n\n## B\n:::", "pas de titre")
        self.refuse(":::button primary\nVoir\n:::", "adresse")
        self.refuse(":::cards\n#### A\n\nun\n\ndeux\n:::", "exactement une phrase")
        self.refuse(":::bouton x\ny\n:::", "inconnue")
        self.refuse(":::callout bleu\ny\n:::", "bleu")

    def test_les_directives_dans_un_bloc_de_code_restent_du_code(self):
        d = md2tiptap.convert("````markdown\n:::callout tip\nx\n:::\n````")
        self.assertEqual([b["type"] for b in d["content"]], ["codeBlock"])


class Controle(unittest.TestCase):
    def niveaux(self, bloc): return [(n, m) for n, _, m in validate.valider({"type": "doc", "content": [bloc]})]

    def test_erreurs(self):
        for bloc, mot in (({"type": "inconnu"}, "inconnu"),
                          ({"type": "steps", "content": [{"type": "step", "content": [H("A")]}]}, "contenu"),
                          ({"type": "steps", "content": [{"type": "step", "content": [H("A"), {"type": "tabs", "content": []}]}]}, "pas permis"),
                          ({"type": "button", "attrs": {}, "content": [T("x")]}, "lien"),
                          (P(T("x", M("link", href="javascript:alert(1)"))), "lien refusé")):
            with self.subTest(mot): self.assertTrue([m for n, m in self.niveaux(bloc) if n == "erreur" and mot in m])

    def test_avis(self):
        self.assertIn("avis", [n for n, _ in self.niveaux({"type": "image", "attrs": {"src": "https://x.fr/a.png"}})])
        self.assertEqual(self.niveaux({"type": "image", "attrs": {"src": "https://x.fr/a.png", "caption": "Le menu"}}), [])


if __name__ == "__main__":
    unittest.main()
