# Phase 4 : ce qui fait un beau centre d'aide (et comment le décider)

**Quand lire** : pour concevoir (concept, gestes signature, plan des pages, palette) et avant de montrer (check-list finale). Sommaire : principes · à éviter · catalogue des gestes · direction · palette · check-list · page d'entrée d'une grosse rubrique.

Un centre d'aide n'est pas une vitrine : on y vient avec un problème. **Beau = reconnaissable, calme, rapide à lire, avec un ou deux moments marquants.** Le « waouh » est ce moment-là, pas le total des effets.

## Les principes
1. **Hiérarchie visible en plissant les yeux.** Bandeau (trouver) → raccourcis (démarrer) → rubriques (parcourir) → nouveautés → aide. En plissant les yeux, on doit reconnaître 4 zones distinctes. Plus de 5 blocs à l'accueil : en retirer.
2. **Un seul sujet de couleur.** Une famille de teinte (la marque) + une teinte voisine pour la lumière ; les autres couleurs servent à **distinguer** (4 tuiles, 6 rubriques), jamais à décorer. Le texte reste dans des encres teintées de la même famille.
3. **Une forme.** Un rayon (ou deux : petit pour les contrôles, grand pour les panneaux), une épaisseur de bordure, une famille d'ombre. Changer de forme en cours de page est ce qui donne l'air « assemblé ».
4. **Contraste = respect.** Texte courant ≥ 4,5:1, grand texte ≥ 3:1 ; ne jamais mettre du gris clair sur fond teinté « pour l'élégance » ; le texte blanc sur dégradé va sur la partie foncée.
5. **Un geste = une raison.** Chaque effet doit répondre à une question : *où cliquer ?* (tuiles), *dans quel ordre ?* (numéros), *qu'est-ce qui est nouveau ?* (frise), *où suis-je ?* (fil d'Ariane collant). Un effet qui ne répond à aucune question est retiré.
6. **Le mouvement dit l'état.** Survol (léger soulèvement, flèche qui avance), entrée en douceur, progression de lecture. Jamais de rebond, de défilement automatique, de clignotement. 150 à 400 ms, courbe qui freine (ex. `cubic-bezier(.16,1,.3,1)`), et `prefers-reduced-motion`.
7. **Des mots de visiteur.** « Installer le widget », pas « Gestion des canaux ». Un verbe ou un objet que le visiteur a en tête. Titres de bandeau courts (≤ 8 mots).
8. **Le vide est un matériau.** Des marges généreuses, une largeur de lecture ≤ 75 caractères, des lignes de 1,5 à 1,8. Un centre aéré paraît plus soigné qu'un centre plein.

