# Les pièges de la vérification

> **Quand lire** : avant la première mesure sur un vrai centre, et dès qu'un résultat paraît bizarre. Sommaire : Rythme et respect · Cache · Outils · Mesures trompeuses · Accès.

## Rythme et respect

| On voit | Cause | Remède |
|---|---|---|
| Des lectures sont refusées ou incomplètes | Trop de requêtes à la suite | Jamais plus d'**une requête par seconde** (`controle_liens.py` le fait). Mesurer quelques pages choisies, pas tout le centre |
| Page « Trop de demandes » (429) en plein contrôle | Le contrôle des liens tournait **en même temps** que des pages ouvertes dans le navigateur, et une page fait déjà 10 à 30 requêtes | Une seule chose à la fois : finir le contrôle des liens **avant** d'ouvrir des pages, ou l'inverse ; attendre 2 minutes |
| Un test crée de vrais tickets ou des messages réels | Un formulaire de contact a été envoyé | Ne jamais remplir ni envoyer un formulaire, un chat ou un avis sur un centre qui n'est pas à soi |

## Cache

| On voit | Cause | Remède |
|---|---|---|
| Une correction publiée « n'a rien changé » | Le document publié reste **60 secondes** en cache dans le navigateur | Attendre 60 s, ou recharger sans cache (rechargement forcé), puis seulement juger |
| Un onglet affiche « Article introuvable » | Il pointe vers une copie de test supprimée | Ouvrir le vrai centre |

## Outils

| On voit | Cause | Remède |
|---|---|---|
| L'outil de navigateur ne répond plus sur un centre | Un CSS riche en animations et en flous fige certains navigateurs pilotés | Passer à un autre outil de navigateur de la session, ou mesurer le HTML avec `curl` |
| Un titre « manque » ou un texte paraît pâle sur la capture ou la mesure | Animation d'entrée de la page : pendant les deux premières secondes, des éléments sont encore transparents | Attendre 2,5 secondes après chaque chargement avant de mesurer ou de capturer |
| Les mesures donnent largeur 0 | La fenêtre du navigateur est cachée ou sans taille | Fixer une taille de fenêtre explicite (1440 × 900 ou 390 × 844) avant de mesurer |
| Le focus clavier paraît invisible sur beaucoup d'éléments | La sonde lit le CSS faute de vrai clavier : elle signale « peut-être » (détail) | Appuyer vraiment sur Tab 3 fois puis lire `getComputedStyle(document.activeElement)` : un anneau ou une ombre colorée prouve que le focus est visible |
| Le focus clavier paraît invisible partout | Un focus donné par script n'active pas l'anneau du navigateur | La sonde lit alors les règles CSS ; confirmer en appuyant vraiment sur Tab |
| Une page `file://` ne se mesure pas | Certains navigateurs pilotés n'exécutent pas de script sur un fichier local | Servir le dossier : `python3 -m http.server 8765 --bind 127.0.0.1` |
| `EvalError … unsafe-eval … Content Security Policy` | Le site interdit d'évaluer du texte comme du code (sites très sécurisés) | Coller la sonde **directement** comme script (`scripts/sondes.min.js`), jamais via `eval` ni `new Function` |
| `window.__sonde` n'existe plus | Un rechargement complet de la page efface ce qu'on y a rangé | Recoller la sonde ; un changement de taille de fenêtre ou un clic qui ne recharge pas la page la garde |
| Un bandeau de cookies cache une partie de la page ou du contenu | Le bandeau se superpose | Choisir « Tout refuser » (jamais « Tout accepter »), puis mesurer ; noter dans le rapport qu'il recouvrait la page |

## Mesures trompeuses

| On voit | Cause | Remède |
|---|---|---|
| « Contraste non mesuré » sur un texte | Fond en image ou en dégradé | Regarder la zone la plus claire sous le texte, à l'œil, avec une capture |
| Un titre paraît coupé alors qu'il passe à la ligne | Mesure faite à une largeur de fenêtre différente | Toujours noter la largeur avec la mesure |
| Un lien « mène au mauvais endroit » d'après une liste d'adresses | On a deviné quel texte de lien correspond à quelle adresse | Toujours lire dans la page le **texte** du lien avec son **adresse** (par exemple « Se connecter » mène à la connexion, c'est voulu) avant de signaler un lien |
| Un défaut présent seulement sur la page hôte (centre intégré) | La page du site qui porte le centre impose une largeur ou une police | Le dire : le défaut est celui du site hôte, pas du centre |
| La sonde ne trouve rien et la page est pourtant laide | Les sondes mesurent des défauts, pas la beauté | Remplir à la main les contrôles « à l'œil » de la grille et écrire une phrase de jugement |

## Accès

| On voit | Cause | Remède |
|---|---|---|
| Une page de vérification (CAPTCHA), de connexion ou « accès refusé » | Le site protège ses pages | **S'arrêter** : le dire, demander les droits ou une capture. Ne jamais résoudre un CAPTCHA, ne jamais saisir un mot de passe, ne jamais contourner |
| Un lien répond 403 alors que le reste s'ouvre | Droits par page sur le site | Le noter comme défaut « accès refusé » ; ne pas contourner |
