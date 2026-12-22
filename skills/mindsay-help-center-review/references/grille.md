# La grille de contrôles

> **Quand lire** : à l'étape « Mesurer », puis « Regarder », pour savoir quoi vérifier, comment, avec quel seuil, et si c'est grave. Sommaire : Comment lire la grille · 1 Premier regard · 2 Typographie · 3 Espacements · 4 Couleurs · 5 États et clavier · 6 Navigation et liens · 7 Recherche · 8 Pages intérieures · 9 Barres collantes · 10 Mobile et grands écrans · 11 Langues · 12 Contenu · 13 Accessibilité · 14 Nom dans Google · 15 Vitesse · 16 Console et réseau.

## Comment lire la grille

- **Sonde** : mesuré tout seul par `scripts/sondes.js` (ou `scripts/controle_liens.py`). Les autres lignes se jugent en regardant, en cliquant, en tapant.
- **Gravité** : *bloquant* = la personne est empêchée ou trompée (page cassée, texte illisible, lien mort). *Important* = on le voit tout de suite et ça fait « pas fini ». *Détail* = un œil exigeant le voit ; à corriger quand le reste est propre.
- Un contrôle **à l'œil** se note avec une capture ou une mesure : jamais « ça me semble bien ».
- Les 10 contrôles à ne jamais sauter, même pressé : PR-01, TY-05, CO-01, ET-02, NA-07, NA-05, RE-01, MO-01, SE-04, CN-01.

## 1. Premier regard

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| PR-01 | En plissant les yeux, on distingue 4 zones nettes (bandeau, raccourcis, rubriques, aide) | Capture de l'accueil, la regarder réduite à 200 px de large | 4 zones, pas un mur uniforme | important |
| PR-02 | La recherche est la première chose que l'œil prend | Même capture réduite : le champ de recherche domine | Aucune zone plus lourde que la recherche | important |
| PR-03 | Le titre du bandeau est court et lisible | Compter les mots | 8 mots au plus, sans coupure maladroite | important |
| PR-04 | Pas de grand vide ni de bloc vide | Faire défiler l'accueil | Aucun trou de plus de 200 px sans contenu | important |
| PR-05 | Une seule forme : même rayon, même bordure, même ombre | Comparer cartes, boutons, champs | Un rayon (ou deux : petit et grand) | détail |
| PR-06 | Rien ne fait « fabriqué par une machine » | Chercher : trois cartes identiques répétées, dégradé violet-bleu par défaut, emojis comme icônes, titres génériques (« Bienvenue ») | Aucun de ces signes | détail |

## 2. Typographie

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| TY-01 | Texte trop petit | **Sonde** | 14 px au moins (16 pour le texte courant) | détail |
| TY-02 | Majuscules espacées | **Sonde** | À éviter hors étiquette courte | détail |
| TY-03 | Texte coupé par « … » | **Sonde** | Aucun sur un titre ou un libellé : l'information est perdue (important) ; un résumé limité à N lignes volontairement se relit à l'œil (détail) | important |
| TY-04 | Police de la marque non chargée | **Sonde** (liste les polices en erreur) | Aucune | important |
| TY-05 | Coupures de mots laides : trait d'union coupé (« pouvons-/nous »), un seul mot seul sur la dernière ligne | Regarder chaque titre à 1440 et 390 px | Aucune. Remède : trait d'union insécable (‑), ou équilibrer le texte | important |
| TY-06 | Lignes de lecture | Compter les caractères d'une ligne d'article | 45 à 75 caractères | détail |
| TY-07 | Interlignage du texte | Mesurer line-height / font-size | 1,4 à 1,8 | détail |
| TY-08 | Familles de police | Compter les familles utilisées | 2 au plus | détail |
| TY-09 | Échelle des titres cohérente | Comparer les tailles h1, h2, h3 | Chaque niveau plus petit que le précédent, même rythme partout | détail |

## 3. Espacements et alignements

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| ES-01 | Marges sur les côtés | Mesurer à 390 et 1440 px | 16 px au moins sur téléphone, 32 px sur grand écran | important |
| ES-02 | Bords gauches alignés | Tracer une ligne verticale sur la capture | Titres, cartes et texte partent du même bord | important |
| ES-03 | Espaces réguliers entre blocs | Mesurer 4 écarts entre blocs | Le plus grand écart ne dépasse pas 1,6 fois le plus petit | détail |
| ES-04 | Cartes d'une même rangée de même hauteur | Regarder les rangées de cartes | Hauteurs égales | détail |
| ES-05 | Aucun texte ne touche un bord de sa boîte | Regarder les cartes et boutons | 12 px de marge intérieure au moins | important |