## Ce qui fait « fabriqué par une IA » (à éviter)
- Titres génériques (« Bienvenue dans notre centre d'aide »), sous-titres de vente.
- Trois cartes identiques avec icône et phrase de bénéfice, répétées à chaque section.
- Dégradé violet-bleu appliqué par défaut ; texte en dégradé ; verre dépoli décoratif.
- Liseré coloré sur le côté d'une carte ou d'une alerte (utiliser fond teinté, bordure complète, numéro, icône).
- Petites capitales espacées au-dessus de chaque titre ; numéros « 01 / 02 / 03 » partout.
- Ombres épaisses et coins très ronds partout ; emojis en guise d'icônes.
- Un composant sans contenu réel (« pour remplir ») : le retirer.

## Le catalogue des gestes signature
Choisir **trois au plus** selon l'ADN, le reste reste sobre. Chacun est décrit avec ce qu'il apporte, ce qu'il demande, son risque.

| Geste | Ce que ça fait | Quand l'utiliser | Quand l'éviter | Où le voir (`examples/maison-lumen/<direction>/style.css`) |
|---|---|---|---|---|
| **Bandeau de marque** : lumière et trame | Donne le ton en une seconde ; la recherche est la vedette | Toujours, c'est le premier regard. Nuit : lumière chaude sur fond sombre. Clair : lueur et points sur fond teinté | Marque sans couleur affirmée : rester sur un aplat | `.mindsay-bandeau`, `::before` (trame), `::after` (lumière) |
| **Tuiles « Je veux… » à icônes** (bento) | 4 intentions, 4 tailles, un motif propre à chaque tuile | Un visiteur qui vient pour 3 ou 4 tâches très précises | Plus de 4 intentions, ou des intentions qui se ressemblent : la grille perd son sens | `.mindsay-nom-je-veux` |
| **Parcours numéroté** (accueil) | « Pour démarrer » se lit comme un chemin | Une vraie suite d'étapes dans l'ordre | Une simple liste d'articles sans ordre : ne pas numéroter | `.mindsay-nom-demarrer` |
| **Rubriques illustrées** | Chaque rubrique a un visage : bande, motif, icône | 3 à 6 rubriques, des noms courts | Plus de 8 rubriques, ou des rubriques à renommer souvent | `.mindsay-nom-rubriques` |
| **Nouveautés en frise** | Montre que le produit vit | Une équipe qui publie chaque mois | Une frise qu'on ne tient pas à jour : la retirer | `.mindsay-nom-nouveautes` |
| **Contact en panneau** | Un seul geste clair vers un humain, avec les horaires | Un canal réel et tenu | Aucun canal réel : ne rien afficher | `.mindsay-nom-contact` |
| **Pages intérieures de marque** | L'article en panneau, fil d'Ariane collant, menu à pastille, sommaire en carte | Une base d'articles longs ou nombreux | Une base de 10 articles courts : le décor écrase le texte | `.mindsay-article`, `.mindsay-fil-barre`, `.mindsay-menu`, `.mindsay-sommaire` |
| **Pages de parcours** | Un but = une page : étapes numérotées reliées, recherche, « pour aller plus loin » | Une tâche qui demande plusieurs articles dans l'ordre | Un seul article suffit : le montrer directement | `.mindsay-nom-parcours`, `-recherche`, `-suite` |
| **Page d'entrée d'une grosse rubrique** | « Par où commencer » (3 à 5 articles commentés), « Tâches courantes », bouton « tout parcourir » | Une rubrique de plus de 25 articles | Une rubrique plus petite : la page automatique suffit | `.mindsay-nom-commencer`, `-courantes`, `-parcourir` |
| **Pied de page de marque** | Termine proprement, rappelle la marque | Toujours | Logo trop sombre sur fond sombre : pastille claire | `.mindsay-pied` |

Les deux directions de l'exemple prennent les **mêmes composants** et diffèrent seulement par la feuille de style : la direction est un choix de peau, pas de structure.

### Pages de parcours : comment les penser
Une page par **but** du visiteur (« Installer… », « Suivre… »), jamais par fonctionnalité. Titre à l'infinitif, sous-titre qui promet un résultat. 3 à 6 étapes, **dans l'ordre où on les fait**, en articles qui existent ; si le parcours a deux temps (comprendre, puis améliorer), deux blocs avec numérotation continue. Un bloc de recherche (« Une question en route ? ») et 3 à 4 articles « pour aller plus loin ». La première étape est mise en avant (carte sombre) : c'est l'action claire. Les tuiles de l'accueil mènent à ces pages, pas à un article isolé.

## Choisir sa direction (et la justifier)
- **Nuit** : marque tech, premium, sérieuse. Fond = encre de la teinte de marque à L ≈ 11 %, lumière à 25 à 50° de la teinte.
- **Clair éditorial** : marque calme. Bandeau teinté à L ≈ 97 %, titre en encre, grandes marges, un accent. Les gestes se réduisent à des détails (numéros, frise discrète).
- **Couleur franche** : marque vive. Bandeau dans la couleur à L ≈ 28 à 45 %, texte blanc, formes simples.
Justifie en une ligne par l'ADN : « le site utilise déjà un fond nuit avec dégradé violet-bleu, donc le bandeau aussi. » Si tu ne peux pas, ce n'est pas la bonne direction.

### À quoi ressemble une direction claire et chaude (marque d'artisanat, de bien-être, de commerce)
Exemple pour une marque de bougies artisanales à la couleur d'action terracotta : bandeau teinté très clair (L ≈ 96 %) de la même teinte, titre en encre chaude (pas de noir pur), recherche blanche à fine bordure et ombre légère, exemples en pastilles à bordure. Pas de grille ni d'aurore : **un seul geste** (par exemple les tuiles à icônes, en aplats doux de la famille de teinte au lieu de dégradés profonds) et des rubriques sobres. Bandeau de pied clair. Le waouh vient de la typographie (grand titre, interlignage généreux), de la retenue et d'un détail de marque (un motif ou une illustration que le site utilise déjà), pas de la lumière.

## Dériver une palette (méthode, pas recette)
Partir de la couleur d'action (la foncer jusqu'à 4,5:1 sur blanc pour les liens). Fabriquer en **HSL à teinte fixe** : encre (L 17 %), nuit (L 11 %), texte courant (L 20 %), gris de texte (L 33 à 39 %), bordures (L 90 à 95 %, saturation 30 %), fond de page (L 97 %). Accents : teinte ± 25 à 50° pour la lumière. Tuiles : 3 arrêts (clair 66 % → médian 47 % → foncé 25 %) à des teintes écartées (−50, −20, +30, +70°). Rubriques : paires de teintes à 35° d'écart. Vérifier chaque paire de texte avec un calcul de contraste (formule WCAG), pas à l'œil. (`scripts/contraste.py` le fait.)

