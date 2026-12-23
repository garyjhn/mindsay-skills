# Skills Mindsay

Créez et entretenez votre base de connaissance et votre centre d'aide [Mindsay](https://mindsay.ai) en le demandant à Claude.

Un *skill* est un mode d'emploi que Claude lit au bon moment : il connaît vos blocs, vos règles de publication et votre centre d'aide, sans que vous ayez à les expliquer.

*[Read this page in English](README.en.md)*

```mermaid
flowchart LR
    idee([Une question<br/>de vos clients]) --> ecrire[Écrire un bel article]
    site([Votre site]) --> synchro[Synchroniser des pages]
    ancien([Votre ancien<br/>centre d'aide]) --> copier[Copier le centre]
    ecrire --> base[(Votre base<br/>Mindsay)]
    synchro --> base
    copier --> base
    base --> monter[Monter le centre<br/>à vos couleurs]
    monter --> soigner[Soigner le design]
    soigner --> controler[Contrôler]
    controler --> enligne([Centre d'aide<br/>en ligne])
    demandes([Les demandes<br/>de vos clients]) --> manques[Trouver les<br/>articles manquants]
    manques --> ecrire
    base <--> menage[Faire le ménage]
    base <--> changement[Répercuter<br/>un changement]
```

## Installer

Dans Claude Code :

```
/plugin marketplace add garyjhn/mindsay-skills
/plugin install mindsay@mindsay-skills
```

Avec un autre outil compatible avec les skills :

```bash
npx skills add garyjhn/mindsay-skills
```

Pour installer à la main, copiez **tous** les dossiers de `skills/` dans `~/.claude/skills/` : certains s'appuient sur leurs voisins.

### Relier votre espace Mindsay

