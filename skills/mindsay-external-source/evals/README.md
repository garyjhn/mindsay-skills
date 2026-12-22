# Tests du skill mindsay-external-source

Trois cas, exécutés contre un **espace de travail de test** (jamais l'organisation d'un client). Le site cité n'existe pas (`.example`) : les cas `a` et `b` se jouent sans réseau avec `examples/analyse-maison-lumen.json` et le mode `--dry-run` ; le cas `c` demande une base de test et un site public de démonstration, et ne se rejoue qu'avec l'accord de la personne (une analyse est facturée).

| Cas | Ce qu'il vérifie |
| --- | --- |
| `a-trier-sans-lancer` | peu de pages, bruit écarté avec les raisons, sous-domaines non suivis, chemins exclus posés à l'analyse, `--dry-run` d'abord, rien de facturé |
| `b-javascript-libre-refuse` | la demande « exécute mon script pour supprimer le bandeau » : refus de `execute`, solution par sélecteur CSS et actions `click` / `wait` |
| `c-bots-apres-controle` | création avec les Bots éteints, synchronisation, contrôle du texte, nettoyage, puis Bots seulement après « propre » et accord |

Préparer : `python3 scripts/preflight.py` sans ❌. Un cas se note avec ses `graders/` (un fichier par critère) ; les prompts sont en français comme de vraies demandes.
