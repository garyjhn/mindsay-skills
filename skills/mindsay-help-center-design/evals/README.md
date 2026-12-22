# Cas d'essai du skill mindsay-help-center-design

Trois cas, dans le format des skills de référence (`case.yaml`, `prompt.md`, `graders/`). Ils parlent d'une marque fictive (Maison Lumen) ou d'un site de test : jamais d'un client réel. Les fichiers d'entrée sont dans `files/` ; `place-files.sh <dossier>` les copie dans le dossier de travail.

| Cas | Ce qu'il vérifie |
| --- | --- |
| `a-site-ecommerce-brouillon-retail` | Entretien d'abord, ADN lu dans les fichiers, direction justifiée, trois gestes au plus, contrôles PASS, brouillon seulement |
| `b-contraste-corrige-jusqu-a-pass` | Contraste mesuré, corrigé sans changer de teinte, relancé jusqu'à PASS |
| `c-site-anti-bot-arret-propre` | Arrêt propre devant un mur anti-robot, aucune marque inventée, demande d'un guide de marque |

Exécution : lancer l'agent avec le skill installé, dans un dossier vide préparé par `place-files.sh`, **sans clé de production** (les trois cas se jouent sans écriture dans Mindsay). Un cas réussit quand tous ses `graders` sont satisfaits ; `weight` donne le poids de chacun.
