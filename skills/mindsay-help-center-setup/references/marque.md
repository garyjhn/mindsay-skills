# Lire une marque sur son site

> **Quand lire** : à l'étape 2, avant de décider les couleurs, polices, rayon et ton d'un centre. Sommaire : 1 Sonder · 2 Décider · 3 Récupérer les fichiers · Droits.

Objectif : sortir **des décisions**, pas un inventaire. Le centre doit ressembler à la marque sans copier ses pages.

## 1. Sonder (Claude in Chrome)
1. Ouvrir l'accueil du site dans un onglet à soi. Un mur anti-bot ou un CAPTCHA : s'arrêter et le dire ; ne jamais le résoudre.
2. Coller `scripts/brand_probe.js` dans `javascript_tool` : il rend UN JSON (palette pondérée, candidats de couleur principale, polices et URL des WOFF2, logo, image de bandeau, rayon des boutons, navigation, ton). Les URL sont coupées avant `?` : le tool refuse tout texte qui ressemble à `cle=valeur`.
3. Si la sortie est tronquée, relancer une version réduite (logo / polices / boutons) : le JSON complet dépasse parfois la limite.
4. Regarder l'accueil, une page produit/service et le pied de page (capture) : le JSON ne dit ni la densité, ni le rythme, ni le ton photographique.

## 2. Décider
| Décision | Règle |
|---|---|
| Couleur principale | la couleur d'**action** du site (boutons, liens), pas le fond le plus grand ; la plus saturée des candidats si doute. Vérifier `scripts/contrast.py` : texte blanc dessus ≥ 4,5:1, sinon l'assombrir |
| Fond de bandeau | la couleur de marque sombre (souvent celle du pied de page) ; un fond clair si le site est lumineux |
| Texte / bordure | prendre ceux du site ; bordure très claire (≈ 1,2:1) |
| Rayon | celui des boutons/cartes du site, ramené à 0–24 ; un site « carré » donne 0–6, un site « doux » 12–16 |
| Polices | titres + texte du site si ses WOFF2 sont publics et ≤ 500 Ko ; sinon une police de la liste proche (même classe : géométrique, humaniste, serif). Une graisse = un fichier = une famille (4 au plus) |
| Logo | PNG/SVG 200×60 ; à défaut l'icône (apple-touch/favicon). L'en-tête n'existe qu'en hébergé |
| Image de bandeau | seulement si la marque en a une forte et libre de droits d'usage ; sinon couleur |
| Ton des textes | reprendre les verbes et le vouvoiement/tutoiement du site ; pas de slogan |

## 3. Récupérer les fichiers
`scripts/fetch_assets.py` télécharge images et WOFF2 (types vérifiés, plafonds 5 Mo / 500 Ko). Un 403 : demander le fichier, ne pas contourner.

## Droits
Les polices et visuels d'une marque appartiennent à son titulaire. Pour une **démonstration ou un essai**, c'est accepté ; pour un centre **en service**, c'est la marque qui fournit ou autorise (le dire dans le rapport). Ne jamais recopier les textes des pages du site : le contenu vient de la base de connaissance.
