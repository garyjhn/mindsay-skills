# Les pièges

**Quand lire** : avant d'écrire du CSS ou un appel d'API, et dès qu'un résultat surprend. Trois tableaux : API et document · CSS · contenu et process.

## API et document
| On voit | Cause | Remède |
|---|---|---|
| `PUT draft` → `400 INVALID_ARGUMENT` | Le `GET` rend des `null` (`content`, `embed`, `files[].size`…) que le `PUT` refuse | Retirer les clés à `null` avant d'écrire |
| `PUT` → `400` avec des `<<ARTICLE:…>>` | Ids non résolus | Résoudre titre → id (§ 3 de `coder.md`) avant le `PUT` |
| `409` / `412` | Le brouillon a changé depuis la lecture (autre session, autre personne) | Relire, fusionner, renvoyer ; jamais renvoyer le même corps |
| Une tuile s'affiche en texte, sans lien | La cible est sous une mauvaise clé (`articleId`, `sectionId`) | `{kind:"article", article:"<id>"}`, `{kind:"section", section:"<id>"}`, `{kind:"page", page:"pg_…"}`, `{kind:"url", url}` |
| Lien interne mort sur une page sans contexte de centre | Le moteur ne sait pas construire l'adresse (aperçu) | Vérifier en ligne, pas seulement dans l'aperçu |
| `422 HELP_CENTER_PAGE_SLUG_RESERVED` / `_TAKEN` | Adresse réservée ou déjà prise | Voir la liste des adresses réservées (`studio.md` §10) |
| `403` en changeant l'icône d'une section | Droit absent pour cette clé | L'icône vient de la base : à changer dans l'interface, ou la masquer en CSS et la remplacer par une illustration |
| Les pages `/es/…` et `/pt/…` ne montrent pas le nouveau centre | Le Studio ne sert pas encore ces langues (voir `studio.md` §11) | Écrire les textes pour plus tard, ne pas promettre ces langues |
| Un centre hébergé « Pour qui » ne cible rien | Le profil vient du site hôte | Seulement en intégré |
| Titre de chaque page, `og:site_name` et JSON-LD au nom de l'**organisation** (le nom de l'organisation, pas celui du centre) | Référencement du centre vide | `PATCH …/seo` avec `seo.byLocale.<langue>.title` (voir `coder.md` §2) |
| La meta description de l'accueil reste « Guides et réponses à toutes vos questions. » malgré `seo…description` | Le moteur ne la reprend pas pour l'accueil (à relire à chaque version) | Le dire dans le rapport ; ne pas promettre |
| `/en/…` : blocs d'articles et de rubriques absents, pages de rubrique en 500 | La base n'a pas de contenu anglais (`servedLocale: fr` partout) | Vérifier les langues de la base avant de promettre ; écrire les textes en anglais reste inoffensif |
| « Article introuvable » sur une adresse `/fr/c/<id>/…` | La copie de test a été supprimée | Regarder le vrai centre `/fr/<adresse>/…` |
| Un bloc reste affiché vide dans le brouillon | Tous ses articles ou rubriques sont introuvables dans la base : la liste est retirée mais pas le bloc | Retirer aussi le bloc de `componentOrder` et des pages (l'exemple le fait ; `scripts/` du skill setup aussi) |

## CSS
| On voit | Cause | Remède |
|---|---|---|
| Publication refusée `CSS_OUT_OF_ROOT` | Un sélecteur d'une liste n'est pas préfixé (`a, b{}` avec `b` nu) | **Chaque** sélecteur commence par la racine ; un seul oubli annule la règle |
| `CSS_EXTERNAL_URL` | `url(data:…)`, adresse externe, ou `url("/gw/public/assets/…")` | `url("/public/assets/<uuid>")` d'un fichier du centre |
| Les icônes `mask` en `data:` ont disparu | Même cause | Utiliser un fichier téléversé, ou un dégradé |
| Un style n'a aucun effet | Le moteur écrit le style **en ligne** ou sa règle est plus forte | `!important` ; regarder l'inspecteur |
| Le composant ne prend pas le style | La classe vient du **`styleName`** (sans lui, aucune classe), pas du nom affiché | Donner un `styleName` explicite : minuscules, lettres, chiffres, tirets |
| Le menu de suggestions de la recherche est coupé | `overflow:hidden` sur le bandeau | `clip-path: inset(0 0 -420px 0)` + `z-index` |
| Le texte de la tuile est illisible sur la partie claire | Motif ou dégradé clair sous le texte | Texte sur la partie foncée ; estomper le motif de ce côté |
| Un fil d'Ariane est caché sous l'en-tête collant | Deux barres collantes en `top:0` | Le second prend `top: <hauteur du premier>` (à mesurer) |
| Le lien « Retour » de la page de rubrique est devenu un bandeau sombre | `.mindsay-retour` existe sur l'article **et** la rubrique | Cibler `.mindsay-article > .mindsay-retour` |
| La barre de recherche de la barre collante a un dégradé parasite | Sélecteur `:first-child` sur une structure qui change selon la page | Cibler la piste de progression par `div.absolute` : elle n'a **pas** de nom public (utilitaire Tailwind, fragile) ; relire à chaque version du Studio, ou renoncer à la styler |
| Le logo du pied de page est grisé | Le moteur le met à `opacity:.7` | `opacity:1 !important` |
| `filter: invert` écrase le logo en tache blanche | Le pictogramme et le texte sont du même blanc | Garder le logo en couleur sur une pastille blanche |
| Un gros blanc avant le premier titre de l'article | Marge haute du premier `h2` | `.hc-article-body > :first-child{margin-top:0}` |
| Les liens de l'en-tête passent sur 2 lignes sur mobile | Titre + liens trop larges | Masquer le titre sous 520 px, `white-space:nowrap`, `flex-wrap:nowrap` |
| Menu et fil d'Ariane qui ne collent pas au bon endroit | La hauteur de l'en-tête dépend du logo et du titre (à mesurer : elle change d'un centre à l'autre) | Mesurer (`getBoundingClientRect().height` de `.mindsay-entete` et `.mindsay-fil-barre`), puis `top` de la barre = en-tête, `top` du menu = en-tête + barre + 16 |
| Titres de menu coupés (« Créer votre premiè… ») | Largeur de menu 13 rem par défaut, et le moteur coupe le texte (`truncate`) | `.mindsay-menu{--mindsay-menu-largeur:17rem}`, puis `white-space:normal;overflow:visible;text-overflow:clip` sur `.mindsay-menu-section-titre > span.flex-1` et `.mindsay-menu-sous-section` |
| MAJUSCULES espacées dans le menu, le fil d'Ariane, le sommaire, le pied, le titre de rubrique | Styles du moteur | `text-transform:none !important;letter-spacing:normal !important` sur `.mindsay-menu *`, `.mindsay-fil-barre *`, `[class*="mindsay-sommaire"] *`, `.mindsay-pied *` et `.mindsay-page-titre` (le sommaire mobile a une autre classe) |
| Couture entre « Retour » et le bandeau de l'article | Deux fonds sur deux éléments | `.mindsay-article{position:relative}`, `.mindsay-retour{position:absolute;top:0;background:transparent}`, bandeau avec `padding-top` agrandi |
| Page lente, onglet figé | Animations infinies sur de grandes surfaces floues | Une seule animation lente, `will-change` inutile, `prefers-reduced-motion` |
| Un long rectangle bordé descend sur toute la hauteur à droite d'un article | Le cadre de la carte du sommaire est posé sur `.mindsay-sommaire`, qui est la **colonne** entière | Colonne sans cadre (`border:0 !important;background:transparent !important;padding:0 !important`), carte sur `.mindsay-sommaire > div` ; largeur via `--mindsay-colonne-largeur` |
| Le texte de l'article se voit à travers la barre du fil d'Ariane en défilant | Le moteur met `rgba(255,255,255,.85)` et un flou sur `.mindsay-fil-barre` | `background:#fff !important;backdrop-filter:none !important` |
| Tout est « serré » (texte de 570 px entre un menu et un sommaire) en mode intégré | La **page hôte** plafonne le centre (`max-width:1180px`) et le moteur laisse 32 px entre colonnes | Hôte à 1440 px ; `.mindsay-article-grille{gap:56px}`, `.mindsay-page-cadre{padding-left:32px;padding-right:32px}` |
| Une règle `R:has(…)` ne s'applique pas | La substitution du préfixe cherche « `R ` » (avec espace) ; `R:has(` reste nu | Remplacer `R:has(` par la racine suivie de `:has(` **avant** la substitution (fait par `scripts/preparer_css.py`) ; sert à habiller une page précise (`R:has(.mindsay-nom-pg-x) .mindsay-bandeau-titre::before`) |
| `400 … styleName: must match ^[a-z0-9-]{1,63}$` | Majuscule dans un `styleName` de composant ou de page | Tout en minuscules (`pg-livraison`, pas `pg-Livraison`) |
| Une page copiée par script a perdu le style de ses lignes de liste | Le filtre qui retire les règles « propres à la page » a aussi retiré celles contenant `grid-column` (elles portent la mise en page) | Copier depuis un bloc **déjà correct** , ne filtrer que `nth-child(...)::before/::after{content` et les `@media` |
| Une description sous une tuile `links` | Une tuile n'accepte que titre et icône | `::before` (étiquette) et `::after` (phrase) par `:nth-child(n)` : fragile si l'ordre change ; relire à chaque ajout de tuile |
| Compteurs de sous-rubriques invisibles dans le menu | Style en ligne `color: var(--mindsay-couleur-texte-discret)` | `.mindsay-menu-sous-section > span:last-child{color:… !important}` en pastille |
| Une règle écrite `R{ --variable: … }` (la racine seule) est refusée comme « hors racine » | `R` suivi d'un espace et d'un sélecteur est seul remplacé | `preparer_css.py` remplace aussi `R{` ; sinon écrire la racine en entier |
| Le lien du menu de la page courante n'a pas sa pastille | Le moteur marque le lien `aria-current="true"` (pas `"page"`) et son conteneur a un fond posé en ligne | Styler le lien lui-même : `.mindsay-menu-sous-section[aria-current]` |
| Les cartes d'une page de parcours n'ont ni numéro ni titre stylable | Le premier `span` de `.mindsay-carte-article` n'a pas de classe | Numéro et trait de liaison en `::before` / `::after` de la carte ; titre par `> span:first-child` |
| Sur téléphone, la dernière tuile reste seule sur sa ligne | 4 tuiles en 2 colonnes : 1 + 2 + 1 | La première et la quatrième tuile prennent `grid-column: span 2` sous 520 px |
| Les lignes d'une liste d'articles (« Pour aller plus loin ») se collent au bord et leurs bordures se doublent | Le moteur n'ajoute ni marge intérieure ni écart à la liste | `display:grid; gap:8px` sur `.mindsay-liste-articles` et `padding:14px 18px` sur chaque ligne |
| Une grille posée sur `.mindsay-blocs` ne met pas deux composants côte à côte | Les composants gèrent leur largeur eux-mêmes | Régler la mise en page du composant dans le document : `layout: {"width": "half"}` |
| Une liste d'articles en « cartes » s'affiche sur trois colonnes de force | Le moteur pose sa propre grille | `grid-template-columns: minmax(0,1fr) !important` sur `.mindsay-liste-articles` si l'on veut une colonne |
| Le bloc contact reste centré, titre au-dessus du bouton | Le moteur centre le contenu de `.mindsay-bloc-contact` | `display:flex !important; flex-direction:row !important; text-align:left !important` sur ce bloc |
| Un dégradé de tuile passe au violet alors que la marque est chaude | Les anciennes teintes d'une autre palette sont restées | Une seule famille de teinte : ne varier que la clarté et un écart de 25 à 50° (ici orange, rose, ocre) ; la tuile « calme » prend l'encre sombre de la marque |
| Le pied de page garde son gris | Les variables `--mindsay-pied-fond` et `--mindsay-pied-texte` n'agissent pas partout | Poser les variables et, en plus, une règle directe `!important` sur `.mindsay-pied` |

## Contenu et process
| On voit | Cause | Remède |
|---|---|---|
| Une rubrique du bloc vide ou absente | Section introuvable (nom traduit, ou rubrique sans article diffusé) | Utiliser le nom exact de la base ; vérifier la diffusion sur le Centre d'aide |
| Les parcours renvoient à un article en brouillon | Épinglé par titre sans vérifier | Ne chercher que `status=PUBLISHED` |
| Le centre « n'est pas à jour » après une écriture | Écrit en brouillon seulement | Publier (sur accord) ou regarder l'aperçu du Studio |
| Des noms de rubriques en majuscules anglaises | Ils viennent de la base | Les renommer demande de toucher la base (hors périmètre sans accord) |
| Mot de passe ou clé demandés dans le chat | — | Jamais : le profil `mindsay-api` se crée en masqué, ou la personne la saisit elle-même dans son gestionnaire de mots de passe |
| Test qui crée de vrais tickets par erreur | Formulaire de contact actif | Jamais d'e-mail ni de nom réel donné à un bot ; aucun envoi depuis un centre qui n'est pas à vous |
| La modification publiée n'apparaît pas | Document publié mis en cache 60 s par le navigateur | `fetch(url,{cache:'reload'})` puis recharger (`verifier.md` §7) |
| Des pages du site cloné répondent 403 « Unauthorized » alors que le reste s'ouvre | Droits par page sur le site source (le compte n'y a pas accès) | Ne pas contourner ; lister les cartes manquantes et demander les droits au propriétaire du site |
| Les liens placés dans les articles mènent à une 404 ou s'ouvrent dans un nouvel onglet | Importés avec une adresse écrite en dur (`/fr/<adresse>/article-…`, ou `/fr/c/<centre>/…`) | Utiliser le lien interne natif : `href` = `#/article/<uuid>` (ou `#/section/<uuid>`), résolu par le lecteur (`verifier.md` §7.11) |
| Des lectures du centre sont refusées pendant un contrôle | Trop de requêtes à la suite | Une requête par seconde au plus ; attendre quelques minutes |
| `publish` → 415 puis 400 | Il faut un corps JSON avec `locales` | `PUT …/publish {"locales":["fr"]}`, après `submit-review` |

