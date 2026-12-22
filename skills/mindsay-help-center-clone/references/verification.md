# Vérifier le clone (API, côte à côte, dernière vérification)

**Quand lire** : après la dernière écriture, avant de dire « c'est fini ». La version complète des vérifications visuelles est dans le skill voisin `mindsay-help-center-design` (fichier `references/verifier.md`).

## Sommaire
- Contrôles par l'API
- Côte à côte dans Chrome
- Dernière vérification
- Ce qu'on rapporte

## Contrôles par l'API

- Nombre d'articles par rubrique, comparé au plan.
- **Nom dans Google** (le nom affiché dans les résultats de recherche) : `curl -s <accueil ou un article du centre> | grep -o '<title>[^<]*</title>\|og:site_name[^>]*'` doit montrer le nom du centre, **jamais celui de l'organisation**.
- Un article riche relu et comparé à sa source (types de nœuds, images servies par Mindsay).
- Diffusion : `GET /core/articles?baseId=…&channel=HELP_CENTER&status=PUBLISHED`.
- Le brouillon (ou la version) du centre se relit.

## Côte à côte dans Chrome

La page d'origine et le nouveau centre (adresse hébergée, page de démonstration ou aperçu du Studio) dans deux nouveaux onglets, avec un bandeau en haut au centre « Étape N — action » affiché sur l'onglet du nouveau centre (par un petit script de Chrome) à chaque étape. Comparer l'accueil, une rubrique, un article, la recherche, la largeur d'un téléphone. Chaque différence visible devient un écart.

## Dernière vérification

À faire après la dernière publication. Chaque ligne vient d'un défaut réel, visible seulement en défilant sur un grand écran :

- Le document publié est mis en cache 60 s par le navigateur : `fetch(<adresse du document>,{cache:'reload'})`, puis recharger, avant de juger un changement.
- Regarder **1024, 1700 et 375 px** ; à 1700, la colonne de texte d'un article fait 680 à 780 px.
- **Défiler de 5 crans** sur un long article : rien ne doit apparaître à travers la barre du fil d'Ariane (le fond de la barre du fil d'Ariane, `.mindsay-fil-barre`, doit être opaque).
- Aucun cadre ne court sur toute la hauteur d'une colonne : le cadre du sommaire va sur `.mindsay-sommaire > div`, pas sur `.mindsay-sommaire`.
- Lire l'adresse de destination (`href`) de chaque tuile et bouton (jamais seulement les regarder) ; une carte vers une page d'entrée affiche le bandeau de cette page.
- Une rubrique de plus de 25 articles reçoit une page d'entrée (skill `mindsay-help-center-design`, `references/design.md`) ; les plus petites gardent la page automatique.
- **Liens dans les articles** : lire chaque article par l'API et compter les liens par hôte. Un lien vers un autre article du centre ne s'écrit jamais en adresse complète : on utilise la marque de lien `link` au `href` `#/article/<uuid>` (rubrique : `#/section/<uuid>`), résolue dans le même onglet. Une adresse construite pour un autre centre devient une 404 une fois intégrée. Sauvegarder, réécrire, publier avec `{locales}`, relire, cliquer un lien pour de vrai.
- **Une requête par seconde au plus** sur le centre public. Pour un contrôle large, lire les articles par l'API.
- CSS sur mesure ≤ 100 Ko, alerte à 80 Ko.
- Une page source en 403/404 est un **écart à rapporter**, jamais à contourner.

## Ce qu'on rapporte

Quelles pages ont été regardées à quelles largeurs ; quelles phrases sont déduites des titres (à faire relire) ; ce qui n'a pas été testé.
