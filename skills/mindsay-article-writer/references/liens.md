# Renvoyer vers un autre article

Un bon article ne dit pas tout : il fait ce qu'il a à faire, puis renvoie le lecteur vers l'article qui traite le reste. Renvoyer plutôt que répéter garde chaque article court, et une correction faite à un endroit vaut partout.

## Sommaire
- Quand renvoyer
- Comment renvoyer
- Comment trouver l'article visé
- Les erreurs qui reviennent
- Quand la réponse n'est pas dans la base

## Quand renvoyer

| Situation | Le renvoi |
| --- | --- |
| Le lecteur doit avoir fait autre chose avant | Dans « Avant de commencer » : « Votre boîte mail doit être connectée ([Connecter votre boîte mail](#/article/…)). » |
| Une notion est expliquée ailleurs | Un lien sur le terme, à sa première apparition seulement |
| Un détail long ne sert qu'à certains lecteurs | Une phrase et un lien vers l'article du détail, au lieu d'un paragraphe de plus |
| Un problème a son propre article de dépannage | Un lien dans la section « Limites » ou « Si ça ne marche pas » |
| Le lecteur a fini et veut continuer | « Étapes suivantes » : un à trois liens, chacun suivi d'une phrase |
| L'article parent donne le contexte | Un lien vers le parent en tête ou en fin d'article |

Un article qui répète une procédure déjà écrite ailleurs est un article à raccourcir : gardez la procédure à un seul endroit, le plus proche de la tâche, et renvoyez vers elle.

## Comment renvoyer

**Dans la même base, utilisez le lien interne de l'éditeur** : `[Connecter votre boîte mail](#/article/<identifiant complet de l'article>)`. Il suit l'article quand on le renomme ou le déplace, il s'ouvre dans le même onglet, et Mindsay peut signaler un lien cassé. Une adresse écrite en dur (`https://app.mindsay.io/...`) ne suit rien.

**Vers une autre base ou un autre site**, utilisez l'adresse publique complète de l'article, en vérifiant qu'il est publié.

**Le texte du lien dit où il mène.** Le titre de l'article visé, ou un groupe verbal qui le résume : « [Connecter votre boîte mail](…) ». Jamais « cliquez ici », « ce lien » ou « voir plus » : un lecteur qui parcourt la page, un lecteur d'écran et un assistant IA ne savent pas où ça mène.

**Un lien par notion, à la première apparition.** Répéter le même lien dix fois dans l'article le noie.

**Dans les cartes « Étapes suivantes »**, chaque carte porte un titre et une phrase qui dit ce que le lecteur y fait :

```markdown
:::cards
#### Ajouter une signature {icon=lightning href=#/article/<identifiant>}

Ajoutez votre signature à toutes les réponses envoyées depuis cette boîte.
:::
```

## Comment trouver l'article visé

Avec le skill `mindsay-knowledge-base`, la commande `link` donne le lien prêt à coller et signale les articles non publiés :

```bash
python3 $S/mindsay.py --base <id> link "boîte mail"
# [Connecter votre boîte mail](#/article/<identifiant>)
```

Vérifiez son statut : un lien vers un brouillon mène nulle part pour un lecteur. Pour un article qui n'existe pas encore, ne devinez pas son identifiant : écrivez le lien en clair (« [À VÉRIFIER : article sur la signature] ») et signalez-le dans les points à faire vérifier, ou créez d'abord l'article visé.

Sans accès à Mindsay, demandez à la personne le titre exact de l'article visé et laissez le lien à poser dans l'éditeur.

Après l'écriture, `check "<titre>"` contrôle que chaque lien interne mène à un article de la base.

## Les erreurs qui reviennent

- **Un lien vers un brouillon ou un article retiré** : le lecteur arrive sur une erreur.
- **Une adresse écrite en dur** pour un article de la même base.
- **« Voir cet article »** : le texte du lien ne dit pas lequel.
- **Un lien dans chaque phrase** : au-delà de quelques liens par section, plus aucun ne ressort.
- **Une procédure recopiée** de l'article voisin : elle sera fausse le jour où l'un des deux change.
- **Aucun renvoi en fin d'article** : le lecteur arrive au bout sans savoir où aller.

## Quand la réponse n'est pas dans la base

Si la question porte sur Mindsay lui-même (comment fonctionne l'éditeur, une base, un centre d'aide, une publication), la réponse est dans la documentation publique de Mindsay : <https://app.mindsay.io/fr/docs>. Consultez-la avant de deviner, et citez l'article trouvé quand vous renvoyez le lecteur.

Quand c'est votre propre produit que le lecteur ne comprend pas et que la base n'a pas d'article dessus, ne comblez pas le trou par une supposition : marquez `[À VÉRIFIER : …]` et proposez de créer l'article manquant.
