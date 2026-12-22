# Le Studio : ce qu'il sait faire, où le relire

**Quand lire** : avant de choisir un réglage, d'écrire un document ou du CSS, ou de promettre un design. Le Studio évolue vite : ce fichier dit **où vérifier** et ce qui était vrai à la dernière relecture.

Sommaire : 1 Les sources · 2 La documentation · 3 Le centre en ligne · 4 Deux modes · 5 La forme du document · 6 Composants · 7 Valeurs exactes · 8 Bandeau · 9 Classes publiques · 10 Pages personnalisées · 11 Traductions · 12 Règles du CSS · 13 Référencement · 14 Limites

## 1. Où vérifier ce que le Studio accepte

| Source | Ce qu'elle apprend |
|---|---|
| `mindsay-api/references/contract/core.yaml` | Les routes `/core/admin/help-centers/…` et les schémas `HelpCenterDocument…DTO` : champs, valeurs permises, plafonds |
| `mindsay-api/references/contract/public-names.ts` | Les classes CSS et les variables `mindsay-*`, les seules utilisables |
| `mindsay-api/references/contract/install-code.ts` | Le code d'installation du mode intégré |
| Le centre en ligne (§ 3) | Le balisage réel de chaque composant |
| La documentation (§ 2) | Le comportement attendu, en mots de produit |

Quand deux sources se contredisent, le comportement du centre en ligne l'emporte. `MINDSAY_CONTRACT_DIR` désigne un autre dossier de contrat, si vous en avez un plus récent. Variable utile : `--mindsay-menu-largeur` (13 rem par défaut ; 17 rem évite les titres de menu coupés), posée sur `.mindsay-menu`.

## 2. La documentation