## Avant de montrer : la check-list
- [ ] Je peux dire en une phrase ce qui rend ce centre reconnaissable, et ça vient de l'ADN.
- [ ] 3 gestes signature au plus, chacun répond à une question du visiteur.
- [ ] Une famille de teinte, un rayon, une forme d'ombre.
- [ ] Contrastes mesurés ; focus visible ; mouvement réduit coupé.
- [ ] Aucun contenu inventé ; aucun bloc vide ; titres en mots de visiteur.
- [ ] Mobile 390 px propre ; anglais propre ; aucun débordement horizontal.
- [ ] La recherche fonctionne, ses suggestions ne sont pas coupées.

## Page d'entrée d'une grosse rubrique
**Quand** : une rubrique de plus de ~25 articles dont la page automatique n'est qu'une liste (exemple : des rubriques de 73, 63, 34 et 26 articles dans une même base). En dessous, la page automatique suffit : une page d'entrée pour 7 articles est un clic de plus pour rien.
**Comment** : une page personnalisée (`pages.custom[]`, `pg_…`) par rubrique, la carte de l'accueil la vise avec `{kind:"page", page:"pg_…"}`. Même moule partout :
1. Bandeau court (titre de la rubrique, une phrase qui dit à qui elle s'adresse, recherche, 3 exemples) et une étiquette propre (`R:has(.mindsay-nom-pg-familles-x) .mindsay-bandeau-titre::before`).
2. **Par où commencer** : 5 articles dans l'ordre où on les lit, chacun avec une phrase.
3. **Tâches courantes** (à droite) : 6 articles d'usage quotidien.
4. **Familles** : les grandes branches de l'arbre en cartes (étiquette = nombre d'articles, phrase). Si la rubrique est une pile de 50 pages de même nature (blocs d'un éditeur), prendre **12 entrées classées par usage** plutôt qu'une carte par page.
5. Bouton « Parcourir les N articles » vers la rubrique complète, puis le bloc d'aide.
**Honnêteté** : sans données de consultation, le choix des articles et les phrases sont **déduits des titres** : le dire et les faire relire. Ces pages sont à maintenir à la main ; la liste complète reste automatique.

