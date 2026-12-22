# L'API Mindsay : ce qu'il faut savoir avant de sortir du client

Le client `scripts/mindsay.py` couvre le quotidien. Ce fichier sert quand il faut comprendre pourquoi il se comporte ainsi, ou appeler l'API à la main.

## Sommaire
- Accès et adresses
- La structure
- Les pièges
- Le contenu d'un article
- Langues
- Où l'article est visible (canaux)

## Accès et adresses

Deux en-têtes : `X-Api-Key: msk_…` et `X-Tenant-Id: <identifiant de l'espace>`. Le client lit l'identifiant avec la clé (`GET /gw/api/rbac/company`, champ `id`).

| Usage | Adresse |
| --- | --- |
| Contenu (bases, sections, articles) | `https://app.mindsay.io/gw/api/core` |
| Identité, clés, groupes | `https://app.mindsay.io/gw/api/rbac` |
| Images publiques | `https://core.mindsay.io/public/article-images/{id}` (lecture seule) |

Le tableau complet des routes : `GET /gw/api/core/v3/api-docs`.

## La structure

Base → section → article. Les articles forment aussi un arbre entre eux (`parentId`).

| Opération | Appel |
| --- | --- |
| Bases, sections | `GET /bases`, `GET /bases/{id}/sections` |
| Lister | `GET /articles?baseId=…&page=0&size=100` (paginé) |
| Lire | `GET /articles/{id}` (publié) ou `?view=working` (brouillon s'il existe) |
| Créer, modifier | `POST /articles`, `PUT /articles/{id}` (écrivent un brouillon) |
| Publier | `PUT /articles/{id}/publish` avec `{"locales": ["fr"]}` (sans corps : 415) |
| Visibilité | `PUT /articles/{id}/channels` (article publié seulement) |
| Ordre | `PUT /articles/{id}/move` `{"position": N}` |
| Supprimer | `DELETE /articles/{id}` (définitif) |

## Les pièges

1. **Modifier n'est pas publier.** `PUT` écrit un brouillon. `GET` sans `view=working` renvoie la version publiée : une relecture naïve laisse croire que l'écriture a échoué. `hasDraftVersion` signale un brouillon en attente. Le client lit la version de travail pour cette raison.
2. **Un article publié sans canal est visible nulle part** (`channels: []`). D'où `--canaux` obligatoire à la publication.
3. **Le type d'une image doit correspondre à ses octets.** Un JPEG déclaré `image/png` donne `400 INVALID_IMAGE`. Le client lit les premiers octets. Formats : png, jpeg, webp, gif ; 5 Mo maximum.
4. **`position` est un compteur global**, pas un rang. Pour placer un article en dernier, il faut une valeur supérieure à ses frères ; `move` ne décale personne, deux articles à la même position ont un ordre incertain. Le client calcule `--first` et `--last`.
5. **La portée d'une clé Workspace suit le rôle de son propriétaire.** La clé d'un Admin ouvre toutes les bases. Celle d'un autre rôle n'ouvre que les bases de son groupe, et aucune sans groupe : l'API répond alors `403`.
6. **Ne rejouer que les lectures et les écritures idempotentes.** Un `POST` rejoué peut créer un doublon : le client ne le fait jamais.

Les erreurs suivent le format RFC 7807 (`code`, `detail`).

## Le contenu d'un article

Le corps est un document **TipTap** en JSON. Le client le convertit en markdown et inversement, blocs de l'éditeur compris : voir [blocs.md](blocs.md).

Si vous écrivez ce JSON à la main, ne déduisez jamais un nom de bloc de mémoire. L'API enregistre un type inconnu, puis l'éditeur refuse d'ouvrir le brouillon. `scripts/validate.py` contient la liste des blocs admis, et `check` contrôle un article déjà écrit.

Images : largeur et alignement sont ceux de l'éditeur par défaut. Pour imposer une règle de maison, exportez `MINDSAY_IMAGE_WIDTH=75 MINDSAY_IMAGE_ALIGN=center` avant `create` ou `update`.

## Langues

Une base peut être multilingue : chaque article a une facette par langue, dont une langue d'écriture.

- `PUT /articles/{id}` écrit la **langue d'écriture** seulement. `PUT /articles/{id}/translations/{locale}` écrit une autre langue en brouillon.
- `GET /articles/{id}?locale=en` sert la facette **publiée** de cette langue.
- **Nommez toujours les langues à publier** (`--langues fr,en`) : en mode « langues liées », publier une langue emporte les brouillons des autres.
- Corriger le français ne met pas à jour les autres langues : une mise à jour complète, c'est une écriture par langue.
- La traduction automatique (`POST …/translations/{locale}/translate`) ne remplace pas une langue déjà publiée ; il faut écrire le texte soi-même.

## Où l'article est visible (canaux)

| Nom du client | Nom de l'API | Visible par |
| --- | --- | --- |
| `centre-aide` | `HELP_CENTER` | Le public du centre d'aide |
| `agents` | `INTERNAL_AGENTS` | Les agents, dans l'Espace agents |
| `bots` | `EXTERNAL_CONNECTORS` | Les bots et connecteurs externes |

Avant de publier un article, demandez-vous qui doit le lire. Un article destiné à l'équipe seulement se publie avec `--canaux agents`.

Documentation Mindsay : [Langues et traductions](https://app.mindsay.io/fr/docs/3159-langues-et-traductions-comment-ca-marche) · [Les trois canaux de diffusion](https://app.mindsay.io/fr/docs/3157-les-trois-canaux-de-diffusion-le-detail) · [Groupes et règles d'accès](https://app.mindsay.io/fr/docs/3151-groupes-et-regles-d-acces-le-detail).
