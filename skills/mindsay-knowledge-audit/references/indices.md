# Les indices relevés par audit.py

Le script compare toute la base en quelques secondes. Il ne juge pas : il montre où lire. Il regarde la version que voit le lecteur, donc la version publiée, et le brouillon seulement si l'article n'a jamais été publié.

| Indice | Ce que le script a vu | Où il se trompe |
| --- | --- | --- |
| Liens internes cassés | Un lien vers un article absent de la base, ou pas encore publié | Presque jamais. Un lien vers une autre base est signalé comme absent |
| Dates dépassées | Une date passée dans une phrase qui parle du présent ou de l'avenir (« jusqu'au », « à partir du », « bientôt ») | « Depuis le 1er mars 2024, le retour est gratuit » peut rester vrai |
| Valeurs qui s'opposent | Deux articles donnent une durée, un prix ou un pourcentage différents, dans des phrases qui partagent leurs mots | Deux cas différents : retrait en magasin et livraison à domicile |
| Doublons possibles | Même titre, au moins la moitié du plus court reprise dans l'autre, ou presque les mêmes mots | Un encadré légal repris dans plusieurs articles |
| Vérification expirée, ou proche | La date de vérification de l'article, réglée dans Mindsay | L'article peut être exact : il faut seulement le relire |
| Mal notés | Au moins 3 votes « pas utile » des agents, et 40 % des votes | Le vote dit que l'article aide mal, pas qu'il est faux. Ce ne sont pas les votes du public |
| Sans canal | Publié, mais visible nulle part | Parfois voulu |
| Presque vides | Moins de 20 mots | Une page qui sert de sommaire |
| Brouillons oubliés | Un brouillon intouché depuis 90 jours | Un projet en pause |
| Sans description, jamais cités | Information seulement : ne donne jamais un verdict à elle seule | |

## Régler le script

- `--langue en` : une seule langue. Les textes de deux langues ne sont jamais comparés entre eux.
- `--max 50` : plus de lignes affichées. Le fichier `copie/audit.json` contient tout, avec le numéro de ligne et la phrase.
- `--aujourdhui 2026-06-30` : l'audit à une autre date.

## Ce que le script ne voit pas

- Une procédure dont les étapes ont changé sans qu'aucun chiffre ne change. Seule la liste des changements de la personne la révèle.
- Le texte des images et des vidéos.
- Deux articles qui disent la même chose avec un vocabulaire différent. En lisant `python3 $K/mindsay.py --base <id> tree`, repérez les titres proches.
- Les liens vers d'autres sites : `mindsay-help-center-review` les contrôle.