## 4. Couleurs et contrastes

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| CO-01 | Contraste du texte | **Sonde** (mesure chaque texte contre son vrai fond) | 4,5:1 (3:1 pour un grand texte) ; sous 3:1 = bloquant | important |
| CO-02 | Contraste des éléments d'interface (bordure d'un champ, icône utile) | Calculer le contraste entre la couleur et son fond (par exemple avec le script de contraste du skill mindsay-help-center-design) | 3:1 | important |
| CO-03 | Texte posé sur une image ou un dégradé | La sonde ne peut pas le mesurer : regarder la zone la plus claire sous le texte | Le texte reste lisible partout | important |
| CO-04 | Une seule couleur d'accent | Compter les couleurs vives | Une, plus une voisine pour la lumière | détail |
| CO-05 | La couleur ne porte jamais seule l'information | Regarder en noir et blanc | Un état se voit aussi par une forme ou un mot | important |
| CO-06 | Le logo se lit sur son fond | Regarder l'en-tête et le pied | Pas pâle, pas noyé | important |

## 5. États et clavier

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| ET-01 | Chaque élément cliquable réagit au survol | Passer la souris sur 5 tuiles, 3 liens, 1 bouton | Un changement visible (couleur, bordure, ombre, flèche) | détail |
| ET-02 | Le focus clavier se voit | **Sonde**, puis **appuyer vraiment sur Tab** 10 fois et regarder (la sonde ne fait que lire le CSS quand elle ne peut pas simuler le clavier) | Un contour ou un changement net sur chaque élément | important |
| ET-03 | L'ordre de Tab est logique, sans piège | Tab depuis le haut de page | De haut en bas, de gauche à droite, jamais bloqué | important |
| ET-04 | Un élément appuyé réagit | Cliquer en maintenant | Un retour visible | détail |
| ET-05 | Mouvement : court, et coupé si l'utilisateur le demande | Lire les transitions du CSS ; activer « réduire les animations » | 400 ms au plus ; aucun mouvement avec la préférence active | détail |

