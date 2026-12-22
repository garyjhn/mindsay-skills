# Exemple générique : « Maison Lumen » (marque fictive)

Boutique en ligne imaginaire de bougies et de luminaires (couleur d'action terracotta). Aucune donnée réelle : le site `maison-lumen.example` n'existe pas.

| Fichier | Rôle |
| --- | --- |
| `probe.json` | ce que la sonde de marque a lu (couleurs, polices, aucun fichier à envoyer) |
| `content.json` | rubriques, questions à épingler, raccourcis, canal de contact, textes du bandeau |
| `seed.json` | base d'exemple (5 rubriques, 7 articles) pour une organisation de démonstration seulement |
| `brief.json` | résultat de `make_brief.py` (modèle `retail`) |
| `attendu/` | résultat de `build_document.py` : `document.json`, `code.css`, `manifest.json` |

Rejouer l'exemple, sans écrire dans Mindsay :

```bash
cd examples/maison-lumen
python3 ../../scripts/make_brief.py --recipe retail --probe probe.json --content content.json --name "Aide Maison Lumen" --out brief.json
python3 ../../scripts/contrast.py brief.json
python3 ../../scripts/build_document.py brief.json /tmp/lumen/
python3 ../../scripts/validate_document.py /tmp/lumen/document.json   # PASS
```

Le contrôle utilise le contrat fourni avec le skill `mindsay-api`.
