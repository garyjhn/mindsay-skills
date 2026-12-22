# Le guide des blocs de l'éditeur Mindsay

Chaque bloc de l'éditeur a ici sa fiche : quand le prendre, comment l'écrire, ce qui le réussit, ce que le lecteur voit. Lisez [blocs.md](blocs.md) d'abord pour choisir ; ouvrez ensuite la fiche du bloc retenu.

## Sommaire
- Lire une fiche
- Écrire : [texte, titres et listes](#texte-titres-et-listes) · [citation et séparateur](#citation-et-séparateur)
- Guider : [étapes](#étapes) · [onglets](#onglets) · [bloc repliable](#bloc-repliable)
- Attirer l'attention : [encadré](#encadré) · [bloc agent](#bloc-agent) · [étiquette](#étiquette)
- Montrer : [image](#image) · [vidéo](#vidéo) · [tableau](#tableau)
- Orienter : [bouton](#bouton) · [cartes de liens](#cartes-de-liens) · [lien, définition et mention](#lien-définition-et-mention)
- Documenter une technique : [bloc de code](#bloc-de-code) · [appel d'API](#appel-dapi) · [bloc HTML](#bloc-html)
- [Ce qu'un bloc peut contenir](#ce-quun-bloc-peut-contenir)

## Lire une fiche

L'exemple de chaque fiche est du markdown prêt pour le skill `mindsay-knowledge-base`, qui le convertit en bloc de l'éditeur. À la main, la personne tape `/` sur une ligne vide de l'éditeur, puis le nom donné sur la ligne « Dans l'éditeur ».

Un bloc s'ouvre par `:::nom` et se ferme par `:::`. Un bloc placé dans un autre s'écrit de la même façon, à l'intérieur.

## Texte, titres et listes

**Quand.** Toujours. Le texte porte l'essentiel de l'article ; les blocs l'aident.

````markdown
Vous recevez les messages de vos clients dans une seule boîte.

## Répondre à un message

- **Une réponse** part au client.
- **Une note** reste entre conseillers.

1. Ouvrez la conversation.
2. Écrivez votre réponse, puis cliquez sur **Envoyer**.
````

**Pour le réussir**
- Titre 2 pour une partie, titre 3 pour une sous-partie : ce sont eux qui forment le sommaire « Sur cette page ». Un titre 1 n'y figure pas, et le titre de l'article joue déjà ce rôle.
- Une liste à puces énumère, une liste numérotée ordonne. Une idée par ligne, la même construction à chaque ligne.
- Une liste numérotée suffit quand chaque action tient en une ligne. Au-delà, prenez les [étapes](#étapes).
- Le gras désigne un élément de l'écran ou le terme clé en tête de puce, jamais une phrase entière.

**Dans l'éditeur.** `/titre 2`, `/liste à puces`, `/liste numérotée`. **Documentation :** [Texte, titres et listes](https://app.mindsay.io/fr/docs/3111-texte-titres-et-listes).

## Citation et séparateur

**Quand.** La citation reprend les mots de quelqu'un : un client, une règle, un message affiché. Le séparateur coupe nettement deux parties qui n'ont pas de titre.

````markdown
Le client reçoit ce message :

> Votre demande est enregistrée. Nous vous répondons sous 24 heures.

---

Les tarifs ci-dessous s'appliquent à partir du 1er janvier.
````

**Pour le réussir**
- Une précaution ou une astuce n'est pas une citation : prenez un [encadré](#encadré).
- Un titre sépare mieux qu'un trait, et il entre au sommaire. Gardez le séparateur pour les rares cas sans titre.

**Dans l'éditeur.** `/citation`, `/separateur`. **Documentation :** [Citation et séparateur](https://app.mindsay.io/fr/docs/3112-citation-et-separateur).

## Étapes

**Quand.** Une procédure dont chaque action demande plus d'une phrase, ou une image.

````markdown
:::steps
#### Ouvrir les intégrations

Dans **Paramètres > Intégrations**, cliquez sur **Ajouter une boîte mail**.

#### Autoriser l'accès

Connectez-vous au compte de votre équipe, puis cliquez sur **Autoriser**.

:::callout tip
Utilisez une adresse partagée, par exemple support@votre-entreprise.fr, plutôt qu'une adresse personnelle.
:::
:::
````

**Pour le réussir**
- Le titre d'une étape est une action : « Autoriser l'accès », pas « Autorisation ».
- Le corps commence par l'endroit où cliquer, élément en gras, et finit par ce que le lecteur voit.
- Entre 3 et 7 étapes. Au-delà, découpez en deux procédures, chacune sous son titre 2.
- N'écrivez pas de numéro : l'éditeur le calcule et le met à jour.
- Une image se place dans l'étape qu'elle illustre.

**Ce que voit le lecteur.** Des étapes numérotées, reliées entre elles. Leurs titres n'entrent pas au sommaire.
**Dans l'éditeur.** `/etapes`. **Documentation :** [Le bloc Étapes](https://app.mindsay.io/fr/docs/3114-le-bloc-etapes).

## Onglets

**Quand.** La même tâche se fait autrement selon le cas du lecteur : Gmail ou Outlook, iPhone ou Android. Chacun lit un seul onglet.

````markdown
Choisissez votre messagerie :

:::tabs
#### Gmail

Connectez-vous à votre compte Google, puis cliquez sur **Autoriser**.

#### Outlook

Connectez-vous à votre compte Microsoft, puis cliquez sur **Accepter**.
:::
````

**Pour le réussir**
- Le nom de l'onglet est celui que le lecteur connaît de son cas, en un ou deux mots.
- Le cas le plus fréquent en premier : c'est l'onglet ouvert à l'arrivée.
- Le même plan dans chaque onglet, pour qu'on les compare sans effort.
- Ne mettez jamais en onglets des étapes qui se suivent, ni un avertissement que tous doivent lire.

**Ce que voit le lecteur.** Le premier onglet, et les autres au clic. Une IA lit tous les onglets à la suite, chacun précédé de son nom.
**Dans l'éditeur.** `/onglets`. **Documentation :** [Le bloc Onglets](https://app.mindsay.io/fr/docs/3115-le-bloc-onglets).

## Bloc repliable

**Quand.** Une question que seule une partie des lecteurs se pose. Plusieurs à la suite forment une FAQ.

````markdown
## Questions fréquentes

:::collapsible
#### Puis-je connecter plusieurs boîtes ?

Oui. Recommencez la procédure pour chaque adresse.
:::

:::collapsible
#### Les anciens messages sont-ils importés ?

Non. Seuls les messages reçus après la connexion apparaissent.
:::
````

**Pour le réussir**
- Un titre qui pose la question avec les mots du lecteur.
- Une réponse qui commence par la réponse : « Oui. », « Non. », « Sous 24 heures. »
- Jamais une étape, un prérequis ou un risque : ce qui sert à tous reste visible.

**Ce que voit le lecteur.** La question seule, fermée au départ. Une IA lit la question et la réponse.
**Dans l'éditeur.** `/repliable` ou `/faq`. **Documentation :** [Le bloc repliable](https://app.mindsay.io/fr/docs/3116-le-bloc-repliable).

## Encadré

**Quand.** Une phrase que le lecteur ne doit pas manquer. Cinq types, selon ce qu'elle dit.

| Type | Nom dans l'éditeur | Pour dire | Exemple |
| --- | --- | --- | --- |
| `info` | Info | Un complément utile | « La synchronisation a lieu toutes les heures. » |
| `warning` | Avertissement | Une précaution, un prérequis | « Il faut un compte administrateur. » |
| `tip` | Astuce | Un moyen d'aller plus vite | « Copiez un modèle existant. » |
| `success` | Succès | Le résultat attendu | « La mention Connectée s'affiche. » |
| `danger` | Danger | Une action sans retour | « La suppression est définitive. » |

````markdown
:::callout danger
Supprimer une boîte mail efface ses conversations. Exportez-les d'abord.
:::
````

**Pour le réussir**
- Une idée, une ou deux phrases. La conséquence, puis ce qu'il faut faire.
- Le type dit la vérité : un `danger` pour un simple conseil fait ignorer les suivants.
- L'avertissement se place avant l'action qu'il concerne, le succès après.
- Jamais en première ligne de l'article : elle dit ce que le lecteur va pouvoir faire.

**Ce que voit le lecteur.** Un cadre de couleur avec une icône. Une IA lit une citation qui commence par le type.
**Dans l'éditeur.** `/info`, `/avertissement`, `/astuce`, `/succes`, `/danger`. **Documentation :** [Le bloc Encadré](https://app.mindsay.io/fr/docs/3113-le-bloc-encadre).

## Bloc agent

**Quand.** L'article est lu par vos clients et vos conseillers, et une consigne ne concerne que ces derniers.

````markdown
:::agent
Au-delà de 30 jours, proposez un avoir. L'accord d'un responsable n'est pas nécessaire sous 50 €.
:::
````

**Pour le réussir**
- Une consigne actionnable : ce que le conseiller peut proposer, à qui il transmet.
- Pas de mot de passe ni de donnée confidentielle : tout lecteur de l'Espace agents voit ce bloc.
- L'article doit rester complet sans lui, puisque le client ne le verra pas.

**Ce que voit le lecteur.** Rien dans le centre d'aide ni dans la version lue par les IA. Une carte violette « Visible agents uniquement » dans l'Espace agents et l'extension Chrome.
**Dans l'éditeur.** `/agent`. **Documentation :** [Le bloc Agent](https://app.mindsay.io/fr/docs/3117-le-bloc-agent).

## Étiquette

**Quand.** Un statut en un mot : « Nouveau », « Bêta », « Offre Pro ».

````markdown
## Exporter vos conversations [Bêta]{etiquette=amber}

L'export est réservé à l'offre [Pro]{etiquette=blue}.
````

**Pour le réussir**
- Un mot ou deux, au plus deux étiquettes par page.
- Une couleur par sens, la même dans toute la base. Couleurs : `blue`, `green`, `amber`, `red`, `gray`, `dark`.
- Une IA ne lit que le mot : la phrase doit rester claire sans la couleur.

**Dans l'éditeur.** `/etiquette`, ou sélectionnez le mot. **Documentation :** [Les étiquettes](https://app.mindsay.io/fr/docs/3123-les-etiquettes).

## Image

**Quand.** Le lecteur cherche où cliquer, ou veut vérifier qu'il est au bon endroit.

````markdown
![Le menu Paramètres, avec l'entrée Intégrations encadrée](captures/menu-integrations.png){width=75 align=center caption="Les intégrations se trouvent dans les paramètres."}
````

**Pour le réussir**
- Une capture par écran, cadrée sur la zone utile, avec un seul repère. Pas de capture pour un simple bouton.
- La phrase d'abord, l'image juste après.
- Écrivez dans le texte ce que montre l'image : une IA ne lit que son texte alternatif et sa légende.
- Texte alternatif : ce qu'on voit d'utile, en une phrase. L'éditeur n'a pas de champ pour lui ; à la main, écrivez une légende.
- Aucune donnée réelle : prenez un compte de démonstration ou floutez.
- PNG, JPEG, WebP ou GIF, 5 Mo au plus. Un fichier placé à côté du markdown est envoyé à Mindsay à la création.

**Dans l'éditeur.** `/image`, puis « Modifier l'image » pour recadrer, annoter ou flouter. **Documentation :** [L'image : réglages et limites](https://app.mindsay.io/fr/docs/3125-l-image-reglages-et-limites) · [Ajouter et annoter une image](https://app.mindsay.io/fr/docs/3100-ajouter-et-annoter-une-image).

## Vidéo

**Quand.** Un geste se comprend mieux en le voyant. La vidéo complète les étapes écrites, elle ne les remplace pas.

````markdown
La vidéo suivante montre la connexion complète, en 2 minutes.

:::video youtube IDENTIFIANT start=30
:::
````

**Pour le réussir**
- Une phrase avant : ce qu'elle montre et sa durée.
- Moins de 3 minutes, une seule tâche.
- Plateformes : `youtube`, `vimeo`, `loom`, `jam`, `wistia`, `vidyard`, `googleDrive`, `dailymotion`. L'identifiant est la fin du lien de partage.

**Dans l'éditeur.** `/video`, ou collez le lien sur une ligne vide. **Documentation :** [La vidéo intégrée](https://app.mindsay.io/fr/docs/3126-la-video-integree).

## Tableau

**Quand.** Comparer des valeurs : des offres, des délais, des statuts.

````markdown
Le tableau suivant donne le délai de remboursement selon le moyen de paiement.

| Moyen de paiement | Délai |
| --- | --- |
| Carte bancaire | 3 à 5 jours ouvrés |
| Virement | 5 à 7 jours ouvrés |
| Carte cadeau | Immédiat |
````

**Pour le réussir**
- Une phrase avant, qui dit ce qu'on y lit.
- Deux à quatre colonnes, des cellules de quelques mots. La première colonne porte ce que le lecteur cherche.
- Pas de tableau pour mettre en page, ni pour deux valeurs : une phrase suffit.
- Largeurs fixes, si besoin : `:::table colonnes=160,320` autour du tableau.

**Dans l'éditeur.** `/tableau`. **Documentation :** [Le tableau](https://app.mindsay.io/fr/docs/3124-le-tableau).

## Bouton

**Quand.** Une action, et une seule, doit ressortir : ouvrir une page, contacter le support.

````markdown
:::button https://exemple.fr/contact primary
Contacter le support
:::
````

**Pour le réussir**
- Un verbe et un objet : « Contacter le support », jamais « Cliquez ici ».
- Un seul bouton `primary` par page ; `secondary` pour une action moins importante.
- Vers un article de la même base, l'adresse s'écrit `#/article/<identifiant>`.
- Pour plusieurs destinations, prenez des [cartes](#cartes-de-liens).

**Dans l'éditeur.** `/bouton`. **Documentation :** [Le bloc Bouton](https://app.mindsay.io/fr/docs/3121-le-bloc-bouton).

## Cartes de liens

**Quand.** À la fin de l'article, pour proposer deux à quatre suites ; ou sur une page de rubrique, pour orienter.

````markdown
## Pour aller plus loin

:::cards
#### Ajouter une signature {icon=envelope href=#/article/00000000-0000-4000-8000-000000000001}

Signez toutes les réponses envoyées depuis cette boîte.

#### Répondre plus vite {icon=lightning href=#/article/00000000-0000-4000-8000-000000000002}

Enregistrez vos réponses fréquentes et insérez-les en un clic.
:::
````

**Pour le réussir**
- Un titre et une seule phrase par carte ; la phrase dit ce que le lecteur y fait.
- Un nombre pair : la grille a deux colonnes.
- Une icône qui parle du sujet, différente sur chaque carte.
- Une IA lit le titre et la phrase, pas le lien : si la suite est indispensable, mettez aussi un lien dans le texte.

**Icônes les plus utiles.** Démarrer : `rocket`, `lightning`. Apprendre : `book-open`, `question`, `lightbulb`. Régler : `gear`, `wrench`, `plug`. Personnes : `user`, `users`, `headset`. Échanges : `envelope`, `chat-circle`, `phone`, `bell`. Sécurité : `lock`, `key`, `shield-check`. Suivi : `chart-bar`, `check-circle`, `clock`, `calendar-blank`. Achats : `credit-card`, `package`, `storefront`. La liste des 58 icônes est dans la documentation.

**Dans l'éditeur.** `/cartes`. **Documentation :** [Les cartes de liens](https://app.mindsay.io/fr/docs/3122-les-cartes-de-liens).

## Lien, définition et mention

**Quand.** Dans une phrase, sans bloc. Un lien renvoie vers la suite, une définition explique un terme au survol, une mention cite un collègue.

````markdown
Votre [SLA]{definition="Le délai de réponse promis à vos clients."} se règle dans [Définir vos délais](#/article/00000000-0000-4000-8000-000000000003).
````

**Pour le réussir**
- Le texte du lien est le titre de la page visée. Le détail est dans [liens.md](liens.md).
- Une définition : une phrase, 240 caractères au plus, à la première apparition du terme.
- Une IA ne lit pas la définition, et le survol n'existe pas sur un téléphone : un terme indispensable s'explique dans le texte.
- La mention se pose dans l'éditeur, avec `@`. Évitez-la dans un article public.

**Documentation :** [Définitions, mentions et liens](https://app.mindsay.io/fr/docs/3127-definitions-mentions-et-liens).

## Bloc de code

**Quand.** Le lecteur doit copier un texte sans se tromper : une commande, un script, un exemple de réponse.

````markdown
Collez ce script avant la balise `</body>` de votre site :

```html
<script src="https://exemple.fr/widget.js" async></script>
```
````

**Pour le réussir**
- Une phrase avant, qui dit où le coller.
- Un extrait qui marche tel quel. Ce qui est à remplacer est en majuscules : `VOTRE_CLE`.
- Indiquez le langage, pour la couleur : `bash`, `json`, `javascript`, `typescript`, `python`, `php`, `java`, `html`, `css`, `yaml`, `sql`, `http`.
- Jamais de vraie clé ni de donnée d'un client.

**Dans l'éditeur.** `/code`. **Documentation :** [Le bloc de code](https://app.mindsay.io/fr/docs/3118-le-bloc-de-code).

## Appel d'API

**Quand.** Une documentation pour développeurs : une route, sa description, ses exemples, sa réponse. Pour un simple extrait, le [bloc de code](#bloc-de-code) suffit.

````markdown
:::api GET /v1/commandes/{id}
Renvoie une commande et son état de livraison.

:::tabs
#### cURL

```bash
curl https://api.exemple.fr/v1/commandes/123 -H "Authorization: Bearer VOTRE_CLE"
```

#### Python

```python
requests.get("https://api.exemple.fr/v1/commandes/123", headers={"Authorization": "Bearer VOTRE_CLE"})
```
:::

**Réponse**

```json
{"id": 123, "etat": "expediee"}
```
:::
````

**Pour le réussir**
- Un bloc par route, sous un titre 2 qui dit ce qu'elle fait.
- Le même exemple dans chaque langage, et une réponse réelle.

**Dans l'éditeur.** `/api`. **Documentation :** [Le bloc Appel d'API](https://app.mindsay.io/fr/docs/3119-le-bloc-appel-d-api).

## Bloc HTML

**Quand.** En dernier recours, si aucun autre bloc ne convient.

````markdown
:::html
<p style="text-align:center">Service ouvert de <strong>9 h à 18 h</strong></p>
:::
````

**Pour le réussir**
- Son contenu est absent de la version lue par les IA : rien d'important ne doit s'y trouver seul.
- Les scripts, les formulaires et la balise `<style>` sont retirés à l'affichage. Les attributs `style=""` restent.
- Avant de l'écrire, vérifiez qu'un encadré, un tableau ou des cartes ne font pas l'affaire.

**Dans l'éditeur.** `/html`. **Documentation :** [Le bloc HTML](https://app.mindsay.io/fr/docs/3120-le-bloc-html).

## Ce qu'un bloc peut contenir

Le tableau suivant dit ce qui se place dans chaque conteneur. Le client refuse le reste et donne la ligne à corriger.

| Conteneur | Accepte | Refuse |
| --- | --- | --- |
| Étape, bloc repliable | Texte, listes, citation, encadré, image, tableau, code, vidéo, bouton, cartes, HTML, bloc agent, appel d'API | Titres, étapes, onglets, bloc repliable |
| Onglet | Comme une étape | L'appel d'API en plus |
| Appel d'API | Comme un onglet, et un bloc d'onglets | Un autre appel d'API |
| Carte | Un titre et une phrase | Tout le reste |

Pour contourner une règle, posez le bloc avant ou après le conteneur. **Documentation :** [Ce qu'un bloc peut contenir](https://app.mindsay.io/fr/docs/3130-ce-qu-un-bloc-peut-contenir).
