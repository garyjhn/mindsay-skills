# Lire le site et recréer le contenu (plan, base, rubriques, articles)

**Quand lire** : à l'étape « Lire tout le site dans un plan » puis « Contenu ». Pas utile pour un clonage « centre seulement ».

## Sommaire
- Correspondance site → Mindsay
- Lire le site dans un plan
- Base, rubriques, dossiers
- Articles, images, liens
- Traductions et placements
- Publier et diffuser

## Correspondance site → Mindsay

| Sur le site d'origine | Dans Mindsay |
| --- | --- |
| Rubrique de premier niveau | Rubrique (section) |
| Sous-rubrique | Dossier : article avec `isFolder: true` dans sa rubrique (`parentId` pour les niveaux plus profonds) |
| Article | Article dans sa première rubrique (`sectionId`, `parentId` = son dossier) |
| Même article dans d'autres rubriques | Un seul article **placé** dans les autres, jamais une copie |
| Ordre des pages | `position`, comme sur le site |

## Lire le site dans un plan

Parcourir chaque rubrique et chaque page d'article (avec Chrome si une page est refusée ou vide). Garder par article : adresse, titre, description (méta ou chapeau), HTML du corps, adresses des images, chaque rubrique qui le liste, son adresse dans chaque langue retenue. Écrire le fichier plan (dans `$HOME/.claude/mindsay/runs/<chantier>.plan.json`, modèle : `examples/plan-maison-lumen.json`), puis une ligne : `N rubriques · N sous-rubriques · N articles · N placés · N images · langues …`. Avec `--plan-only`, on s'arrête là.

Un mur anti-robot ou un CAPTCHA (le test « je ne suis pas un robot ») : s'arrêter, le dire, ne jamais le résoudre. Une page qui répond 403/404 est un **manque à rapporter**, jamais à contourner.

## Base, rubriques, dossiers

1. **Base** : `step base POST /core/bases` (`name` = nom, `icon` = icône, obligatoires ; `defaultLanguage` = langue par défaut du site), puis `step base-languages PUT /core/bases/{baseId}/languages` avec `languages` = toutes les langues retenues, `defaultLanguageMode: INDEPENDENT`, `defaultTranslationMode: MANUAL` (on copie les traductions du site ; la traduction automatique les écraserait).
2. **Rubriques** : `POST /core/bases/{baseId}/sections` (`name`, `description`, `icon`), dans l'ordre du site (sinon `PUT /core/bases/{baseId}/sections/reorder`) ; autres langues : `PUT /core/sections/{sectionId}/translations/{langue}`.
3. **Dossiers** : `POST /core/articles` avec `isFolder: true`, `title` (120 au plus) et `description` (160 au plus), sans `content` ni `tags`. Autres langues : `PUT /core/articles/{id}/translations/{langue}`. Un dossier s'écrit directement dans sa version en ligne : on ne le fait jamais passer par la relecture, la publication ni la diffusion.

## Articles, images, liens

`POST /core/articles` (`sourceLocale`, `sectionId`, `parentId`, `title`, `description`, `content`).
- **Corps** : seulement les nœuds et attributs du catalogue `article-schema.json`, dans le dossier que donne `hc_clone.py --run <chantier> contrat` (liste fermée : tout autre bloc est refusé). Texte simple : markdown puis `md2tiptap`. Tableaux, encadrés, étapes, onglets et vidéos : `md2tiptap.convert` du skill `mindsay-knowledge-base`, dont la syntaxe est dans son fichier `references/blocs.md`.
- **Images** : créer l'article d'abord, `article-image` chaque image, puis l'insérer comme nœud **bloc** `{"type": "image", "attrs": {"src": "<url rendue>", "alt": "…"}}` (jamais dans un paragraphe) et `step article-body:<url> PUT /core/articles/{id}`. Ne jamais garder les liens d'image du site d'origine.
- **Liens entre articles du site** : vers l'article cloné, une fois les deux créés. Un lien interne ne s'écrit jamais en adresse : marque `link` dont le `href` vaut `#/article/<uuid>` (rubrique : `#/section/<uuid>`).

## Traductions et placements

- Traductions : `step article-tr:<url>:<langue> PUT /core/articles/{id}/translations/{langue}` pour chaque langue retenue que l'article a sur le site (même corps que l'article).
- Placements : `step placement:<url>:<rubrique> PUT /core/articles/{id}/placements/{sectionId}`.

## Publier et diffuser

Publier un article, c'est le rendre visible ; diffuser, c'est choisir où il apparaît (`HELP_CENTER` = le centre d'aide, `INTERNAL_AGENTS` = les conseillers, `EXTERNAL_CONNECTORS` = les connecteurs vers d'autres outils).

Chaque article (pas les dossiers), parents avant enfants : `publish publish:<url> <id> HELP_CENTER,INTERNAL_AGENTS,EXTERNAL_CONNECTORS <toutes ses langues>`. Une langue sans contenu reste hors ligne et est rapportée (code de sortie 1), jamais cachée. Publier est une écriture visible : seulement après le « Lancer ».
