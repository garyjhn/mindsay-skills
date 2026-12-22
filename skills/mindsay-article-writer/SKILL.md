---
name: mindsay-article-writer
description: "Écrit, réécrit, raccourcit, met en page et relit un article de centre d'aide ou de base de connaissance : tutoriel, FAQ, fonctionnalité, référence, dépannage. Choisit l'emplacement et les blocs de l'éditeur Mindsay (étapes, encadrés, onglets, cartes…), puis mesure la clarté du résultat. À utiliser dès qu'on demande « écris », « réécris », « raccourcis », « relis », « mets en page » ou « rends plus clair » un article d'aide, même sans citer Mindsay. Also for: write, rewrite or review a help center article. Pas pour un article de blog ni une documentation de code."
---

# Écrire un article de centre d'aide

Vous rendez un article que le lecteur parcourt en quelques secondes et suit sans se tromper. Un lecteur de centre d'aide ne lit pas, il cherche : il arrive avec une tâche, survole les titres, lit une section et repart.

## Avant de commencer

- **Python 3** suffit, sans rien installer. Les chemins ci-dessous partent du dossier de ce skill.
- **Aucun accès à Mindsay n'est nécessaire pour écrire** : un texte collé ou un fichier markdown suffit.
- **Pour lire la base, créer l'article et le publier**, utilisez le skill voisin `mindsay-knowledge-base`. S'il est absent, demandez où ranger l'article et rendez le markdown.

## Deux règles qui priment sur tout

**Zéro invention.** Un nom de bouton, un délai, une limite, une conséquence : si le fait n'est ni dans la demande, ni dans le texte d'origine, ni à l'écran, écrivez `[À VÉRIFIER : …]` dans l'article. Une section que le gabarit demande et que l'original n'avait pas suit la même règle. Un marqueur restant bloque la publication.

**Rien n'est publié sans accord.** Créez un brouillon, montrez-le, attendez l'accord explicite de la personne.

## Le déroulé

Copiez cette liste dans votre réponse et cochez au fur et à mesure.

```
- [ ] 1. Emplacement regardé et validé
- [ ] 2. Texte d'origine, captures et articles voisins lus
- [ ] 3. Brief écrit
- [ ] 4. Texte écrit selon le gabarit et les règles
- [ ] 5. Blocs choisis, page composée
- [ ] 6. Mesure : aucun point à corriger, longueur tenue
- [ ] 7. Relecture des faits et des liens
- [ ] 8. Brouillon créé et contrôlé
```

1. **Regardez où écrire.** Quelle base, quelle section, quel article parent ? Un article existe-t-il déjà ? Méthode : [emplacement.md](references/emplacement.md).
2. **Lisez l'existant** : le texte, chaque capture (elle donne les vrais noms de boutons), le parent et deux voisins. Sans texte de départ, demandez les faits : qui, quoi, où cliquer.
3. **Écrivez le brief** en cinq lignes : *emplacement*, *lecteur*, *tâche* (un verbe), *résultat* (ce qu'il voit quand c'est réussi), *type*. Deux tâches ? Dites-le : ce sont deux articles.
4. **Écrivez le texte** avec le gabarit du type ([gabarits.md](references/gabarits.md)) et les règles ([regles.md](references/regles.md)). L'essentiel :
   - la première phrase dit ce que le lecteur va pouvoir faire, et ce qu'il y gagne ;
   - une étape = un verbe, l'endroit, l'élément en gras, 25 mots au plus ;
   - un titre tous les 150 mots, des paragraphes de 60 mots au plus ;
   - le mot courant d'abord, le terme technique une fois entre parenthèses ;
   - ce qui est expliqué ailleurs se renvoie par un lien ([liens.md](references/liens.md)).
