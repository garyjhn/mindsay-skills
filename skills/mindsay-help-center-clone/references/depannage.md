# Dépannage

**Quand lire** : un message d'erreur, un refus du serveur ou un comportement inattendu.

| On voit | Cause | Remède |
| --- | --- | --- |
| `kb.py introuvable` | Le skill `mindsay-api` n'est pas à côté de celui-ci | Installer le plugin « mindsay » (il contient les deux), puis `python3 scripts/preflight.py` |
| `Aucune clé d'API Mindsay trouvée` | Aucune clé enregistrée | [Créer une clé](https://app.mindsay.io/fr/docs/3152-les-cles-api), puis écrire soi-même `MINDSAY_API_KEY=msk_…` dans `~/.config/mindsay/.env`, jamais dans la conversation |
| `Le contrat du Studio est introuvable` | Le skill `mindsay-api`, qui contient le contrat, n'est pas à côté de celui-ci | Installer le plugin « mindsay » |
| `REFUSÉ … plan-only` (code 3) | Le verrou est posé : rien n'est écrit | Après le « Lancer » : `hc_clone.py --run <chantier> plan-only off` |
| `ÉCHEC <clé> : HTTP 400` | Un champ de la requête est faux | Relire le DTO dans `core.yaml`, corriger, relancer : la clé n'a pas été journalisée |
| `ÉCHEC … HTTP 403` | Droit absent pour cette clé | `kb.py whoami` : lire les droits ; demander le droit manquant |
| `if-match` → 409 ou 412 | Brouillon changé depuis la lecture | Relire `GET …/draft`, réappliquer, renvoyer ; jamais le même corps |
| `publish` code 1, `offline` non vide | Une langue n'a pas de contenu (`NO_CONTENT`) ou a été refusée | Écrire sa traduction ou la retirer des langues ; le dire dans le rapport |
| Un nom de centre pris | « (clone) » est ajouté | Normal ; sinon choisir un autre nom |
| `HELP_CENTER_LIMIT_REACHED` | 20 centres par organisation, copies comprises | Supprimer un centre d'essai, ou choisir une autre organisation |
| `HELP_CENTER_ADDRESS_LOCKED` | L'adresse est déjà utilisée | Choisir une autre adresse |
| Des lectures du centre sont refusées pendant un contrôle | Trop de requêtes à la suite | Une requête par seconde au plus ; attendre quelques minutes |
| Une modification publiée n'apparaît pas | Cache du document 60 s | `fetch(url,{cache:'reload'})` puis recharger |
| Tous les clones se mélangent | Même chantier pour deux sites | Un chantier par site (domaine → tirets) |
| Relancé après un plantage, des doublons ? | Non : chaque écriture porte une clé | Relancer le même chantier ; le journal rend les identifiants déjà créés |

## Nettoyer un essai (espace d'essai seulement)

Dans cet ordre, et seulement ce que le chantier a créé : les articles (`DELETE /core/articles/{id}`, 200), puis chaque rubrique (`DELETE /core/bases/{baseId}/sections/{id}`, 204 ; la route `/core/sections/{id}` répond 403 avec une clé de contenu), puis la base (`DELETE /core/bases/{baseId}`, 204 ; une base non vide répond 409 `BASE_NOT_EMPTY`), puis le centre (`DELETE /core/admin/help-centers/{id}`, 204). Supprimer ensuite le journal `$HOME/.claude/mindsay/runs/<chantier>.json`.
