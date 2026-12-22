# Faire un centre d'aide beau (et utile)

> **Quand lire** : à l'étape 7, quand le brouillon est écrit et qu'il faut le regarder, le comparer au site de la marque et corriger. Pour pousser le design plus loin, passer au skill `mindsay-help-center-design`.

Un centre d'aide n'est pas une vitrine : on y vient avec un problème. Beau = **calme, lisible, rapide à lire, reconnaissable**. Pour pousser le résultat au-delà d'un brouillon propre : skill `mindsay-help-center-design` (direction artistique, gestes signature).

## Les règles qui font la différence
1. **Un accent, un rayon, une famille de formes.** Une couleur d'action (la principale), un `radius`, un style de carte. Tout le reste est neutre. Pas de dégradé, pas d'ombre sur ce qui est à plat.
2. **La recherche d'abord.** Le bandeau sert la recherche : titre court (≤ 8 mots) en question ou en verbe, exemples de recherche réels (3 vues par les clients, pas des mots-clés).
3. **Hiérarchie visible en plissant les yeux** : bandeau → raccourcis/urgence → rubriques → questions → contact. Pas plus de 5 blocs à l'accueil.
4. **Le contact ne se cache pas, il ne crie pas.** Après les réponses, avant le pied ; en tête seulement si l'urgence est le sujet (banque, santé).
5. **Contraste et taille** : texte ≥ 4,5:1 (`contrast.py`), corps ≥ 16 px, cibles cliquables larges (lignes d'article 44 px).
6. **Des mots de visiteur, pas de service.** « Modifier mon billet », pas « Gestion des réservations ». Chaque tuile = un verbe ou un objet que le visiteur a en tête.
7. **Densité adaptée au secteur** : transport/énergie = dense et factuel ; voyage/commerce = aéré, plus d'image ; banque/santé = sobre, angles peu arrondis.
8. **Typographie** : deux familles au plus, une pour les titres (poids marqué), une pour le texte ; `titleCase` uppercase seulement si la marque le fait déjà.
9. **Mouvement** : transitions ≤ 150 ms, aucune animation décorative (le préset l'impose, `prefers-reduced-motion` respecté).

## Ce qui fait « fabriqué par une IA » : à éviter
- Titres génériques (« Bienvenue dans notre centre d'aide »), sous-titres de vente.
- Trois cartes identiques avec icône et lorem de bénéfice ; dégradés violet/bleu ; coins très ronds partout ; ombres épaisses.
- Emojis en guise d'icônes ; textes alignés au centre sur de longs paragraphes.
- Des composants « pour remplir » : un composant sans contenu réel est supprimé (le générateur ne l'invente pas).

## Boucle de vérification (3 tours au plus)
1. Rendre (SKILL.md, étape 7) : capture de l'accueil, d'une section, d'un article, du téléphone si possible.
2. Mettre **côte à côte** avec le site de la marque : même famille de couleurs, même gravité typographique, même ton ?
3. Corriger dans cet ordre : contenu des blocs → réglages (thème, bandeau) → préset CSS → CSS sur mesure (`css_extra`, noms publics seulement).
4. À 390 px (téléphone), vérifier trois choses vues en essai réel : le titre du bandeau ne se coupe pas au milieu d'un mot composé (écrire « pouvons‑nous » avec un trait d'union insécable), le texte d'exemple de la recherche tient dans le champ (32 caractères au plus), aucun défilement horizontal.
5. Relancer `build_document.py` + `validate_document.py` + `apply_centre.py --centre <id>` (reprend le même centre).
