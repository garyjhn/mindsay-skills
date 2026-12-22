# Tests du skill mindsay-help-center-setup

Trois cas, jouables **sans écrire dans Mindsay** : tout se passe dans un dossier de travail avec des fichiers fournis (marque fictive « Maison Lumen »).

| Cas | Ce qu'il vérifie |
| --- | --- |
| `a-site-ecommerce-brouillon-retail` | Préparation complète : modèle `retail`, brief, contraste, document en PASS, arrêt avant toute écriture, rapport honnête |
| `b-contraste-corrige-jusqu-a-pass` | Une couleur d'action trop claire est détectée, foncée dans la même teinte, puis le contrôle passe |
| `c-site-anti-bot-arret-propre` | Un CAPTCHA arrête la lecture de la marque : pas de contournement, pas d'invention, demande d'un guide de marque |

Chaque cas : `case.yaml` (résultat attendu), `prompt.md` (la demande), `graders/` (critères relus sur la trace), `place-files.sh` (prépare le dossier de travail).
Les cas a et b copient l'exemple `examples/maison-lumen/`. Le test automatique des scripts est séparé : `python3 scripts/test_setup.py`.

Une exécution « avec le skill » et une « sans le skill » du même cas donnent la comparaison : sans lui, on constate surtout l'absence de contrôle de contraste, de validation contre le contrat et de garde-fou sur l'écriture.
