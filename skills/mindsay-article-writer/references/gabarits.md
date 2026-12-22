# Gabarits par type d'article

## Sommaire

1. Fonctionnalité (`--type fonctionnalite`)
2. Configuration ou tutoriel (`--type configuration`)
3. Référence (`--type reference`)
4. Dépannage (`--type depannage`)
5. Bonnes pratiques (`--type guide`)
6. Rubrique (`--type rubrique`)

Chaque article relève d'un seul de ces six types. Le type se lit dans le titre : « Les modèles de réponse » est une fonctionnalité, « Connecter votre messagerie » une configuration, « Le taux de résolution » une référence, « Le widget n'apparaît pas » un dépannage, « Comment réduire les questions sans réponse » des bonnes pratiques, « Canaux » une rubrique. Si l'article en sert deux, le dire dans le brief : il faudra le couper.

Les longueurs sont des repères pour un article écrit de zéro. Pour une réécriture, la règle qui compte est `regles.md` §3.7 : on ne rallonge pas. Un article long reste acceptable s'il se parcourt : un intertitre tous les 100 à 150 mots, chaque section ouvre sur sa réponse.

Une section du gabarit qui n'a rien à dire est supprimée, pas remplie. « Ce que vous pouvez faire » donne les usages ; « Comment X fonctionne » donne le mécanisme : elles ne disent pas deux fois la même chose.

---

## 1. Fonctionnalité

**Le lecteur veut savoir :** à quoi ça sert pour lui, si ça répond à son besoin, où ça se trouve, comment commencer.
**Repère :** 300 à 700 mots. Au-delà, sortir la configuration détaillée dans un article « Configurer X ».

```markdown
<Phrase 1 : ce que X vous permet de faire, avec le résultat pour vous ou vos clients.>
<Phrase 2 : comment, en une phrase, ou un exemple concret de situation.>

<Une capture de X en situation.>

## Ce que vous pouvez faire avec X
- **<Verbe + objet>** : <une phrase de bénéfice ou d'exemple>.
- (3 à 5 puces)

## Où trouver X
Dans **Menu > Sous-menu**. <Condition d'accès : option à activer, rôle, plan, bêta.>

## Comment X fonctionne
<Seulement ce qu'il faut comprendre pour bien s'en servir. Sections de 100 à 150 mots.>

## Limites
- <Ce que X ne fait pas, précisément, et quoi faire à la place.>

## Étapes suivantes
- [Configurer X](…) : <une phrase>.
- [Article voisin](…) : <une phrase>.
```

**Exemple d'ouverture :** « Avec les modèles de réponse, vous envoyez en un clic un message déjà rédigé : vos conseillers répondent plus vite et disent la même chose à tous les clients. Un modèle peut contenir du texte, une image, un lien ou des boutons. »

---

## 2. Configuration ou tutoriel (« Connecter… », « Installer… », « Créer… »)