1. Dans Mindsay, ouvrez **Paramètres › Intégrations › Clés API** et créez une clé avec les permissions utiles. Voir [Les clés API](https://app.mindsay.io/fr/docs/3152-les-cles-api).
2. Écrivez-la vous-même dans le fichier `~/.config/mindsay/.env`, jamais dans la conversation :
   ```
   MINDSAY_API_KEY=msk_…
   ```
3. Demandez à Claude : « Liste mes bases Mindsay. »

Vous pouvez commencer sans clé : écrire un article, contrôler un centre d'aide public et essayer un design n'en demandent pas.

## Choisir un skill

Vous n'avez pas à retenir ces noms : Claude choisit le skill d'après votre demande.

### Écrire et tenir la base

| Skill | Ce que vous obtenez | Demandez par exemple |
| --- | --- | --- |
| [mindsay-article-writer](skills/mindsay-article-writer/SKILL.md) | Un article clair, bien composé, avec les bons blocs | « Écris un article pour changer d'adresse de livraison » |
| [mindsay-knowledge-base](skills/mindsay-knowledge-base/SKILL.md) | Vos articles lus, corrigés, rangés et publiés | « Remplace 48 heures par 72 heures dans l'article Livraison » |
| [mindsay-external-source](skills/mindsay-external-source/SKILL.md) | Les pages utiles de votre site, propres et à jour | « Synchronise les pages Livraison de notre site » |

### Garder la base juste

| Skill | Ce que vous obtenez | Demandez par exemple |
| --- | --- | --- |
| [mindsay-knowledge-audit](skills/mindsay-knowledge-audit/SKILL.md) | La liste des articles périmés, en double ou contradictoires, avec la phrase qui le prouve | « Fais le ménage dans notre base » |
| [mindsay-knowledge-gaps](skills/mindsay-knowledge-gaps/SKILL.md) | Les articles à écrire en premier, d'après les demandes de vos clients | « Voici un export de tickets : quels articles nous manquent ? » |
| [mindsay-change-rollout](skills/mindsay-change-rollout/SKILL.md) | Une information mise à jour partout, avec l'avant et l'après de chaque phrase | « Le délai de retour passe de 30 à 45 jours » |

### Créer le centre d'aide

| Skill | Ce que vous obtenez | Demandez par exemple |
| --- | --- | --- |
| [mindsay-help-center-setup](skills/mindsay-help-center-setup/SKILL.md) | Un brouillon à vos couleurs, à partir de votre site | « Crée notre centre d'aide à partir de notre site » |
| [mindsay-help-center-design](skills/mindsay-help-center-design/SKILL.md) | Un design sur mesure, avec des pages de parcours | « Notre centre d'aide ressemble à tous les autres, refais-le » |
| [mindsay-help-center-clone](skills/mindsay-help-center-clone/SKILL.md) | Votre centre d'aide actuel recopié dans Mindsay | « Migre ce centre d'aide dans Mindsay » |
| [mindsay-help-center-review](skills/mindsay-help-center-review/SKILL.md) | Un rapport noté, avec preuves et corrections | « Vérifie notre centre d'aide, sois pointilleux » |

### Aller plus loin

| Skill | Ce que vous obtenez | Demandez par exemple |
| --- | --- | --- |
| [mindsay-api](skills/mindsay-api/SKILL.md) | Des bases, des sections, des accès et des imports en nombre | « Crée une base avec trois sections, puis importe ces 200 articles » |

## Composer un bel article

Le [guide des blocs](skills/mindsay-article-writer/references/guide-des-blocs.md) explique chaque bloc de l'éditeur : quand l'utiliser, comment le réussir, ce que voit le lecteur. L'[article modèle](skills/mindsay-article-writer/references/article-modele.md) les montre ensemble, commentés.

| Votre lecteur doit… | Le bloc |
| --- | --- |
| Suivre une procédure | Étapes |
| Éviter une erreur | Encadré |
| Choisir selon son cas (iPhone ou Android) | Onglets |
| Trouver un cas rare sans gêner les autres | Bloc repliable |
| Continuer vers un autre article | Cartes ou bouton |
| Comparer des valeurs | Tableau |

## Ce que Claude ne fait pas sans vous

- **Publier.** Tout est écrit en brouillon. La mise en ligne attend votre accord.
- **Supprimer ou écraser.** Une sauvegarde est faite avant de modifier ou de supprimer un article.
- **Voir votre clé dans la conversation.** Elle reste dans son fichier, sur votre ordinateur. Limitez ses permissions au strict utile.
- **Inventer.** Une information absente est marquée `[À VÉRIFIER : …]`.

Relisez toujours un contenu avant de le publier : une IA peut se tromper.

## Limites connues

- Les skills sont rédigés en français. Claude les suit aussi quand vous lui parlez dans une autre langue.
- La traduction d'une base et l'import de fichiers PDF ou Word n'ont pas encore de skill dédié.
- Les trois skills de « Garder la base juste » sont nouveaux. Essayez-les d'abord sur une base de test.
- Le Studio évolue : en cas de doute, la documentation Mindsay l'emporte.

## Documentation

- [Écrire et publier votre premier article](https://app.mindsay.io/fr/docs/3096-ecrire-et-publier-votre-premier-article)
- [Utiliser les blocs de l'éditeur](https://app.mindsay.io/fr/docs/3098-utiliser-les-blocs-de-l-editeur)
- [Mettre en place votre centre d'aide avec le Studio](https://app.mindsay.io/fr/docs/4254-mettre-en-place-votre-centre-d-aide-avec-le-studio)
- [Utiliser Claude avec Mindsay](https://app.mindsay.io/fr/docs/4616-utiliser-claude-avec-mindsay-les-skills)

Une question ou une erreur ? [Ouvrez un ticket](https://github.com/garyjhn/mindsay-skills/issues), sans y coller de clé ni de contenu privé.

## Licence

[MIT](LICENSE) : vous pouvez utiliser, modifier et partager ces skills librement, en gardant la mention de licence. Le nom et le logo Mindsay ne sont pas concernés.
