# Phase 6 : vérifier (comme un visiteur pressé et un directeur artistique exigeant)

**Quand lire** : après chaque écriture, et une dernière fois (§ 7) avant de dire « c'est fini ». Sommaire : 1 Où regarder · 2 Grille minimale · 3 Sondes · 4 Défauts · 5 Regard critique · 6 Rapport honnête · 7 Dernière vérification

On ne dit « c'est bon » qu'après avoir **regardé le vrai rendu**. Trois tours de correction au plus avant de montrer ; ensuite on montre.

> **Contrôle poussé** : pour ouvrir, cliquer, mesurer et comparer à une maquette comme un utilisateur très exigeant, avec un rapport classé *bloquant / important / détail*, utiliser le skill `mindsay-help-center-review`. Ce fichier-ci donne la vérification que fait soi-même l'auteur du design ; le skill de contrôle la refait d'un œil neuf.

## 1. Où regarder
- **Le centre en ligne ou le brouillon** dans un navigateur piloté (`chrome-devtools` : `new_page`, `resize_page`, `emulate`, `take_screenshot`, `evaluate_script`). L'extension « Claude in Chrome » a figé sur un CSS riche en animations et en flous : en cas de « tool did not respond », passer à `chrome-devtools` ou vérifier le HTML avec `curl`.
- Le centre hébergé répond à `https://app.mindsay.io/<langue>/<adresse>` ; un brouillon se voit dans l'aperçu du Studio (`/fr/help-center-studio/<id>/…`) ou après une publication sur un **centre de test** (dupliquer le centre, publier la copie, supprimer ensuite).
- Recharger **sans cache** après chaque écriture.

## 2. Ce qu'il faut ouvrir (la grille minimale)
| Page | Bureau 1440 | Mobile 390 | Anglais |
|---|---|---|---|
| Accueil | oui | oui | oui |
| Une page de parcours | oui | oui | oui |
| Un article (début, milieu, fin) | oui | oui | |
| Une page de rubrique | oui | | |
| Un article avec sommaire | oui | | |
| Recherche : taper « use case » | oui (menu visible) | | |
| Le pied de page | oui | oui | |
Mobile : `emulate` avec `390x844x2,mobile,touch`. Penser à rétablir `1440x900x1` après.

## 3. Sondes utiles
```js
document.documentElement.scrollWidth - innerWidth            // doit valoir 0 : aucun débordement horizontal
getComputedStyle(document.querySelector('.mindsay-pied-logo')).opacity   // 1 attendu
[...document.querySelectorAll('.mindsay-nom-je-veux .mindsay-lien-titre')].map(e=>e.textContent.trim())   // les textes réels
```
Taper dans la recherche pour voir les suggestions : renseigner l'`input` avec le setter natif puis envoyer l'évènement `input`, attendre 1,5 s, mesurer `.mindsay-suggestions`. Les liens : `curl -s -o /dev/null -w "%{http_code}"` sur chaque page créée, en `fr` et `en`.

Titres et nom du site (après publication ou sur la copie publiée) :
```bash
curl -s https://app.mindsay.io/<langue>/<adresse> | grep -o '<title>[^<]*</title>\|og:site_name[^>]*\|"WebSite[^}]*name[^,]*'
curl -s https://app.mindsay.io/<langue>/<adresse>/article-<id> | grep -o '<title>[^<]*</title>'
```
Le nom du centre est attendu, **jamais** celui de l'organisation. Même contrôle en anglais : `curl -s -o /dev/null -w '%{http_code}'` sur une page de rubrique `/en/…` (500 si la base n'a pas d'anglais).

