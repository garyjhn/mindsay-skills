# L'API des sources externes (ce que le skill appelle)

**Quand lire** : pour un cas que `source_externe.py` ne couvre pas, ou un code d'erreur. Le contrat complet est dans `mindsay-api/references/contract/core.yaml` : il fait foi sur ce texte. Les appels passent par `mindsay-api` (`kb.call`). Chemins ci-dessous après `/core`.

## Ordre des appels

| Étape | Appel | Remarque |
|---|---|---|
| Analyser | `POST /external-sources/discoveries` | `url`, `baseId`, `includeSubdomains`, `excludePatterns` **ou** `includePatterns`, `ignoreQueryUrls`, et les réglages de lecture. Refus sans appel au moteur : adresse non publique (`EXTERNAL_SOURCE_INVALID_URL`), déjà synchronisée dans la base (`EXTERNAL_SOURCE_ALREADY_EXISTS`), déjà en cours (`EXTERNAL_SOURCE_DISCOVERY_RUNNING`) |
| Suivre | `GET /external-sources/discoveries/{id}` | `RUNNING`, `READY`, `FAILED`, `CANCELLED`, `CONSUMED` ; `DELETE` l'annule |
| Créer | `POST /external-sources` | `discoveryId`, `baseId`, `name`, `frequency`, `defaultChannels`, `selectedUrls` (≤ 20 000). Répond 201 tout de suite, `creationStatus` CREATING puis READY |
| Lire | `GET /external-sources/{id}` | `pages` (à jour, en attente, en échec, annulées, retirées), réglages |
| Régler | `PATCH /external-sources/{id}` | un champ absent n'est pas touché ; `baseId` **déplace** la source et toutes ses pages |
| Synchroniser | `POST /external-sources/{id}/sync` `{scope: ALL \| FAILED \| PAGES, pageIds}` | relecture forcée, avec les réglages du moment ; un second lancement est ignoré |
| Suivre la synchro | `GET /external-sources/{id}/sync-status` · `POST …/sync/cancel` | |
| Lister les pages | `GET /external-sources/{id}/pages?size=100&page=0&excluded=false` | filtres langue, étiquettes, nouvelles pages |
| Lire le texte | `GET /external-pages/{pageId}/passages` | le texte découpé, tel que les agents le lisent |
| Retirer / remettre | `POST /external-pages/{id}/exclude` · `include` · `POST /external-sources/{id}/pages/exclusion` `{pageIds, action: EXCLUDE \| INCLUDE}` | une page retirée n'est ni synchronisée ni servie et ne revient pas à la redécouverte |
| Ajouter des pages | `POST /external-sources/{id}/pages/addition` `{urls, dryRun}` | 500 lignes ; `dryRun: true` montre le sort de chaque ligne ; d'autres domaines acceptés |
| Canaux | `POST /external-sources/{id}/pages/bulk` `{pageIds, action: PUBLISH \| UNPUBLISH \| SET_CHANNELS, channels}` | canaux : `INTERNAL_AGENTS` (Espace agents), `EXTERNAL_CONNECTORS` (Bots) |
| Page seule | `PUT /external-pages/{id}/fetch-settings` `{settings: {...} \| null}` | mêmes réglages de lecture que la source |
| Relancer l'analyse | `POST /external-sources/{id}/rediscover` | ajoute les pages nouvelles, **sans geste humain** ; quand le serveur est réglé ainsi, elles arrivent retirées |
| Nouvelles pages revues | `POST /external-sources/{id}/pages/reviewed` | éteint le signal « nouvelle », ne change rien d'autre |
| Supprimer | `DELETE /external-sources/{id}` | **supprime toutes ses pages** : demander l'accord |

## Pièges

- **Canaux par défaut** : absents à la création = Espace agents **et Bots**. Le skill envoie `INTERNAL_AGENTS` seul et n'allume les Bots qu'après le contrôle. Une liste vide éteint tout.
- **Les chemins** (`excludePatterns` / `includePatterns`) ne se donnent qu'à l'analyse pour économiser ; au `PATCH` ils ne s'appliquent qu'aux redécouvertes suivantes.
- **Sous-domaines** : lecture seule après l'analyse. Changer = nouvelle analyse, nouvelle source.
- **Sélecteurs** : refus `400 INVALID_FETCH_SETTINGS` avec `field = excludeSelectors` et `invalidIndexes`. Scénario : même code, `field = jsScenario`.
- **Source occupée** : `409 EXTERNAL_SOURCE_BUSY` pendant la création, une analyse ou une synchronisation ; attendre. Une création `FAILED` se relance par `POST …/creation/retry`.
- **Plafond** : `422 EXTERNAL_SOURCE_PAGE_LIMIT_EXCEEDED` avec `allowed`, `available`, `requested` ; rien n'est écrit.
- **Moteur indisponible** : analyse en `FAILED` (`ENGINE_UNAVAILABLE`, `ENGINE_BUSY` = réessayer plus tard ; `ENGINE_REJECTED` = configuration, inutile de relancer). Faire un essai sur un petit site avant de croire à un défaut de réglage.
- **403** : la clé n'a pas le droit de gérer les sources externes ; demander une clé avec ce droit.
- **Page `NOT_FOUND`** à la lecture : elle n'est plus servie (ni agents, ni Bots, ni recherche) tant qu'une lecture n'a pas réussi.
- Les routes de lecture publiques (`passages`, `metadata`) donnent le **texte brut** : la mise en forme finale se voit dans l'écran de la page.
