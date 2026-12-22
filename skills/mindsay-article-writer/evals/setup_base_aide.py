#!/usr/bin/env python3
"""Crée une base de TEST avec une structure d'aide à ranger : deux sections, un article parent et des voisins.
Usage : MINDSAY_ENV_FILE=... python3 evals/setup_base_aide.py "<nom de la base>"   (espace de TEST uniquement)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "mindsay-knowledge-base" / "scripts"))
import mindsay as m

P = lambda t: {"type": "paragraph", "content": [{"type": "text", "text": t}]}
H = lambda t: {"type": "heading", "attrs": {"level": 2}, "content": [{"type": "text", "text": t}]}

def main(nom):
    m.charger_env()
    base = m.api("POST", "/bases", corps={"name": nom, "description": "Base de test", "icon": "BookOpen", "defaultLanguage": "fr", "visibility": "PRIVATE"})["id"]
    s1 = m.api("POST", f"/bases/{base}/sections", corps={"name": "Premiers pas"})["id"]
    s2 = m.api("POST", f"/bases/{base}/sections", corps={"name": "Boîte de réception"})["id"]
    def art(titre, section, desc, corps, parent=None):
        b = {"baseId": base, "sectionId": section, "title": titre, "description": desc, "content": {"type": "doc", "content": corps}}
        if parent: b["parentId"] = parent
        a = m.api("POST", "/articles", corps=b); m.publier(a["id"], ["fr"]); m.appliquer_canaux(a["id"], ["HELP_CENTER"]); return a["id"]
    art("Créer votre compte", s1, "Vous créez votre compte Mindsay avec votre adresse e-mail professionnelle.", [P("Vous créez votre compte en deux minutes."), H("Avant de commencer"), P("Munissez-vous de votre adresse e-mail professionnelle.")])
    parent = art("Boîtes mail", s2, "Vous découvrez comment relier vos boîtes mail pour recevoir les messages de vos clients au même endroit.", [P("Les boîtes mail reçoivent les messages de vos clients dans la boîte de réception partagée."), H("Ce que vous pouvez faire"), P("Vous ajoutez, retirez et surveillez vos boîtes.")])
    art("Ajouter une signature", s2, "Vous ajoutez une signature automatique à toutes les réponses envoyées depuis une boîte mail connectée.", [P("Vous ajoutez une signature à vos réponses."), H("Écrire la signature"), P("Ouvrez Paramètres puis Signatures.")], parent)
    print(json.dumps({"base": base, "sections": {"Premiers pas": s1, "Boîte de réception": s2}, "parent": parent}))

if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
