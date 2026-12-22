# Le rapport et la boucle de correction

> **Quand lire** : à l'étape « Rendre compte », et quand on repart pour un deuxième ou troisième tour. Sommaire : 1 Ce que contient le rapport · 2 La note · 3 Un exemple · 4 La boucle · 5 Dire ce qui n'est pas vérifié.

## 1. Ce que contient le rapport

`python3 scripts/rapport.py <fichiers JSON> --nom "<centre>" --out rapport.md` produit, dans cet ordre :

1. La note sur 10 et le décompte (bloquants, importants, détails), le numéro du tour.
2. **Bloquants** : à corriger avant de montrer le centre.
3. **Importants** : on les voit tout de suite.
4. **Détails** : l'œil exigeant.
5. **Non vérifié** : ce qui n'a pas été regardé.
6. **Suite** : le prochain tour.

Chaque défaut porte : son numéro de grille, ce qui est faux, **une preuve** (une mesure de la sonde ou une capture, jamais « il me semble »), les pages touchées et **une correction proposée**.

Les constats faits à la main s'écrivent dans un fichier JSON :

```json
[{ "id": "TY-05", "gravite": "important", "titre": "Titre du bandeau coupé au trait d'union", "page": "accueil à 390 px",
   "preuve": "captures/accueil-390.png", "correction": "Écrire le titre avec un trait d'union insécable." }]
```

## 2. La note

10, moins 1,5 par défaut bloquant, 0,5 par défaut important, 0,1 par détail. Un même défaut vu sur plusieurs pages compte une fois, plus 20 % par page de plus (au plus le double). Un bloquant plafonne la note à 6. Le sens :

| Note | Ce que ça veut dire |
|---|---|
| 9 à 10 | À montrer. Il ne reste que des détails |
| 7 à 8,9 | Propre, quelques importants à reprendre |
| 5 à 6,9 | Des défauts visibles : ne pas montrer à un client |
| moins de 5 | À reprendre avant toute autre chose |

La note ne mesure pas la beauté : un centre sans défaut peut être banal. Elle se complète d'une phrase de jugement, écrite à la main, sur le caractère du design.

## 3. Un exemple de ligne

> - **[TY-03] Texte coupé par « … » : l'information est perdue** (accueil, article)
>   - Mesure : div.carte-titre « Comment connecter votre boîte de réception partagée à… »
>   - Correction proposée : Laisser le texte passer à la ligne au lieu de le couper avec « … ».

## 4. La boucle

1. **Tour 1** : mesurer toutes les pages choisies, rendre le rapport.
2. Corriger **tous les bloquants**, puis les importants. Republier si besoin : le document publié reste 60 secondes en cache, recharger sans cache avant de revérifier.
3. **Tour 2** : repasser les mêmes pages avec les mêmes sondes. Le rapport dit ce qui est corrigé et ce qui reste.
4. **Tour 3** si besoin. On s'arrête à zéro bloquant et zéro important. Au troisième tour, on arrête quand même et on dit ce qui reste et pourquoi.
5. Chaque correction qui crée un nouveau défaut se note : c'est souvent un signe que la cause est ailleurs.

## 5. Dire ce qui n'est pas vérifié

Toujours une section « Non vérifié ». Exemples : le survol à la souris ; une langue non servie ; le mode intégré dans un vrai site ; une page qui demande de se connecter ; un fond en image que la sonde ne mesure pas. « Tout est parfait » sans cette section n'est pas un rapport.