- [Mettre en place votre centre d'aide avec le Studio](https://app.mindsay.io/fr/docs/4254-mettre-en-place-votre-centre-d-aide-avec-le-studio) : la vue d'ensemble.
- [Les composants du centre d'aide](https://app.mindsay.io/fr/docs/4258-les-composants-du-centre-d-aide-reference) : chaque composant et ses réglages.
- [Régler les pages de section, d'article et de recherche](https://app.mindsay.io/fr/docs/4259-regler-les-pages-de-section-d-article-et-de-recherche).
- [Personnaliser avec du CSS et du HTML](https://app.mindsay.io/fr/docs/4262-personnaliser-avec-du-css-et-du-html) : ce qui est permis.
- [Installer le centre d'aide intégré](https://app.mindsay.io/fr/docs/4260-installer-le-centre-d-aide-integre-sur-votre-site) et [cibler selon le visiteur](https://app.mindsay.io/fr/docs/4642-cibler-vos-composants-selon-le-visiteur-profils-et-pour-qui).

## 3. Le centre en ligne (le plus instructif)
Ouvrir un centre existant et **lire son DOM**. Le Studio imprime les noms publics dans `class` (`mindsay-…`) et `data-ms`.

```js
const t=(e,d=0)=>d>4?'':'  '.repeat(d)+e.tagName.toLowerCase()+'.'+[...e.classList].filter(c=>c.startsWith('mindsay')||c.startsWith('_')).join('.')+'\n'+[...e.children].slice(0,4).map(c=>t(c,d+1)).join('');
t(document.querySelector('.mindsay-centre'))
```
Lire l'accueil, une page d'article, une rubrique : trois lectures valent mieux que dix suppositions. Les `<a>` portent leurs classes ; les `style` en ligne sont écrasés par `!important`.

## 4. Deux modes, choisis à la création, définitifs
| | Hébergé | Intégré |
|---|---|---|
| Où | site d'aide complet à `app.mindsay.io/<langue>/<adresse>` (adresse provisoire `/<langue>/c/<id>`) | une zone dans une page de votre site : `<div data-mindsay-aide="<id>">` + `aide.js` |
| En-tête, pied, choix de langue | réglés dans le Studio (`chrome`) | **absents** : ceux de votre site |
| Accueil (bandeau, composants) | oui | oui |
| Pages intérieures | pleine page | dessinées dans la zone, mise en page imposée par le site hôte : à tester en réel |
| Pages personnalisées | `/<langue>/<adresse>/<slug>` | à vérifier en réel avant de promettre |
| CSS | oui | oui, dans un shadow root ; `position: sticky` se mesure sur la page hôte (à éviter) |
| Largeur et fond | libres | réglage `embed.width` (`narrow`, `standard`, `full`) |
| Un composant seul dans une page | non | oui (`data-mindsay-bloc`) |
| Profil du visiteur (« Pour qui ») | ne cible rien (le profil vient du site) | oui, si votre site transmet le profil : [documentation](https://app.mindsay.io/fr/docs/4642-cibler-vos-composants-selon-le-visiteur-profils-et-pour-qui) ; à tester en réel |
| Sites autorisés | — | le centre n'apparaît que sur les origines listées |

Conséquence : en intégré, concevoir **l'accueil et les composants** ; ne pas compter sur un en-tête collant ni sur un pied sombre.

## 5. La forme du document
`GET /core/admin/help-centers/{id}/draft` rend `{ revision, document }`. `schemaVersion: 2` est obligatoire à l'écriture. Clés :
- `theme` : `tokens` (`primary, accent, bg, text, textSecondary, textMuted, border, heroBg, heroText, fontHeading, fontBody, cardStyle`), `radius` 0 à 24, `fonts` (4 fichiers WOFF2 au plus, `file:<fil_id>`) ou un nom de la liste du Studio, `source: "own"`.
- `chrome` (hébergé) : `header` (`logoUrl, title, links[5], cta`), `footer` (`logoUrl, description, columns[4], social, copyright`).
- `pages` : `home` (`hero`, `components`), `custom[]` (§10), `internal` (`section`, `article`, `search`, `top`, `homeHero`, `breadcrumbSearch`, `breadcrumbSticky`, `breadcrumbPlacement`, `backLink`…). Le menu de gauche : accordéon, section ou aucun ; sommaire, date, « Voir aussi », emplacements « sous l'article » et « colonne ».
- `components` : dictionnaire `blc_… → composant` ; `componentOrder` : la liste de tous les ids.
- `files[]` : `{ id: "fil_<uuid sans tirets>", name, kind: image|icon|font, url }`.
- `code` : `{ css }` (le JavaScript est refusé).
- `texts` : `{ en: { "<clé pointée>": "texte" } }` ; le français est la valeur écrite dans le document.
- `embed` (intégré) : `{ width, background }`.

## 6. Les dix composants (`type`)
| `type` | Réglages utiles | Notes |
|---|---|---|
| `links` | `display` tiles / tabs / button ; `columns` 1 à 4 ; `items[]` `{id, kind, title, <cible>, icon, iconHover}` (`kind` : article, section, page, url) | 12 liens au plus ; `icon` = id `fil_…` ; la cible sous **sa propre clé** |
| `articles` | `mode` manual / auto ; `pins[] {articleId}` ; `sort` default / recent / popular ; `count` 1 à 12 ; `style` list / card / faq ; `title` ; `hideEmpty` | pas de filtre par rubrique ; 50 épinglés au plus |
| `sections` | `style` classic / compact ; `columns` 1 à 4 ; `media` icons / none ; `sectionIds[]` ; `sectionClick` ; `expand` | l'icône de chaque rubrique vient de la base (non modifiable ici) |
| `search` | `title`, `placeholder`, `button`, `buttonLabel`, `suggestFolders` | une barre de recherche dans une page |
| `content` | `title`, `text`, `button`, `url`, `bg` none / tint / primary | texte + bouton |
| `message` | `text`, `level` info / urgent, `place` inline / top / popup, `btn`, `url` | un message « urgent » s'affiche en haut des pages qui le placent |
| `contact` | `channels[4] {label, icon, href, hours}`, `style` | `https://`, e-mail ou numéro |
| `feedback` | `buttons`, `reasons`, `title` | « Cet article vous a-t-il aidé ? » |
| `separator` | `text` | |
| `html` | `html` | nettoyé (ni script, ni `<style>`) |

Chaque composant porte aussi `name`, `styleName`, `layout` (`width`, `background`…), `period`, `audience`. **`styleName` est le seul moyen d'avoir la classe `mindsay-nom-<styleName>`** : sans lui, aucune classe n'est posée. Motif `^[a-z0-9-]{1,63}$` : un accent ou une espace est retiré, pas remplacé.

## 7. Valeurs exactes (celles que le contrat et le moteur attendent)
| Réglage | Valeurs |
|---|---|
| `embed.width` | `narrow`, `standard`, `full` (jamais en français) ; `embed.background` : une couleur |
| `articles.style` | `list`, `card` (le contrat écrit `cards`, le moteur accepte les deux), `faq` |
| `links.display` | `tiles`, `tabs`, `button` |
| `message.level` / `place` | `info`, `urgent` / `inline`, `top`, `popup` |
| `contact.channels[].href` | `https://…`, `mailto:…` ou `tel:…` (l'outil de brief du skill `mindsay-help-center-setup` convertit un e-mail ou un numéro) |
| `pages.internal.breadcrumbPlacement` | `bar` (barre au-dessus) ou `column` (dans la colonne) ; `breadcrumbSticky` : booléen |
| Plafonds du Studio | 200 composants, 50 pages (accueil comprise), 100 Ko de CSS, 12 liens par composant, 50 épinglés, 4 canaux de contact, 5 liens d'en-tête, 4 colonnes de pied : relire `core.yaml` avant de les citer |

## 8. Le bandeau (`hero`)
`title, subtitle, align, bgType (none, color, image), bgImage, minHeight (le Studio plafonne à 600, le moteur accepte plus), textSize (SM, MD, LG, XL), showSearch, placeholder, examples[≤6], examplesLabel, searchSize, searchRadius, searchButton, suggestFolders`. Le moteur pose **en ligne** la taille du titre, la largeur de la recherche et `minHeight` : le CSS règle les éléments, pas ces variables.

## 9. Les classes publiques (le matériau du CSS)
Racine : `.mindsay-centre[data-card][data-mode]`. La liste exacte est dans `public-names.ts`. Familles :
- **Page** : `mindsay-entete` (+ `-liens`, `-lien`, `-langues`), `mindsay-marque`, `mindsay-logo`, `mindsay-bandeau` (+ `-titre`, `-sous-titre`), `mindsay-recherche` (+ `-champ`, `-loupe`, `-exemples`, `-exemple`, `-zone`), `mindsay-suggestions`, `mindsay-blocs`, `mindsay-bloc` (+ `--liens`, `--articles`, `--sections`, `-titre`), `mindsay-nom-<styleName>`, `mindsay-pied` (+ `-logo`, `-titre`, `-colonne`, `-sections`, `-reseaux`), `mindsay-copyright`.
- **Composants** : `mindsay-liens`, `mindsay-lien` (+ `-titre`, `-fleche`, `-image`), `mindsay-liste-articles`, `mindsay-lien-article` (+ `-titre`, `-fleche`, `-date`), `mindsay-carte-article` (+ `-description`), `mindsay-cartes-sections`, `mindsay-carte-section` (+ `-icone`, `-nom`, `-nombre`).
- **Pages intérieures** : `mindsay-fil-barre` (barre collante ; `data-place="colonne"` dans la colonne ; contenu : `mindsay-fil-barre-contenu`), `mindsay-fil`, `mindsay-menu` (+ `-section-titre`, `-sous-section`, `aria-current`), `mindsay-article` (+ `-titre`, `-chapeau`, `-texte`), `mindsay-retour`, `mindsay-sommaire`, `mindsay-page-cadre`, `mindsay-page-titre`, `mindsay-page-icone`, `mindsay-groupe-articles`, `mindsay-pagination-*`.
- **Jamais** une classe qui commence par `_` ni une utilitaire Tailwind : elles changent sans prévenir. Seule exception sans nom public : la piste de progression de lecture du fil d'Ariane (`div.absolute`), fragile : à relire à chaque version du Studio. Les variables `--mindsay-*` sont la voie propre pour les réglages globaux.

## 10. Les pages personnalisées
`pages.custom[]` : `{ id: "pg_<1 à 40 caractères alphanumériques>", name, slug, parent, tag, styleName, seo, hero, components[] }`. `slug` : un segment `^[a-z0-9]+(-[a-z0-9]+)*$`, unique, jamais `s`, `section`, `article`, `search`, `md`, `share-card`, `home`, `sitemaps`, `llms.txt`, ni un nombre seul, ni un nombre suivi d'un tiret (`12-retours`), ni commençant par `article-` ou `section-`. Adresse en ligne : `/<langue>/<adresse du centre>/<slug>`. Un lien vers elle : `{ kind: "page", page: "pg_…" }` (`"home"` pour l'accueil). Les composants d'une page sont aussi listés dans `componentOrder`.

## 11. Traductions (`texts`)
Clés pointées, par langue : `pages.home.hero.title`, `…subtitle`, `…placeholder`, `…examples.0`, `…examplesLabel` ; `pages.custom.<pg_id>.hero.title|subtitle` ; `components.<blc_id>.settings.title` ; `components.<blc_id>.settings.items.<lnk_id>.title` ; `chrome.header.title`, `chrome.header.links.<id>.label`, `chrome.footer.description`, `chrome.footer.columns.<id>.title`, `chrome.footer.links.<id>.label`. Les titres d'articles et noms de rubriques viennent de la base, déjà traduits. Les visiteurs ne voient que les langues que le Studio sert ([langues du centre d'aide](https://app.mindsay.io/fr/docs/4263-referencement-et-langues-du-centre-d-aide)) ; écrire les autres reste inoffensif.

## 12. Ce que le CSS a le droit de faire (`cssProblem`)
- 100 Ko au plus ; **chaque sélecteur** commence par `.mindsay-centre` (un seul sélecteur non préfixé dans une liste fait tout refuser).
- Pas de `@import`, pas de `<` hors commentaire, pas d'antislash hors chaîne.
- Règles @ permises : `@media`, `@supports`, `@container`, `@font-face`, `@keyframes`.
- `url()` seulement vers **un fichier du centre** : `url("/public/assets/<uuid>")` (jamais `/gw/public/assets/…`, ni adresse externe, ni `data:`).
- Erreurs à la publication : `CSS_OUT_OF_ROOT`, `CSS_EXTERNAL_URL`, `HELP_CENTER_FILE_REFUSED` (SVG illisible), `HELP_CENTER_PAGE_SLUG_TAKEN` / `_RESERVED`.

## 13. Le référencement (nom dans Google), hors du document
`GET` / `PATCH /core/admin/help-centers/{id}/seo` (`HelpCenterSeoSettingsDTO`). Corps du PATCH : `{"seo": {"byLocale": {"fr": {"title": "≤ 60", "description": "≤ 300, 160 affichés"}}}, "searchEngineIndexing": bool, "faviconUrl": "https://…", "shareImageUrl": "https://…"}`. Champ absent = gardé ; `""` ou `null` = effacé (retour au défaut) ; langue hors de la base → 400 ; effet immédiat, sans republier. Le `title` est ajouté après le titre de chaque page (`Article | <title>`), posé en `og:site_name` et dans le JSON-LD. **Vide, le centre prend le nom de l'organisation.** À la dernière relecture, la meta description de l'**accueil** restait la phrase générique : à dire, pas à promettre. Image de partage par défaut : une carte Mindsay générique.

## 14. Limites à connaître avant de promettre un design
- Pas de bascule clair/sombre pour le visiteur ; pas d'alerte de contraste (d'où `scripts/contraste.py`).
- Polices : 4 fichiers WOFF2 de 500 Ko, **pas d'axe de graisse** : le gras est un fichier à part, déclaré comme sa propre famille. Les polices de la liste ne se chargent pas dans un centre intégré ni sur l'accueil hébergé : pour une typographie sûre, envoyer les fichiers.
- Le bandeau n'a ni interrupteur ni position d'image ; une image couvre tout le bandeau.
- L'icône d'une rubrique vient de la base : la clé d'API ne peut pas la changer (403).
- Un composant « articles » n'a pas de filtre par rubrique : épingler à la main. Les règles « selon la page du site » sont réglables mais peuvent ne pas être appliquées : relire le moteur.
- Une base non traduite : le centre ne montre que ce que la base a dans la langue (blocs d'articles et de rubriques absents, pages de rubrique en erreur) : lire les langues de la base avant de promettre.
- Pas de favicon ni d'image de partage dans le Studio lui-même (voir §13 pour l'API).
