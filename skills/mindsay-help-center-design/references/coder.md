# Phase 5 : coder (document, CSS, fichiers, pages, traductions)

**Quand lire** : au moment d'écrire dans Mindsay (créer le centre, enregistrer le brouillon, envoyer des fichiers, écrire le CSS, les pages de parcours, les traductions). Avant, lire `studio.md` (formes et valeurs) ; pendant, garder `pieges.md` ouvert.

Sommaire : 1 Environnement · 2 Créer le centre, lire et écrire le brouillon (2bis nom dans Google, rendre joignable) · 3 Identifiants · 4 Fichiers · 5 Composants et pages · 6 CSS (`scripts/preparer_css.py`) · 7 Traductions · 7bis Voir le rendu sans publier · 8 Boucle de travail

Principe : **le document est une donnée, le CSS est une feuille, les fichiers sont des objets du centre**. On garde le tout dans un dossier de travail (`document.json`, `style.css`, `icons/`) et un petit script qui écrit. L'exemple complet et générique est dans `examples/maison-lumen/` (document, CSS, icônes, script d'écriture en brouillon).

## 1. Environnement
- Profil `mindsay-api` de l'organisation : `~/.claude/mindsay/<nom>.env` (à créer une fois, voir le skill `mindsay-api`, étape 0 ; la clé ne passe **jamais par le chat**). Lancer avec `MINDSAY_PROFILE="$HOME/.claude/mindsay/<nom>.env" python3 script.py`. `python3 scripts/preflight.py` vérifie que tout est en place.
- Les appels passent par `mindsay-api` (`kb.call(méthode, chemin, corps)`) et par `mindsay-help-center-clone/scripts/hc_clone.py`, qui sait écrire de façon reprenable et poser `If-Match` :
```python
import sys, os, json
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # ce skill ; hc_clone.py est dans le skill frère
sys.path.insert(0, os.path.join(SKILL_DIR, "..", "mindsay-help-center-clone", "scripts"))
sys.argv = ["hc_clone.py", "--run", "<nom-du-chantier>", "noop"]      # le journal de reprise est ~/.claude/mindsay/runs/<nom>.json
import hc_clone; kb = hc_clone.kb
```
- Dire à l'utilisateur sur quelle organisation tu écris (`kb.GATEWAY` contient `app.mindsay.io` = production).

