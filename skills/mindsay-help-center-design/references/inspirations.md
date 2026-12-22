# Inspirations : ce que font les centres d'aide qui sont beaux et utiles

**Quand lire** : à la phase de conception, avant d'écrire le concept en 5 lignes, ou quand un centre « fonctionne mais ne donne rien ». Ce fichier réunit 14 principes relevés sur des centres d'aide publics de grandes sociétés (Notion, Stripe, Linear, Shopify) et sur des centres soignés qu'on a déjà faits. On n'y copie ni texte, ni couleur, ni logo : on prend l'**idée**, on la refait avec l'ADN de la marque.

Sommaire : A Structure de l'accueil (1 à 4) · B Recherche (5 à 6) · C Densité et ton (7 à 9) · D Détails qui font la différence (10 à 14) · Comment regarder un centre d'aide.

## A. Structure de l'accueil

**1. La question d'abord.** Le titre est une question ou un verbe (« En quoi pouvons-nous vous aider ? », « Une question sur votre commande ? »), jamais un slogan. Les centres de Notion et de Shopify ouvrent ainsi, très grand, sans décor autour. *Avec le Studio* : le titre du bandeau, huit mots au plus.

**2. Cinq blocs au plus à l'accueil.** Les centres les plus lisibles empilent : recherche, entrées principales, rubriques, nouveautés, contact. Au-delà, le visiteur ne sait plus où regarder. *Avec le Studio* : un composant par intention ; retirer un bloc plutôt que d'en ajouter un.

**3. Les entrées principales sont des cartes avec une image ou une icône, pas une liste de liens.** Notion montre six « sujets populaires » en cartes douces avec une petite illustration ; Linear range ses cartes en quatre colonnes, l'icône en haut, le titre et une phrase en bas. *Avec le Studio* : le composant « liens » en tuiles, une icône par tuile, un motif propre à chacune (voir « tuiles bento » dans `design.md`).

**4. Chaque rubrique montre ses trois meilleurs articles.** Shopify liste, sous chaque titre de rubrique, trois liens : le visiteur peut cliquer sans ouvrir la rubrique. *Avec le Studio* : une page d'entrée de rubrique (« par où commencer ») pour les grosses rubriques, ou le composant « articles » épinglés.

## B. Recherche

**5. La recherche est la vedette, et elle est large.** Champ plein de la largeur du contenu, grand, avec un exemple de recherche en pastilles dessous (Notion en met quatre : facturation, partage…). Chez Stripe, c'est le premier élément de la page, avant tout le reste. *Avec le Studio* : exemples de recherche = les trois questions que les clients posent le plus (jamais des mots-clés internes).

**6. Les suggestions pendant la frappe sont entières.** Un menu coupé par le bandeau fait perdre confiance. *Avec le Studio* : `clip-path` plutôt que `overflow:hidden` (voir `pieges.md`) ; contrôler en tapant un mot réel.

## C. Densité et ton

**7. La densité suit le métier.** Un centre où l'on vient régler un problème pressé (paiement, panne) est dense et factuel : liste d'articles avec un extrait et une étiquette de thème, comme chez Stripe. Un centre où l'on vient découvrir (outil, boutique) est aéré, avec de la place pour l'image. *Avec le Studio* : choisir « liste » ou « cartes » pour le composant « articles » selon cela.

**8. Un seul accent de couleur, réservé à l'action.** Notion reste en noir, blanc et gris, et ne met de la couleur que sur le bouton principal. Linear reste presque monochrome. La couleur sert à dire « clique ici », jamais à décorer. *Avec le Studio* : une couleur d'action, une encre, un fond ; le reste en teintes de la même famille.

**9. Le ton est celui du visiteur.** « Retourner un article », pas « Gestion des retours ». Les libellés des cartes reprennent les mots que le client tape dans la recherche. *Avec le Studio* : relire les titres d'articles à voix haute ; si un client ne les dirait pas, les réécrire dans la base (hors de ce skill).

## D. Détails qui font la différence

**10. Une carte, deux zones.** Chez Linear, l'image ou l'icône occupe le haut de la carte, séparée du texte par un trait fin : la carte a l'air construite. *Avec le Studio* : bande d'illustration en `::before` de la carte de rubrique, texte dessous.

**11. Un rail de navigation à gauche, regroupé par intitulés discrets.** Notion et Linear gardent le plan du site visible : petits titres de groupe, icônes, la page courante surlignée. *Avec le Studio* : menu à gauche des pages intérieures, pastille sur la page courante, titres entiers (pas de « … »).

**12. Les nouveautés tiennent en deux cartes ou une frise courte.** Notion en montre deux, très grandes, avec une phrase ; une frise de trois à cinq entrées dit la même chose en moins de place. Une frise qu'on ne met plus à jour est pire que rien. *Avec le Studio* : composant « articles » trié par récence, quatre entrées.

**13. Le contact ne se cache pas et ne crie pas.** Notion et Stripe terminent par quatre sorties claires (parler à quelqu'un, la communauté, la documentation, un expert) avec une icône et une phrase chacune. *Avec le Studio* : le composant « contact » en panneau en bas de l'accueil, jamais plus de quatre canaux, horaires exacts.

**14. Un pied de page sobre qui rappelle la marque.** Colonnes courtes, un rappel de langue, aucune ornementation. *Avec le Studio* : pied de la couleur de l'encre (direction Nuit) ou d'un fond teinté (direction Clair).

## Comment regarder un centre d'aide pour s'en inspirer
1. Ouvrir 3 ou 4 centres d'aide **du même secteur** et d'un secteur voisin ; lecture seule, une requête par seconde au plus, jamais d'envoi de formulaire.
2. Pour chacun, relever en 5 lignes : ce qu'on voit sans défiler, le nombre de blocs, la place du contact, le ton, un détail malin.
3. Écrire en une phrase ce qu'on **refera** (jamais une couleur, un texte ou un visuel copiés) et ce qu'on **évitera**.
4. Comparer au concept en 5 lignes : si tout vient d'un seul centre, c'est une copie ; si deux principes se contredisent, trancher en pensant au visiteur pressé.