## 6. Navigation et liens

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| NA-01 | Lien sans nom | **Sonde** | Aucun | important |
| NA-02 | Lien qui ne mène nulle part (« # », sans adresse) | **Sonde** | Aucun | important |
| NA-03 | Lien interne qui s'ouvre dans un nouvel onglet | **Sonde** | Aucun : un lien du centre reste dans l'onglet | important |
| NA-04 | Lien interne écrit en dur avec un identifiant d'article ou de rubrique | **Sonde** et `controle_liens.py` | Utiliser le lien interne du centre | détail |
| NA-05 | Lien mort (404, erreur, accès refusé) | `controle_liens.py` sur tous les liens de l'accueil, d'un article, du pied | Aucun | bloquant |
| NA-06 | Redirections | `controle_liens.py` | Pas de chaîne de 3 ou plus ; remplacer l'ancienne adresse | détail |
| NA-07 | Chaque tuile et chaque bouton mène à la bonne page | Lire l'adresse de chaque tuile, **cliquer pour de vrai**, vérifier le titre d'arrivée | Titre d'arrivée = promesse de la tuile | bloquant |
| NA-08 | L'entrée courante du menu est marquée | Ouvrir un article, regarder le menu | Marquage net | détail |
| NA-09 | Le bouton Retour du navigateur ramène où l'on était | Cliquer deux liens, revenir | Retour exact, recherche conservée | important |

## 7. Recherche

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| RE-01 | La recherche trouve | Taper 3 mots pris dans le contenu, lancer | Le bon article dans les 5 premiers résultats | bloquant |
| RE-02 | Les suggestions s'affichent en entier | Taper 3 lettres, attendre 1,5 s, mesurer le menu | Rien n'est coupé par le bandeau, 5 suggestions lisibles | important |
| RE-03 | Aucun résultat : un message utile | Taper un mot absurde | Une phrase qui aide (autre mot, contact), pas une page vide | important |
| RE-04 | La touche Entrée lance la recherche, Échap ferme les suggestions | Essayer | Les deux marchent | détail |
| RE-05 | Les exemples de recherche sont cliquables et donnent un résultat | Cliquer chaque exemple | Aucun exemple sans résultat | important |
| RE-06 | Le texte d'exemple du champ de recherche tient dans le champ | **Sonde** à 390 px | Lisible en entier ; sinon le raccourcir (32 caractères au plus) | important |

## 8. Pages intérieures

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| PI-01 | Un article a titre, chapeau, texte, et un sommaire s'il est long | Ouvrir un article de plus de 600 mots | Les trois présents | détail |
| PI-02 | Colonne de texte à bonne largeur sur grand écran | Mesurer à 1700 px | 680 à 780 px | important |
| PI-03 | Le sommaire est une carte, pas un cadre sur toute la hauteur | Chercher les boîtes bordées dont la hauteur dépasse la moitié de la page | Aucune | important |
| PI-04 | Une page de rubrique n'est ni vide ni une liste en vrac | Ouvrir la plus grosse rubrique | Au-delà de 25 articles, une page d'entrée organisée | important |
| PI-05 | Les images d'un article ne débordent pas et ont un texte alternatif | Regarder à 390 px | Largeur maximale 100 % | important |

## 9. Fil d'Ariane et barres collantes

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| FB-01 | Le fil d'Ariane est juste et cliquable | Cliquer chaque niveau | Chaque niveau mène au bon endroit | important |
| FB-02 | Deux barres collées ne se recouvrent pas | **Sonde** | Aucun recouvrement | important |
| FB-03 | Rien ne se voit à travers une barre collée en défilant | Défiler de 5 crans sur un article long, regarder la barre | Fond opaque | important |

## 10. Mobile, tablette, grand écran

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| MO-01 | Aucun défilement horizontal | **Sonde** à 390 px | 0 px de débordement | bloquant |
| MO-02 | Balise viewport présente | **Sonde** | Présente | important |
| MO-03 | Zones cliquables confortables sur téléphone | **Sonde** à 390 px | 44 px ; jamais sous 24 px | détail |
| MO-04 | Le menu et la recherche sont utilisables au pouce | Les ouvrir et les fermer à 390 px | Rien de coupé, fermeture évidente | important |
| MO-05 | À 1700 px, ni trop serré ni trop vide | Capture à 1700 px | Contenu centré, largeur raisonnable, pas d'îlot perdu | important |

## 11. Langues

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| LA-01 | Le sélecteur de langue marche | Changer de langue, revenir | Même page dans l'autre langue | important |
| LA-02 | Aucun mélange de langues | Lire l'accueil dans chaque langue servie | Pas de texte d'une autre langue | important |
| LA-03 | Un bloc qui disparaît faute de traduction est dit, pas caché | Comparer l'accueil dans deux langues | Écart noté dans le rapport | détail |

## 12. Contenu

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| CT-01 | Pas de doublon de titre dans une même liste | Relire les listes | Aucun | détail |
| CT-02 | Aucun titre orphelin ou coupé | Relire titres de tuiles et cartes | Aucun | important |
| CT-03 | Image sans texte alternatif | **Sonde** | Aucune (alt vide permis si purement décorative) | important |
| CT-04 | Image cassée | **Sonde** | Aucune | bloquant |
| CT-05 | Aucun texte d'attente (« Lorem », « TODO », « exemple ») | Chercher dans la page | Aucun | bloquant |
| CT-06 | Aucun bloc vide ou sans contenu réel | Regarder chaque bloc | Aucun | important |
| CT-07 | Les moyens de contact sont réels, avec leurs horaires | Les relire et les tester | Exacts | bloquant |

## 13. Accessibilité

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| AC-01 | Langue de la page indiquée | **Sonde** | Présente | important |
| AC-02 | Zones cliquables non minuscules | **Sonde** | 24 px au moins ; sous 16 px = important, entre 16 et 23 px = détail | important |
| AC-03 | Titres bien hiérarchisés | **Sonde** | Un seul h1, pas de saut de niveau | important |
| AC-04 | Zoom à 200 % sans perte | Zoomer, regarder l'accueil et un article | Rien de coupé ni de superposé | important |

## 14. Nom dans Google et partage

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| SE-01 | Titre de page présent et court | **Sonde** | Rempli, 60 caractères environ | important |
| SE-02 | Nom du site (og:site_name) présent | **Sonde** | Présent. Absent mais porté par le titre (« Page · Nom du centre ») : détail. Absent partout : important. Sur les pages de parcours, le moteur peut ne pas l'écrire : le dire, ne pas promettre de le corriger | important / détail |
| SE-03 | Description de la page | **Sonde** | Présente | détail |
| SE-04 | Le nom affiché est celui du centre, pas un nom par défaut d'une autre organisation | Lire titre et og:site_name d'un article, d'une page de parcours et de l'accueil | Le bon nom partout. Faux : le réglage « nom dans Google » est vide ou erroné (se règle par l'API, voir `mindsay-help-center-design`, `references/coder.md` §2) | bloquant |

## 15. Vitesse ressentie

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| PF-01 | Le premier affichage est rapide | Recharger sans cache, compter | Contenu visible en 3 s | important |
| PF-02 | La page ne saute pas pendant le chargement | Regarder le chargement | Pas de décalage visible | détail |
| PF-03 | Le CSS du centre reste raisonnable | Lire sa taille | 100 Ko au plus, alerte à 80 Ko | détail |

## 16. Console et réseau

| N° | Contrôle | Comment tester | Seuil | Gravité |
|---|---|---|---|---|
| CN-01 | Aucune erreur dans la console | Lire la console après chargement et après un clic | Aucune erreur | important |
| CN-02 | Aucune requête en erreur | Lire la liste des requêtes réseau | Aucun 4xx ou 5xx (hors suivi publicitaire bloqué) | important |
| CN-03 | Aucun contenu en http dans une page https | Lire les avertissements | Aucun | important |
