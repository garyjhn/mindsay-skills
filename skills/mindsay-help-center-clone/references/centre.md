# Créer le centre d'aide (apparence, nom dans Google, intégration)

**Quand lire** : à l'étape « Centre d'aide », pour un clonage « complet » ou « centre seulement ».

## Sommaire
- Créer et relier
- Fichiers
- Brouillon : réglages d'abord, CSS ensuite
- Nom dans Google
- Mode intégré : site hôte et page de démonstration
- Publier le centre

## Créer et relier

1. `step centre POST /core/admin/help-centers` avec `{"name": …, "mode": "HOSTED" | "EMBEDDED"}` (hébergé / intégré ; le mode est définitif).
2. `step centre-patch PATCH /core/admin/help-centers/{id}` : `baseId` ; hébergé → `subdomain` (3 à 63 caractères `a-z 0-9 -`, **impossible à effacer ensuite**) ; intégré → `embedAllowedOrigins` (adresses de base des pages qui accueillent le centre, `https://` seulement) et `helpPageUrl` (adresse complète de la page qui porte le centre, `https://` ou vide).

## Fichiers

`centre-file` pour le logo et les images d'en-tête et de pied (`image`), les polices (`font`, format woff2 seulement : sinon prendre la police proposée par le Studio la plus proche et le noter comme écart), les icônes (`icon`).

## Brouillon : réglages d'abord, CSS ensuite

1. `GET /core/admin/help-centers/{id}/draft` → `revision` et `document` (`HelpCenterDocumentDTO`). **Partir de ce document et changer les champs sur place** : garder toutes les clés rendues par le service.
2. Un centre tout neuf rend `theme`, `pages` et d'autres clés à `null` : à remplir (le plus simple : partir d'un document valide, comme celui de `mindsay-help-center-setup/examples/maison-lumen/attendu/document.json`) et retirer les clés restées à `null` avant de sauvegarder. Remplir, selon le contrat : `theme` (couleurs, rayon, polices), `chrome` (en-tête avec logo et menu, pied), `components` + `componentOrder` (blocs de l'accueil dans l'ordre du site, ids `blc_…`), `pages`, `files`. **Les réglages d'abord.**
3. `code` : du CSS sur mesure seulement pour ce que les réglages ne font pas, écrit sur les noms publics de `public-names.ts` du dossier que donne la commande `contrat` (noms de classes et variables CSS publics), jamais sur des classes internes. 102 400 caractères au plus. Pour concevoir un vrai design : skill `mindsay-help-center-design`.
4. Sauvegarder : écrire le document dans un fichier, `if-match PUT /core/admin/help-centers/{id}/draft <révision> @<fichier>`. 409/412 : relire la révision, réappliquer, sauvegarder.

## Nom dans Google

À faire toujours. Le « nom dans Google » est le nom qui s'affiche dans les résultats de recherche. Un centre dont le réglage « Référencement » est vide porte le **nom de l'organisation** dans chaque titre de page (`Article | <organisation>`), dans `og:site_name` et dans les noms JSON-LD `WebSite` / `publisher`. À régler par langue, hors du brouillon (aucune publication nécessaire) :

```bash
$PY "$HC" --run <chantier> step centre-seo PATCH /core/admin/help-centers/<id>/seo \
  '{"seo":{"byLocale":{"fr":{"title":"<nom du centre, 60 au plus>","description":"<une phrase factuelle, 160 au plus>"}}}}'
```

Seulement les langues que la base du centre sert (une autre langue → 400). Facultatif dans le même corps : `faviconUrl` et `shareImageUrl` (adresses `https://` de fichiers, `""` efface), `searchEngineIndexing`. Lire d'abord `GET …/seo` et garder le résultat dans le dossier du chantier. La description propre à une page vient de l'article ; **la méta-description de l'accueil peut rester la phrase générique** même avec une description réglée : la lister comme écart tant que le service ne sert pas celle du centre.

## Mode intégré : le site qui accueille et la page de démonstration

- **Votre site** : son adresse de base (l'« origine », par exemple `https://www.exemple.fr`) est déjà dans `embedAllowedOrigins` ; remettre le code d'installation.
- **Page de démonstration GitHub Pages** : une page qui ressemble à la page d'aide d'origine, avec le code d'installation à la place de son contenu d'aide. Code d'installation = `installCode()` de `install-code.ts` du même dossier : la `<div>` qui porte l'identifiant du centre, puis `<script async src="<origine de l'app>/aide/v1/aide.js">`. Adresse de l'application : celle de la passerelle du profil (sans la fin `/gw/api`), par exemple `https://app.mindsay.io`. Chaque page de démonstration affiche une étiquette visible « Démo Mindsay » et porte `<meta name="robots" content="noindex">` : elle ne doit jamais passer pour le site du client. La publier dans le dépôt de démonstration (`$HOME/.claude/mindsay/config.json` : `{"demoRepo": "<propriétaire>/<dépôt>", "demoBaseUrl": "https://<propriétaire>.github.io/<dépôt>/"}` ; aucun dépôt par défaut, le demander au premier usage ; GitHub Pages doit y être activé et `gh auth status` au vert) sous `/<chantier>/`, puis ajouter l'origine de `demoBaseUrl` à `embedAllowedOrigins`.
- **Largeur de la page qui accueille** : ne jamais plafonner le conteneur de la `<div>` d'installation sous **1440 px** (un `max-width` de 1180 px réduisait la colonne d'un article à 570 px, « serrée »).
- **Rien** : remettre seulement le code d'installation.

## Publier le centre

Si « publier » a été choisi, une fois les contrôles d'API de [verification.md](verification.md) réussis : `if-match POST /core/admin/help-centers/{id}/publish <révision>`. Un 409 `HELP_CENTER_NOTHING_TO_PUBLISH` veut dire « rien de nouveau », c'est normal. Tout autre refus (pages, code) : rapporter les raisons et laisser le brouillon.