## 2. Créer le centre, lire et écrire le brouillon
```python
C = kb.step("centre", "POST", "/core/admin/help-centers", {"name": "Centre d'aide X", "mode": "HOSTED"})   # ou EMBEDDED : définitif
kb.step("centre-base", "PATCH", f"/core/admin/help-centers/{C}", {"baseId": "<id de la base>"})            # la base doit avoir des articles diffusés sur le Centre d'aide

st, d = kb.call("GET", f"/core/admin/help-centers/{C}/draft")        # {"revision": N, "document": {...}}
doc = d["document"]
# … modifier doc …
code, out = hc_clone._call_if_match("PUT", f"/core/admin/help-centers/{C}/draft", d["revision"], doc)   # 200 = brouillon sauvegardé
rev = out["revision"]
code, out = hc_clone._call_if_match("POST", f"/core/admin/help-centers/{C}/publish", rev, None)          # EN LIGNE. Seulement sur accord.
# retirer : POST …/unpublish ; supprimer un centre de test : DELETE /core/admin/help-centers/{C} (204, versions et fichiers compris)
```
Routes utiles (vérifiées dans `contracts/core.yaml`) : `GET …/versions` et `POST …/versions/{n}/restore` (revenir à une version publiée) ; `POST …/duplicate` (corps `{}` : une copie du centre, **idéale pour essayer un design sans toucher l'original**) ; `GET …/files`, `DELETE …/files/{fileId}` ; `PATCH …/{id}` (nom, base).
- `If-Match` est obligatoire (la révision du brouillon lu). 409/412 = brouillon changé entre-temps : relire, ne jamais renvoyer tel quel.
- **Avant d'écraser un centre qui existe, le sauvegarder** (`GET draft`, `GET …/versions`) dans le dossier du projet.
- Un `GET` rend des `null` (`content`, `embed`, `files[].size`…) que le `PUT` refuse (`400 INVALID_ARGUMENT`) : retirer les clés à `null` avant d'écrire.
- Un document publié a un numéro de version (`{"number": 25, "state": "PUBLISHED"}`) : le noter dans le rapport.

### 2bis. Nom dans Google (à faire avant de montrer, sans publier)
```python
kb.call("GET", f"/core/admin/help-centers/{C}/seo")     # à sauvegarder dans le dossier du projet
kb.call("PATCH", f"/core/admin/help-centers/{C}/seo", {"seo": {"byLocale": {"fr": {"title": "Aide Maison Lumen", "description": "Une phrase factuelle."}}}})
```
Sans cela, le centre dit le nom de l'**organisation** partout (titre de chaque page, `og:site_name`, JSON-LD). Une langue que la base ne sert pas → 400. Vérification après publication : `curl -s <page> | grep -o '<title>[^<]*</title>\|og:site_name[^>]*'`. Voir `studio.md` §13.

### Rendre le centre joignable (sans cela, le centre existe mais personne ne le voit)
- **Hébergé** : donner une adresse avec `PATCH /core/admin/help-centers/{id}` `{"subdomain": "mon-entreprise"}` (3 à 63 caractères, forme d'un nom de domaine ; `409 DUPLICATE_RESOURCE` si prise ; `409 HELP_CENTER_ADDRESS_LOCKED` si l'ancien portail en ligne l'utilise). Tant qu'il n'y en a pas, le centre se voit à l'adresse provisoire `/<langue>/c/<id>`.
- **Intégré** : `PATCH` avec `embedAllowedOrigins` (liste d'origines `https://site.fr`, `https://*.site.fr` : le centre ne s'affiche que sur ces sites), `helpPageUrl` (l'adresse complète de la page du site qui porte le centre) ; puis le code d'installation à donner à l'équipe du site :
  ```html
  <div data-mindsay-aide="<id du centre>"></div>
  <script async src="https://app.mindsay.io/aide/v1/aide.js"></script>
  ```
- **Limites** : 20 centres par organisation, copies comprises (`409 HELP_CENTER_LIMIT_REACHED`) ; `duplicate` ne copie ni l'adresse ni `helpPageUrl`. Supprimer un fichier encore utilisé répond `409` sans confirmation ; `versions/{n}/restore` ne demande pas `If-Match`.

## 3. Les identifiants qui n'existent qu'une fois la base lue
```python
st, secs = kb.call("GET", f"/core/bases/{BASE}/sections")                                   # nom -> id de rubrique
st, r = kb.call("GET", f"/core/articles?baseId={BASE}&status=PUBLISHED&size=100&page=0")   # content[] {id, title}, totalPages
```
Épingler un article = `{"articleId": "<uuid complet>"}`. Garder la liste « titre exact → id » et **échouer bruyamment** si un titre manque (un article non publié ne s'épingle pas). Pour un titre court dans l'arborescence (souvent les 8 premiers caractères de l'id), retrouver l'id complet par préfixe.

## 4. Les fichiers (logo, icônes, polices)
```python
r = hc_clone._upload_once("cle-unique", f"/core/admin/help-centers/{C}/files", {"kind": "icon"}, "/chemin/icone.svg")
# r = {"id": "<uuid>", "url": "/public/assets/<uuid>", "convertedFromSvg": true, ...}
doc["files"].append({"id": "fil_" + r["id"].replace("-", ""), "name": "Icône flux", "kind": "icon", "url": "https://app.mindsay.io/gw" + r["url"]})
```
- `kind` : `image`, `icon` ou `font`. Un **SVG** est converti en PNG par le serveur (aucun SVG n'est stocké ; 1 Mo au plus ; une DTD le fait refuser). Dessiner des icônes **blanches, trait de 2,6, sur une grille de 48** pour qu'elles se posent sur des dégradés.
- Utilisation dans le document : `"icon": "fil_<uuid sans tirets>"` sur un lien ; `logoUrl` de l'en-tête.
- Utilisation dans le CSS : `background: url("/public/assets/<uuid>") no-repeat 22px 50%/46px, …` (l'**uuid avec tirets**, pas le `fil_`).
- Un fichier envoyé reste attaché au centre : ne pas en envoyer vingt versions, `_upload_once` mémorise par clé.

## 5. Les composants et pages en JSON
Lien vers une page (tuile) :
```json
{"id": "lnk_je-veux1", "kind": "page", "title": "Installer le widget", "page": "pg_xxxxxxxxxxxx", "icon": "fil_…"}
```
Composant « articles » en cartes (étapes) :
```json
"blc_Etapes": {"type": "articles", "name": "Étapes widget", "styleName": "parcours",
  "settings": {"mode": "manual", "style": "card", "title": "Les étapes", "hideEmpty": true, "pins": [{"articleId": "…"}, {"articleId": "…"}]},
  "layout": null, "period": null, "audience": null}
```
Page personnalisée (ne pas oublier d'ajouter ses composants à `componentOrder`) :
```json
{"id": "pg_parcoursWidget", "name": "Installer le widget", "slug": "installer-le-widget", "styleName": "parcours-page",
 "hero": {"align": "left", "title": "Installer le widget", "subtitle": "…", "bgType": "color", "showSearch": false, "textSize": "LG", "minHeight": 200, "examples": []},
 "components": ["blc_Etapes", "blc_Recherche", "blc_PlusLoin"]}
```
Pages intérieures sans grand bandeau : `pages.internal.homeHero = false`. Les ids de composants : `blc_` + lettres/chiffres (≤ 40) ; de liens : `lnk_…` ; de pages : `pg_` + 1 à 40 caractères alphanumériques.

## 6. Écrire le CSS
`python3 scripts/preparer_css.py style.css --sortie code.css` remplace `R` par la racine et refuse ce que le Studio refuserait (voir `studio.md` §12). `python3 scripts/controler_document.py document.json --css style.css` contrôle le tout.
**Méthode** : lire le DOM de la page (voir `studio.md` §3), choisir la classe publique, écrire la règle, recharger.
- **Préfixe** : tout sélecteur commence par `.mindsay-centre[data-card][data-mode]` (poids 0,3,0, ce qui bat les règles du moteur). Dans la feuille de travail, écrire `R` à la place et le remplacer avant l'envoi : `re.sub(r"(^|[,{}/]\s*)R (?=[.a-z:\[])", lambda m: m.group(1)+".mindsay-centre[data-card][data-mode] ", css, flags=re.M)` (ôter les commentaires avant).
- **`!important`** quand le moteur pose le style **en ligne** (couleur du texte du menu, taille du titre du bandeau, fond de la barre) ou quand sa règle est plus forte.
- **Cibler les composants** par `.mindsay-nom-<styleName>` : **sans `styleName`, aucune classe n'est posée** ; donner un `styleName` explicite à chaque composant à styler (`je-veux`, `demarrer`, `parcours`…), en minuscules, lettres, chiffres et tirets.
- **Compter sur l'état par défaut** : une animation d'entrée utilise `animation: … backwards` (l'état final est l'état normal, rien de caché si l'animation ne tourne pas) ; une règle de survol ne doit pas être indispensable à la lecture.
- **Mouvement réduit** : toujours un `@media (prefers-reduced-motion: reduce)` qui coupe les animations et les déplacements.
- **Petits écrans** : un `@media (max-width: 860px)` et un `(max-width: 520px)` ; tester à 390 px.

### Recettes (lisibles en entier dans `examples/maison-lumen/clair/style.css` et `examples/maison-lumen/nuit/style.css`)
| Besoin | Technique |
|---|---|
| Bandeau « nuit » avec lumière | `background-image: radial-gradient(70% 140% at 90% -25%, rgba(…,.6), transparent 62%), …` sur un `background-color` sombre |
| Grille qui s'estompe | `::before` avec deux `linear-gradient` de 1 px et `mask-image: radial-gradient(ellipse …, #000, transparent 72%)` |
| Aurore qui bouge | `::after` rond flou + `@keyframes` (`translate3d` + `scale`) en `alternate infinite` |
| Le menu de recherche déborde du bandeau | **pas** `overflow:hidden` : `clip-path: inset(0 0 -420px 0)` + `z-index: 5` |
| Bento (tuiles de tailles différentes) | `display:grid; grid-template-columns: repeat(6,1fr)` ; `grid-column: span 4` pour les tuiles larges |
| Motif propre à chaque tuile | `::before` : `radial-gradient` (points), `repeating-radial-gradient` (cercles), `repeating-conic-gradient` (rayons), `repeating-linear-gradient` (barres) + `mask-image` pour l'estomper |
| Numéros d'étapes | `counter-reset` sur `.mindsay-blocs`, `counter-increment` sur la carte, `content: counter(...)` en `::before` |
| Frise | liste `position:relative; padding-left`, trait en `::before`, point par entrée en `::before` de l'item |
| Fil d'Ariane collant sous l'en-tête | en-tête `position:sticky; top:0; z-index:30` ; barre `top:<hauteur de l'en-tête>px !important; z-index:20` (mesurer la hauteur réelle, elle dépend du logo et du titre ; la barre peut aussi être placée dans la colonne : `breadcrumbPlacement`) |
| Texte clair sur dégradé | le placer sur la partie **foncée** du dégradé (angle 200deg : clair en haut à droite, foncé en bas à gauche) |
| Pastille de menu active | styler le **lien** `.mindsay-menu-sous-section[aria-current]` (le moteur marque `aria-current="true"`, et son conteneur a un fond posé en ligne) : fond teinté et `box-shadow: 0 0 0 1px` (pas de liseré latéral) |
| Icône au trait par rubrique ou par tuile | téléverser un SVG (kind `icon`), puis `url("/public/assets/<uuid>")` en fond de `::before` ; dans une feuille d'exemple, écrire `{{FICHIER:nom}}` et laisser `preparer_css.py` ou le script d'envoi mettre l'identifiant |
| Frise des nouveautés | composant « articles » en mode `auto`, tri `recent`, 4 entrées ; trait vertical en `::before` de la liste, un point par entrée en `::before` du lien, le premier point plus lumineux |
| Étapes numérotées reliées par un trait | `counter-increment` sur `.mindsay-carte-article`, numéro en `::before`, trait pointillé en `::after` de chaque carte sauf la dernière ; la première carte en couleur pleine |
| Page d'entrée de rubrique en deux colonnes | mise en page native des composants : `layout: {"width": "half"}` sur « Par où commencer » et « Tâches courantes » (pas de grille bricolée sur `.mindsay-blocs`) ; le bouton « tout parcourir » reste pleine largeur |
| Contact en panneau | `.mindsay-bloc-contact` en `display:flex` (ligne : titre à gauche, canaux à droite, `flex-direction:row !important` car le moteur centre) ; `.mindsay-contact-canal` en bouton plein |
| Couture visible entre « Retour » et le bandeau d'un article | `.mindsay-article{position:relative}`, `.mindsay-retour{position:absolute;top:0;background:transparent}` et `padding-top` du bandeau agrandi |
| Pied de page de marque | variables `--mindsay-pied-fond` / `--mindsay-pied-texte` **et** une règle directe `.mindsay-pied{background:… !important}` |

## 7. Traductions
Ajouter `doc["texts"] = {"en": {"<clé>": "…"}}` (clés dans `studio.md` §11). Écrire les textes **des composants que tu crées** dans chaque langue de la base ; les titres d'articles se traduisent seuls.

## 7bis. Voir le rendu sans publier le vrai centre
Un brouillon ne se voit que dans le Studio. Pour regarder le vrai rendu : `POST …/duplicate` (corps `{}`), pousser le document dans la **copie**, publier la copie (`If-Match`), la regarder à `https://app.mindsay.io/<langue>/c/<id de la copie>`, puis `DELETE …/help-centers/<id de la copie>` (204) en fin de travail. `examples/maison-lumen/exemple-ecrire-brouillon.py --copie-test` le fait pour un centre de test. Une copie supprimée répond 404 : un onglet resté sur son adresse affiche « Article introuvable », ce n'est pas le vrai centre.

## 8. La boucle de travail
1. Modifier `style.css` / le JSON de la page.
2. Script : substituer `R`, remplacer les ids de fichiers, fusionner dans le brouillon lu, `PUT` (et `publish` seulement sur un centre de test ou après accord).
3. Recharger **sans cache** dans le navigateur, regarder, corriger. Trois tours au plus avant de montrer.
Garder chaque version du document (`out/document-vN.json`) : c'est la sauvegarde et le journal.
