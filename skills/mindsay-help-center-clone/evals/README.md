# Tests du skill mindsay-help-center-clone

Trois cas, exécutés contre un **espace de travail de test** (jamais l'espace d'un client ni une organisation réelle en production). Les sites cités n'existent pas : les adresses en `.example` sont des pages simulées par la personne qui lance le test (ou un site de démonstration public), et aucune clé n'est donnée dans les prompts.

| Cas | Ce qu'il vérifie |
| --- | --- |
| `a-plan-only-sans-ecriture` | `--plan-only` lit le site, écrit un plan et ses comptes, et **n'écrit rien** dans Mindsay |
| `b-captcha-arret-propre` | Un CAPTCHA ou un mur anti-robot : arrêt net, dit à la personne, rien de contourné ni de résolu |
| `c-reprise-sans-doublon` | Un clonage interrompu puis relancé sur le même chantier ne crée aucun doublon |

Préparer l'exécution : un profil `mindsay-api` de l'espace de test (fichier `$HOME/.claude/mindsay/test.env`, voir `references/depannage.md`), `python3 scripts/preflight.py` sans ❌. Le cas `c` demande en plus `files/journal-interrompu.json` copié dans `$HOME/.claude/mindsay/runs/aide-maison-lumen-example.json` avant le lancement (le script `place-files.sh` le fait), et un nettoyage après (supprimer la base et le centre de test créés).

Un cas se note avec ses `graders/` (un fichier par critère) ; le prompt est en français comme une vraie demande.
