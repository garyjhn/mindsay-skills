# Dépannage

Cherchez votre message dans la première colonne.

| Ce que vous voyez | Cause | Que faire |
| --- | --- | --- |
| « Configuration incomplète : il manque MINDSAY_API_KEY » | Pas de clé trouvée | Créer la clé (**Paramètres › Intégrations › Clés API**) et l'écrire dans `~/.config/mindsay/.env` |
| « La clé d'API est refusée (401) » | Clé copiée en partie, révoquée ou expirée | En créer une nouvelle, la recopier en entier, relancer `doctor` |
| « Droit manquant (403) » | La clé n'a pas le droit demandé, ou n'appartient à aucun groupe qui ouvre la base | Demander à un administrateur le droit (lire, créer, modifier, publier, supprimer) ou l'accès à la base |
| « Cet espace a plusieurs bases » | `--base` oublié | Relancer avec `--base <id>` (voir `bases`) |
| « correspond à plusieurs articles » | Titre en doublon | Utiliser l'identifiant donné dans la liste |
| « titre exact ou identifiant requis » | Écriture visée par un morceau de titre | Donner le titre complet ou l'identifiant (`find`) |
| « Cet article a un brouillon en cours » | Un brouillon non publié existe, peut-être d'un collègue | Le lire (`read`), puis `--ecraser-brouillon` seulement si la personne veut le remplacer |
| « ce fichier ferait disparaître des blocs de l'article » | Le fichier ne contient plus un encadré, des étapes… que l'article a | Repartir du markdown lu (`read --format md`) où ils sont écrits en `:::`, ou `--accepter-perte` si leur perte est voulue |
| « Bloc riche mal écrit, ligne N… » | Directive `:::` non fermée, titre `####` manquant, bloc placé là où l'éditeur le refuse | Corriger la ligne indiquée (voir `references/blocs.md`) |
| « À savoir : ces blocs n'ont pas d'écriture lisible… » | Cellules fusionnées, encadré dans une liste… | Rien : laisser les `::::brut` en place, ils repartent à l'identique |
| « image introuvable à côté du fichier markdown » | Chemin faux, ou image hors du dossier | Placer l'image dans le dossier du fichier markdown |
| « Le document n'est pas valide, rien n'a été envoyé » | Un bloc que l'éditeur ne saurait pas ouvrir | Corriger les lignes listées |
| « Confirmation requise » | Action visible ou irréversible, sans terminal | Montrer le message à la personne ; si elle accepte, relancer avec `--oui` |
| « La bibliothèque markdown-it-py manque » | `setup.sh` jamais lancé | `bash scripts/setup.sh` |
| Article publié mais introuvable dans le centre d'aide | Aucun canal | `channels <article> --canaux centre-aide` |
| La modification n'apparaît pas en ligne | Elle est dans le brouillon | `publish` après accord |
| « Connexion impossible » | Réseau, VPN ou adresse | Vérifier la connexion ; `MINDSAY_CORE_URL` pour un autre environnement |
| Erreur 5xx à la publication | Panne passagère du serveur | Le client réessaie 3 fois ; sinon relancer 1 minute plus tard |

Une fausse manœuvre : `ls ~/mindsay-sauvegardes/` puis `restore <fichier>` remet le texte d'avant en brouillon.

Documentation Mindsay : [Les clés API](https://app.mindsay.io/fr/docs/3152-les-cles-api) · [Permissions de contenu](https://app.mindsay.io/fr/docs/3146-permissions-de-contenu) · [Choisir où un article est diffusé](https://app.mindsay.io/fr/docs/3102-choisir-ou-un-article-est-diffuse).