## 4. Défauts à chercher activement
- Texte qui touche un bord ; titre qui déborde à 390 px ; retours à la ligne laids (« pouvons-/nous »).
- Texte clair sur zone claire d'un dégradé (tuile du bas, motifs qui passent sous le texte).
- Un menu ou un survol **coupé** par un parent (`overflow:hidden`).
- Une barre collante qui en recouvre une autre (mesurer les hauteurs).
- Une règle prévue pour l'article qui change la page de rubrique (classe partagée).
- Un logo trop pâle (opacité) ou illisible sur fond sombre.
- Une langue qui montre du français mélangé à de l'anglais (traductions manquantes des composants créés).
- Un lien mort : tuile dont la cible est mal écrite (le texte s'affiche mais ne mène nulle part).
- Du texte en **majuscules espacées** que le moteur ajoute (menu, fil d'Ariane, sommaire, pied, titre de rubrique) : `text-transform:none` ; sonde : compter les éléments dont `getComputedStyle(e).textTransform==='uppercase'`.
- Une couture visible entre la ligne « Retour » et le bandeau d'un article (deux fonds différents) ; titres de menu coupés en « … ».
- Un bloc qui **disparaît en anglais** : base non traduite (`hideEmpty`), à dire, pas à cacher.
- Mouvement réduit : désactiver (`emulate prefersReducedMotion: reduce`) et regarder.

## 5. Regarder en critique, pas pour se rassurer
Ouvrir les captures en grand. Se demander : si je plisse les yeux, quelles zones je vois ? Quelle est la première chose que mon œil prend ? Est-ce la recherche ? Si une zone est plus lourde que la recherche, la calmer. Si tout est calme, ajouter **un** point d'attention, pas dix.

## 6. Rapporter l'état honnêtement
Lister ce qui a été **vérifié** (pages, tailles, langues) et ce qui **ne l'a pas été** (survol à la souris, ES/PT, mode intégré en réel…). Ne pas écrire « testé » sans cette liste.

## 7. Dernière vérification (à faire après la **dernière** publication, avant de dire « c'est fini »)
Chaque ligne vient d'un défaut réel, vu sur un centre déjà livré : on ne le voit qu'en défilant sur un grand écran. Tout se fait sur le centre **publié**, pas sur le brouillon.

1. **Cache** : le document publié reste 60 s dans le navigateur (`cache-control: public, max-age=60`). Avant de juger : `await fetch(<url du document>,{cache:'reload'})` (l'adresse est dans `performance.getEntriesByType('resource')`, `/aide/v1/f/<id>.html?lang=…&p=…`), puis recharger. Un rendu « inchangé » après une publication est d'abord un cache.
2. **Trois largeurs** : 1024, **1700** (grand écran) et 375. À 1700, la colonne de texte d'un article doit faire **680 à 780 px** ; plus étroit = « serré ». Si ce n'est pas le cas, regarder la **page hôte** (démo) : un `max-width:1180px` sur son conteneur plafonne tout le centre. Mettre 1440 px.
3. **Défiler de 5 crans** sur un article long (pas seulement le haut de page) : rien ne doit passer **sous** une barre collante. Sonde : `getComputedStyle(document.querySelector('.mindsay-fil-barre')).backgroundColor` doit être opaque (`rgb(…)`, pas `rgba(…,.85)`) ; sinon `background:#fff !important` et `backdrop-filter:none`.
4. **Aucune boîte qui court sur toute la hauteur** : un cadre posé sur un conteneur de colonne (le **sommaire** : la colonne est `.mindsay-sommaire`, la carte est `.mindsay-sommaire > div`). Sonde : lister les éléments à bordure visible dont la hauteur dépasse la moitié de la page.
5. **Espaces** : `gap` de `.mindsay-article-grille` ≥ 48 px, `padding` latéral de `.mindsay-page-cadre` ≥ 32 px, menu ≥ 17 rem (titres entiers, sans « … »). Le moteur laisse 32 px et 24 px : c'est trop serré à côté d'un menu foncé.
6. **Chaque tuile et chaque bouton mène quelque part** : lire les `href` du DOM (`.mindsay-lien`, `.mindsay-lien-article`), pas seulement regarder. Une carte vers une **page d'entrée** doit afficher le bon bandeau (`.mindsay-bandeau-titre`).
7. **Grosses rubriques** : compter les articles par rubrique. Au-delà d'environ 25, la page automatique est une liste en vrac : prévoir une **page d'entrée** (`design.md`, « Page d'entrée d'une grosse rubrique »). En dessous, ne pas en faire.
8. **Poids du CSS** : lire `len(css)` après substitution. Limite 100 Ko ; **alerte à 80**. Chaque page d'entrée copiée à la main coûte ~11 Ko : factoriser avant d'en ajouter une quatrième.
9. **Sources inaccessibles** : un lien du site cloné en 403/404 est un **manque à rapporter**, jamais à contourner ni à remplacer par un lien vide (carte absente, dite dans le rapport).
10. **Rapport honnête** (§ 6) : écrire quelles pages ont été regardées à quelles largeurs, quelles phrases sont **déduites des titres** (à faire relire), et ce qui n'a pas été testé.
11. **Liens internes DANS les articles** (le défaut le plus gênant pour un lecteur). Lire le contenu de **chaque** article par l'API (lecture seule) et compter les liens par hôte. **Un lien interne ne s'écrit jamais en dur** (ni `app.mindsay.io/fr/<adresse>/…`, ni `/fr/c/<centre>/…`) : on utilise la **fonctionnalité de liens internes**, c'est-à-dire la marque `link` dont le `href` est `#/article/<uuid>` (rubrique : `#/section/<uuid>`). Le lecteur la résout vers la bonne page, **dans le même onglet**, et Mindsay peut détecter les liens cassés et les rétroliens. Réécrire après **sauvegarde** de chaque article, puis `PUT` + `submit-review` + `publish {locales}` : le statut et les canaux ne bougent pas. Écarter les articles qui ont déjà un **brouillon en attente**. Relire tout derrière : zéro lien en dur, zéro lien mort. Vérifier un vrai clic (même onglet).
    **Base multilingue** (exemple : fr/en/es/pt) : réécrire **chaque langue séparément**, jamais en bloc. Par langue L : `PUT` de la facette (`/articles/{id}` pour la langue d'écriture, `/articles/{id}/translations/{L}` sinon) → `submit-review` de **cette** langue (`…/translations/{L}/submit-review`) → `PUT /articles/{id}/publish {"locales":["L"]}`. Ne **jamais** publier sans `locales` ni par `translations/{L}/publish` : en mode « Liées » cela met en ligne les autres langues, brouillons compris. Lire la réponse : `translationRequestedLocales`/`translationDeferredLocales` doivent être vides (sinon une traduction automatique est partie) ; le script s'arrête au premier cas. Écarter l'article entier si une langue est en brouillon, en relecture ou archivée. Lire le statut **par langue** (`locales[].status`), pas celui de l'article. Faire un inventaire en lecture seule d'abord, puis un test sur un article à 4 langues.
12. **Une requête par seconde au plus** sur le centre public. Pour un contrôle large, lire les articles par l'API.
