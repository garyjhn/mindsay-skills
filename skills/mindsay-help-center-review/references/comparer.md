# Comparer à une maquette ou à un autre centre

> **Quand lire** : quand la personne donne une maquette (design, capture, lien Figma) ou un centre de référence (« fais comme celui-là ») et que la vérification doit dire à quel point le centre s'en approche. Sommaire : 1 Choisir la référence · 2 Préparer deux vues comparables · 3 Mesurer les écarts · 4 Tableau des tolérances · 5 Juger sans mesure.

## 1. Choisir la référence

| Ce que la personne donne | Comment l'obtenir | À dire |
|---|---|---|
| Un lien Figma, si un connecteur Figma est actif dans la session | Demander à Claude de lire le cadre voulu (tailles, couleurs, polices, espacements) | « Lu depuis la maquette : valeurs exactes » |
| Un export ou une capture de la maquette | Ouvrir l'image ; mesurer sur l'image (largeurs, marges, couleurs au compte-gouttes) | « Mesuré sur une capture : précision de quelques pixels » |
| Un autre centre d'aide en ligne | L'ouvrir dans un second onglet, même largeur de fenêtre | « Comparé à un site en ligne ; nous ne copions ni texte ni visuel » |
| Rien | Pas de comparaison : la grille seule suffit | — |

Sans connecteur Figma, ne jamais prétendre avoir « lu la maquette » : dire qu'on a travaillé sur une image.

## 2. Préparer deux vues comparables

- Même largeur de fenêtre pour les deux : 1440 px, puis 390 px.
- Même page : accueil avec accueil, article avec article.
- Même état : sans survol, sans fenêtre ouverte, recherche vide.
- Capturer les deux, de haut en bas, par tranches de 900 px.

## 3. Mesurer les écarts

Pour chaque zone (bandeau, raccourcis, rubriques, article, pied de page), relever dans le centre avec une sonde (`getComputedStyle` sur l'élément) et dans la référence (valeurs lues ou mesurées) :

```js
const e = document.querySelector('<sélecteur>'); const s = getComputedStyle(e);
JSON.stringify({ taille: s.fontSize, graisse: s.fontWeight, police: s.fontFamily.split(',')[0], couleur: s.color, fond: s.backgroundColor,
  rayon: s.borderRadius, marge: s.padding, hauteur: Math.round(e.getBoundingClientRect().height), largeur: Math.round(e.getBoundingClientRect().width) })
```

## 4. Tableau des tolérances

| Mesure | Tolérance | Au-delà |
|---|---|---|
| Taille de police | ± 1 px | important |
| Famille de police | identique, ou de même nature si le fichier n'est pas disponible (à dire) | important |
| Graisse | identique | détail |
| Couleur | écart perceptible nul : même valeur à ± 3 par canal ; toute autre est un écart | important |
| Rayon des coins | ± 2 px | détail |
| Marges et espacements | ± 4 px (± 8 px au-dessus de 48 px) | important |
| Largeur de contenu | ± 8 px | détail |
| Hauteur d'un bandeau | ± 24 px | détail |
| Ordre des blocs | identique | important |
| Présence d'un bloc | présent ou absent comme la référence | important |

Un écart voulu par la personne (« garde notre bleu, pas celui de la maquette ») se note « écart accepté » et ne compte pas.

## 5. Juger sans mesure

À côté, une note de 1 à 5, avec une phrase chacune : ressemblance générale · rythme (les mêmes respirations) · caractère (la même personnalité) · finition (même soin des détails). Une note basse sans mesure se prouve par une capture annotée.