**Le lecteur veut :** arriver au résultat sans se tromper, et savoir qu'il y est arrivé.
**Repère :** 10 étapes au plus par liste ; un intertitre « Étape N : … » par écran ou par outil (l'outil A, puis l'outil tiers, puis l'outil A). Plusieurs articles numérotés seulement quand chaque partie est faite par une personne différente ou à un moment différent (d'abord le client, puis l'équipe technique, puis l'attente d'un tiers). Un article de configuration n'a pas de minimum de mots.

```markdown
<Phrase 1 : ce que vous allez obtenir à la fin, et pour quoi faire.>
<Phrase 2 (si utile) : qui s'en charge et combien de temps ça prend.>

## Avant de commencer
- **<Ce qu'il faut avoir>** : <pourquoi, en une demi-phrase>.
- (accès, rôle, abonnement chez le tiers, informations à réunir, option activée)

<Si deux chemins existent :>
- Si vous <situation A>, suivez **<Section A>**.
- Si vous <situation B>, suivez **<Section B>**.

## Étape 1 : <ce que cet écran décide>
1. Allez dans **Paramètres > Intégrations** et cliquez sur **Ajouter**.
2. <…>
   ![<ce que montre la capture>](…)   ← indentée sous l'étape qu'elle illustre

<Résultat : « La connexion apparaît dans la liste avec le statut… ».>

## Étape 2 : <…>

## Vérifier que ça fonctionne
1. <Action de test concrète.>
2. <Ce que vous devez voir.>

## Si ça ne fonctionne pas
**<Symptôme>** : <cause>. <Correction>.

## Étapes suivantes
- [<Article suivant>](…) : <une phrase>.
```

**Une étape** = un verbe à l'impératif + où + l'élément d'interface en gras, 25 mots au plus. Le « pourquoi » d'un réglage vient juste en dessous, en une phrase.

---

## 3. Référence (indicateur, réglage, champ, type d'objet)

**Le lecteur veut :** la définition exacte, où la voir, comment la lire. Souvent arrivé depuis une infobulle du produit.
**Ouverture :** exception à la règle « vous » : la première phrase est la définition, en gras. La phrase suivante dit à quoi le chiffre vous sert. Pas de section « Avant de commencer » ni « Vérifier » ; un accès particulier (rôle, option) se dit dans « Où voir X ».
**Repère :** 300 à 800 mots. Le raisonnement détaillé, les cas limites longs et les conseils d'amélioration vont dans des articles à part, avec un lien.

```markdown
**<X> est <définition en une phrase, formule stable : « la part des… », « le nombre de… »>.**

<Une phrase : à quoi ce chiffre vous sert.>

## Comment X est calculé
<Formule en clair, puis ce qui est compté et ce qui ne l'est pas.>

## Où voir X
<Écrans, avec chemin.>

## Comment lire X
<Exemple chiffré. Ce qu'un chiffre haut ou bas veut dire. Pièges de lecture, 2 au plus.>

## Ce que X ne mesure pas
- <Confusion fréquente> : <ce qu'il faut regarder à la place, avec lien>.

## Étapes suivantes
- [<Guide pour améliorer X>](…) : <une phrase>.
```

Un tableau de valeurs (statuts, états) est toujours annoncé par une phrase : « Le tableau suivant indique, pour chaque statut, s'il compte dans le taux. »

---

## 4. Dépannage (« Le widget n'apparaît pas », « Erreur … »)

**Le lecteur veut :** trouver son cas et le corriger, vite.

```markdown
<Phrase 1 : le symptôme, avec les mots du lecteur, et ce que l'article couvre.>
Vérifiez les points suivants dans l'ordre : les premiers règlent la plupart des cas.

## <Symptôme ou message d'erreur exact, en question si possible> ?
**Cause :** <…>
**Correction :**
1. <…>

## <Symptôme suivant> ?

## Toujours bloqué ?
Contactez le support avec : <la liste exacte des informations à fournir>.
```

Ordre : du plus simple et du plus fréquent au plus technique. Une limite hors de votre contrôle se dit franchement : « Cette erreur se corrige chez le fournisseur de messagerie, pas dans l'outil. »

---

## 5. Bonnes pratiques (« Comment améliorer… », « Bien écrire… »)

**Le lecteur veut :** savoir quoi faire, dans quel ordre, pour quel gain.
**Repère :** 500 à 1 000 mots ; une règle par intertitre.

```markdown
<Phrase 1 : le résultat que vous obtiendrez en suivant ce guide.>
<Phrase 2 : temps à prévoir, et quand le faire (après la mise en ligne, chaque mois…).>

## <Règle 1, à l'impératif>
<Pourquoi, en une ou deux phrases.>
- ❌ <mauvais exemple réel>
- ✅ <bon exemple>

## <Règle 2>
…
```

Les ❌ / ✅ ne servent qu'ici, devant de vrais exemples.

---

## 6. Rubrique (page parent qui regroupe des articles)

**Le lecteur veut :** savoir s'il est au bon endroit et choisir l'article.
**Repère :** 80 à 200 mots.

```markdown
<Phrase 1 : ce que cette partie du produit vous permet de faire.>
<Phrase 2 : le mécanisme en une phrase, ou dans quel ordre lire.>

- [<Article>](…) : <ce que vous y faites, en une phrase qui commence par un verbe>.
- (ordre = celui du parcours : configurer, utiliser, mesurer, dépanner)
```

Une rubrique n'est jamais vide. Un article de moins de 80 mots qui n'est pas une rubrique se fond dans son parent ou dans un article voisin.
