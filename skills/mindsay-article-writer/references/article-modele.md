# Un article modèle, commenté

Voici un article de configuration complet, tel qu'on l'enverrait à Mindsay. L'entreprise et ses écrans sont fictifs : reprenez la composition, pas les faits.

## Sommaire
- L'article
- Pourquoi chaque bloc est là
- Ce qui a été laissé en texte

## L'article

- **Titre :** Connecter votre boîte mail
- **Description :** Vous reliez Gmail ou Outlook à votre espace pour répondre à vos clients depuis une seule boîte.

````markdown
Connectez votre boîte mail pour recevoir les messages de vos clients et y répondre au même endroit que vos autres canaux. Comptez 5 minutes.

## Avant de commencer

- **Un compte administrateur** : lui seul voit les intégrations.
- **L'accès à la boîte mail** : son adresse et son mot de passe.

## Connecter la boîte

:::steps
#### Ouvrir les intégrations

Dans **Paramètres > Intégrations**, cliquez sur **Ajouter une boîte mail**.

![Le menu Paramètres, avec l'entrée Intégrations](captures/menu-integrations.png){width=75 align=center}

#### Choisir votre messagerie

Cliquez sur **Gmail** ou **Outlook**, puis connectez-vous avec l'adresse de votre équipe.

:::callout warning
Votre navigateur propose d'abord votre compte personnel. Vérifiez l'adresse avant de continuer.
:::

#### Autoriser l'accès

Cliquez sur **Autoriser**. La boîte apparaît dans la liste avec la mention **Connectée**.
:::

## Vérifier que la connexion fonctionne

Envoyez un e-mail à l'adresse connectée depuis un autre compte. Le message arrive dans **Boîte de réception** en moins d'une minute.

Rien n'arrive ? Consultez [Les e-mails n'arrivent pas](#/article/00000000-0000-4000-8000-000000000001).

## Ce que devient votre messagerie

Votre boîte Gmail ou Outlook continue de recevoir les messages. Les réponses envoyées depuis votre espace y apparaissent aussi, dans les éléments envoyés.

Les messages reçus avant la connexion ne sont pas importés.

## Pour aller plus loin

:::cards
#### Ajouter une signature {icon=envelope href=#/article/00000000-0000-4000-8000-000000000002}

Signez toutes les réponses envoyées depuis cette boîte.

#### Répartir les messages {icon=users href=#/article/00000000-0000-4000-8000-000000000003}

Envoyez chaque message au bon conseiller, selon son sujet.
:::
````

## Pourquoi chaque bloc est là

| Bloc | Ce qu'il fait gagner |
| --- | --- |
| Première phrase | Elle dit le résultat, pour qui et en combien de temps. Le lecteur sait s'il est au bon endroit |
| Liste « Avant de commencer » | Deux accès à réunir. Une liste suffit : le lecteur coche et passe à la suite |
| Étapes | Trois actions, chacune avec un endroit et un résultat. L'image montre le seul écran difficile à trouver |
| Encadré `warning` | L'erreur la plus fréquente, placée là où elle se produit. L'oubli coûte cher : il ressort |
| Texte « Vérifier » | Une action et ce qu'on doit voir. Le lien prend le relais si rien n'arrive |
| Deux cartes | Les deux suites les plus probables, une phrase chacune |

Deux blocs enrichis au premier niveau, les étapes et les cartes, et un encadré à l'intérieur d'une étape.

## Ce qui a été laissé en texte

- **Gmail et Outlook** ne sont pas en onglets : la procédure est la même, seul le bouton change.
- **« Les messages reçus avant la connexion ne sont pas importés »** n'est pas un encadré : c'est une limite à connaître, pas un risque.
- **Le bouton « Autoriser »** n'a pas de capture : son nom suffit à le trouver.