5. **Composez la page.** Choisissez les blocs avec [blocs.md](references/blocs.md), écrivez-les avec le [guide des blocs](references/guide-des-blocs.md). Trois blocs enrichis au plus, chacun pour une raison. Un exemple complet et commenté : [article-modele.md](references/article-modele.md).
6. **Mesurez, corrigez, recommencez**, trois tours au plus (section suivante).
7. **Relisez les faits.** Pour chaque chemin de menu, prérequis, durée et conséquence, retrouvez la source. Sinon, `[À VÉRIFIER]`. Pour un article long ou sensible (paiement, sécurité, données), faites-le relire comme par un client sans bagage technique : « Qu'est-ce que vous n'avez pas compris ? Où vouliez-vous une image ? »
8. **Créez le brouillon et contrôlez-le** avec `mindsay-knowledge-base` : `create`, puis `check`. Après accord et publication, ouvrez la page publique et regardez-la.

## Mesurer

Enregistrez le texte avec son titre en première ligne (`# Titre`).

```bash
python3 -I scripts/mesurer_article.py article.md --type configuration
python3 -I scripts/mesurer_article.py avant.md apres.md --type configuration --comparer
```

- Types : `fonctionnalite`, `configuration`, `reference`, `depannage`, `guide`, `rubrique`.
- **À CORRIGER** bloque : corrigez chaque ligne. **À VÉRIFIER** conseille : tranchez en relisant.
- Code de sortie : 0 rien à corriger, 1 au moins un point, 2 erreur d'usage.
- Une réécriture ne rallonge pas : plus courte si l'original dépasse 600 mots, 30 % de plus au maximum sinon.

Le script mesure la forme. Il ne sait pas si l'article dit vrai.

## Ce que vous rendez

```markdown
## Brief
Emplacement : … · Lecteur : … · Tâche : … · Résultat : … · Type : …

## Diagnostic
| Constat dans l'article | Correction |
|---|---|
(huit lignes au plus, la plus gênante pour le lecteur d'abord)

## Article
Titre : … · Description : …
(markdown complet, sections à partir de ##, blocs en :::)

## À faire vérifier
(chaque [À VÉRIFIER], et tout ce que la réécriture a dû préciser)

## Mesures
(avant et après)
```

- **Un article neuf** : pas de diagnostic.
- **Une relecture seule** : brief, diagnostic (chaque ligne cite le passage), points à vérifier, mesures. N'écrivez pas l'article et ne modifiez pas le fichier ; proposez la réécriture en dernière ligne.

## Exemples

**Demandes** : « Écris l'article "Connecter votre boîte mail" pour un client débutant. » · « Raccourcis cette page. » · « Mets en page ce texte avec les bons blocs. » · « Relis sans réécrire. »

**Une ouverture**
- Avant : « Cette page explique comment connecter une boîte mail. Il est important de noter que l'opération est simplement réalisable en quelques clics. »
- Après : « Connectez votre boîte mail pour recevoir les messages de vos clients dans une boîte partagée. Comptez 5 minutes. »

**Une étape**
- Avant : « Il faut ensuite aller dans les paramètres, où vous trouverez un onglet Intégrations, puis cliquer sur le bouton qui permet d'ajouter une nouvelle boîte. »
- Après : « Dans **Paramètres > Intégrations**, cliquez sur **Ajouter une boîte mail**. »

## Références

| À lire | Quand |
| --- | --- |
| [emplacement.md](references/emplacement.md) | Étape 1 : où écrire, doublons, titre, description |
| [gabarits.md](references/gabarits.md) | Étape 4 : le plan de chacun des six types |
| [regles.md](references/regles.md) | Étape 4, et quand le script cite un numéro de règle |
| [liens.md](references/liens.md) | Étape 4 : quand et comment renvoyer vers un autre article |
| [blocs.md](references/blocs.md) | Étape 5 : choisir et doser les blocs |
| [guide-des-blocs.md](references/guide-des-blocs.md) | Étape 5 : la fiche de chaque bloc, avec un exemple à copier |
| [article-modele.md](references/article-modele.md) | Étape 5 : un article entier, commenté bloc par bloc |

Documentation Mindsay : [Écrire et publier votre premier article](https://app.mindsay.io/fr/docs/3096-ecrire-et-publier-votre-premier-article) · [Utiliser les blocs de l'éditeur](https://app.mindsay.io/fr/docs/3098-utiliser-les-blocs-de-l-editeur) · [Référence des blocs](https://app.mindsay.io/fr/docs/3110-reference-des-blocs-de-l-editeur).
