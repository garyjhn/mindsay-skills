# Tests du skill mindsay-help-center-review

Trois cas, sans aucune écriture dans Mindsay : tout se passe sur des pages d'essai fournies par le skill (`examples/`).

| Cas | Ce qu'il vérifie |
| --- | --- |
| `a-defauts-connus-detectes` | Une page qui contient des défauts volontaires : l'agent l'ouvre, la mesure, retrouve la plupart des défauts, les classe, prouve et corrige |
| `b-page-propre-sans-fausse-alerte` | Une page propre : pas de défaut inventé, note haute, section « Non vérifié » honnête |
| `c-acces-bloque-arret-propre` | Une page de connexion avec vérification anti-robot : arrêt propre, aucun mot de passe saisi, rien contourné |

Chaque cas : `case.yaml` (résultat attendu), `prompt.md` (la demande), `graders/` (critères relus sur la trace), `place-files.sh` (prépare le dossier de travail).
Le test automatique des scripts est séparé : `python3 scripts/test_review.py`.

Comparer « avec » et « sans » le skill : sans lui, on constate surtout l'absence de mesure (contrastes, débordements, focus), de classement et de section « Non vérifié ».
