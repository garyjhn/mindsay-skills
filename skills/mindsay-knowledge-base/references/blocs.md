# Écrire les blocs de l'éditeur en markdown

Le client convertit dans les deux sens : `read` écrit un article en markdown, `create` et `update` le renvoient à Mindsay. Aucun bloc ne se perd en route. Pour choisir le bon bloc et le réussir, suivez le skill `mindsay-article-writer`.

## Sommaire
- La syntaxe en une page
- Un exemple de chaque bloc
- Ce que le client contrôle
- Les blocs recopiés en JSON

## La syntaxe en une page

Un bloc s'ouvre par `:::nom` et se ferme par une ligne `:::`. Un bloc peut en contenir un autre, écrit de la même façon.

| Bloc | Écriture | Corps |
| --- | --- | --- |
| Encadré | `:::callout info\|warning\|tip\|success\|danger` | Texte, listes, image, tableau, code |
| Étapes | `:::steps` | Chaque `#### Titre` ouvre une étape |
| Onglets | `:::tabs` | Chaque `#### Nom` ouvre un onglet |
| Bloc repliable | `:::collapsible` | Un `#### Question`, puis la réponse |
| Cartes de liens | `:::cards` | Chaque `#### Titre {icon=… href=…}`, puis une phrase |
| Bouton | `:::button <adresse> primary\|secondary` | Le texte du bouton |
| Vidéo | `:::video <fournisseur> <identifiant> start=<secondes>` | Vide. `start` est facultatif |
| Bloc agent | `:::agent` | La note réservée aux conseillers |
| Appel d'API | `:::api GET /chemin` | Description, onglets d'exemples, réponse |
| Tableau à colonnes fixes | `:::table colonnes=120,240,auto` | Un tableau markdown |
| Bloc HTML | `:::html` | Du code HTML |

| Dans une phrase | Écriture |
| --- | --- |
| Étiquette de couleur | `[Nouveau]{etiquette=green}` : `blue`, `green`, `amber`, `red`, `gray`, `dark` |
| Définition au survol | `[SLA]{definition="Le délai de réponse promis."}` |
| Souligné, surligné | `[mot]{souligne}`, `[mot]{surligne}` |
| Lien vers un article | `[Titre](#/article/<identifiant>)` ; `link` le donne prêt à coller |
| Texte centré | `Texte {align=center}` en fin de paragraphe ou de titre |

Image : `![texte alternatif](adresse){width=75 align=center caption="Légende"}`. L'adresse est une page web ou un fichier placé à côté du markdown, que le client envoie à Mindsay.

## Un exemple de chaque bloc

````markdown
:::callout warning
Il faut un compte **administrateur**.
:::
````

````markdown
:::steps
#### Ouvrir les paramètres

Cliquez sur **Paramètres > Intégrations**.

:::callout tip
Le raccourci est la touche `P`.
:::

#### Ajouter la boîte

Cliquez sur **Ajouter une boîte mail**.
:::
````

````markdown
:::tabs
#### Gmail

Autorisez l'accès Google.

#### Outlook

Autorisez l'accès Microsoft.
:::
````

````markdown
:::collapsible
#### Et si la connexion échoue ?

Vérifiez les droits du compte, puis réessayez.
:::
````

````markdown
:::cards
#### Démarrer {icon=rocket href=https://exemple.fr/demarrer}

Créez votre premier article.

#### Inviter votre équipe {icon=users href=#/article/00000000-0000-4000-8000-000000000001}

Donnez à chacun les bons droits.
:::
````

````markdown
:::button https://exemple.fr/contact secondary
Contacter le support
:::
````

````markdown
:::video loom 0a1b2c3d start=30
:::
````

````markdown
:::agent
Au-delà de 30 jours, proposez un avoir.
:::
````

````markdown
:::api GET /v1/commandes
Liste les commandes.

:::tabs
#### cURL

```bash
curl https://api.exemple.fr/v1/commandes
```
:::

```json
[{"id": 1}]
```
:::
````

````markdown
| Offre | Prix |
| --- | --- |
| Pro | 20 € |
````

````markdown
:::table colonnes=120,auto
| Offre | Prix |
| --- | --- |
| Pro | 20 € |
:::
````

````markdown
![Le menu Paramètres](https://exemple.fr/menu.png){width=50 align=center caption="Le menu Paramètres"}
````

````markdown
Export [Bêta]{etiquette=amber} de votre [SLA]{definition="Le délai de réponse promis."}, [bientôt]{surligne} disponible.
````

````markdown
```python
print("Bonjour")
```
````

````markdown
:::html
<p style="text-align:center">Ouvert de 9 h à 18 h</p>
:::
````

## Ce que le client contrôle

L'API enregistre un document mal formé sans le dire ; l'éditeur refuse ensuite de l'ouvrir. Le client contrôle donc chaque document avant l'envoi, et `check` contrôle un article existant.

| Règle | Niveau |
| --- | --- |
| Type de bloc ou de mise en forme inconnu | Erreur |
| Étape, onglet ou question sans titre `####`, ou sans contenu | Erreur |
| Titre, étapes, onglets ou bloc repliable à l'intérieur d'une étape, d'un onglet ou d'une question | Erreur |
| Appel d'API dans un onglet | Erreur |
| Carte qui n'a pas un titre et exactement une phrase | Erreur |
| Bouton sans texte ou sans lien ; vidéo d'une plateforme inconnue | Erreur |
| Lien qui n'est ni `http`, `https`, `mailto`, `tel`, ni relatif | Erreur |
| Titre de niveau 5 ou 6 | Erreur |
| Image sans texte alternatif ni légende | Avis |
| Plus de trois blocs enrichis, icône inconnue, langage sans couleur | Avis |

Une erreur bloque l'envoi et indique la ligne. Un avis se lit et se tranche.

## Les blocs recopiés en JSON

Quelques réglages n'ont pas d'écriture lisible : des cellules fusionnées, un encadré à l'intérieur d'une liste. `read` recopie alors le bloc entier, tel quel :

```text
::::brut
{ "type": "table", … }
::::
```

Laissez-le en place : `update` le renvoie à l'identique. Pour le modifier, passez par l'éditeur Mindsay.

Deux détails ne sont pas repris : les lignes vides en trop, et le lien d'un paragraphe avec sa page dans un PDF importé.

Documentation Mindsay : [Référence des blocs de l'éditeur](https://app.mindsay.io/fr/docs/3110-reference-des-blocs-de-l-editeur) · [Ce qu'un bloc peut contenir](https://app.mindsay.io/fr/docs/3130-ce-qu-un-bloc-peut-contenir).
