# Règles d'écriture d'un article de centre d'aide

## Sommaire

- §1 Ouverture et valeur
- §2 Pas à pas
- §3 Longueur et découpage
- §4 Ton et vocabulaire
- §5 Mise en forme
- §6 Lisible par une IA

Un lecteur de centre d'aide ne lit pas, il cherche. Il arrive avec une tâche (« connecter ma messagerie », « comprendre ce chiffre », « le widget n'apparaît pas »), parcourt les intertitres, lit une section et repart. Chaque règle ci-dessous découle de ce comportement.

Vocabulaire utilisé partout : un **article** est une page du centre d'aide ; une **section** est la partie d'un article sous un intertitre ; une **étape** est un pas d'une procédure numérotée ; un **encadré** est un bloc de couleur qui met une phrase en valeur. Les références `§n.n` sont celles que cite le script de mesure.

## §1. Ouverture et valeur

**1.1 La première phrase dit ce que le lecteur va pouvoir faire.** Un verbe d'action et le résultat pour lui : « Connectez votre messagerie pour recevoir les messages de vos clients… » ou « Vous organisez vos articles en catégories pour que vos lecteurs trouvent… ». Une consigne sans résultat (« Rangez vos articles en catégories. ») ne suffit pas, et la phrase ne dit pas ce dont parle l'article.
- Avant : « Cette section explique comment créer et gérer les modèles de réponse : texte, liens, images et boutons. »
- Après : « Un modèle de réponse envoie en un clic un message déjà rédigé : texte, image, lien ou boutons de réponse rapide. »
- Avant : « Pour connecter votre messagerie, vous avez besoin des informations suivantes : » (l'article commence par une liste de prérequis)
- Après : « Connectez votre messagerie pour recevoir les messages de vos clients dans la boîte de réception partagée. Commencez par réunir les informations suivantes. »

**1.2 La valeur tient en une phrase : action, puis résultat pour vous ou pour vos clients.** Sans adjectif de vente.
- Avant : « Assurez une transition fluide vers un conseiller, directement dans votre parcours. »
- Après : « Le transfert passe la conversation à un conseiller quand la demande est trop complexe pour l'assistant. Le conseiller voit l'historique récent. »

**1.3 Pour une fonctionnalité, une liste « Ce que vous pouvez faire »** de 3 à 5 puces, chacune ouverte par un verbe en gras (« **Automatiser** les réponses aux questions fréquentes »).

**1.4 Un exemple concret dès que l'idée est abstraite.** Une situation de client, avec de vraies valeurs.
- Avant : « Les connecteurs vous permettent de définir des connexions à des systèmes externes que votre assistant peut appeler. »
- Après : « Un client demande si son colis est parti. L'assistant interroge votre système de livraison avec le numéro de commande, reçoit `{"statut": "expédié"}` et répond que le colis est en route. »
- Un exemple peut être fictif à condition que le comportement du produit qu'il montre soit documenté. Un exemple chiffré fictif se signale : « Exemple fictif : sur 1 000 conversations… ».

**1.5 Du plus important au détail.** Ordre d'un article : (1) ce que ça apporte au métier du lecteur, (2) ce qu'il voit et fait, (3) comment ça marche, (4) les limites, (5) le détail technique. Une formule, une syntaxe ou une liste de cas limites ne passe jamais avant la réponse à « pourquoi ça m'importe ? ».

**1.6 La valeur parle métier.** Pas « le module génère 4 types de rapports », mais « vous savez enfin quelles demandes restent sans réponse ». Test : un responsable du service client la répéterait-il à son directeur ?

**1.7 Transparence.** Dire ce qui se passe vraiment, même quand ce n'est pas flatteur : les délais réels, ce qui est compté et ce qui ne l'est pas, ce que l'outil ne sait pas faire. Chercher la valeur exacte avant d'écrire « peut prendre un certain temps ».

**1.8 Pas de marketing dans l'aide.** Les superlatifs et les promesses chiffrées appartiennent au site commercial. Un article d'aide décrit et guide.

## §2. Pas à pas

**2.1 « Avant de commencer » : ce qu'il faut avoir**, avant la première étape. Chaque puce : l'élément en gras, puis pourquoi en une demi-phrase. Exemple : « **Un abonnement Entreprise** chez votre fournisseur de messagerie : les plans gratuits n'ouvrent pas l'accès nécessaire. » Accès, rôle, option activée, informations à réunir : tout y passe.

**2.2 Une étape = un verbe + où + l'élément en gras.** 25 mots au plus, 12 à 15 en visant bien. Deux formes : « Allez dans **Paramètres > Intégrations** et cliquez sur **Ajouter**. » ou « Dans **Paramètres > Intégrations**, cliquez sur **Ajouter**. » Deux actions sur le même écran tiennent dans une étape.
- Avant : « Pour recueillir une pièce jointe, ajoutez simplement un champ de téléversement à votre formulaire. »
- Après : « Dans le formulaire, ajoutez un champ **Fichier** à l'endroit où le client doit envoyer son document. »

**2.3 Liste numérotée pour une procédure, puces pour des options.** Pas de puces pour des étapes qui se suivent.

**2.4 Dire ce qui se passe après l'action**, surtout après la dernière étape : « Une coche verte s'affiche pour confirmer la connexion. »

**2.5 Le pourquoi d'un réglage juste en dessous**, en une phrase, pas dans un paragraphe d'introduction. Exemple : « **Pourquoi à la fin de la page ?** Placer le code avant `</body>` garantit que le contenu se charge en premier. »

**2.6 Les embranchements avant les étapes**, en deux puces « Si vous… » : « Si vous utilisez la messagerie A, suivez **Option A**. Si vous utilisez la messagerie B, suivez **Option B**. »

**2.7 « Vérifier que ça fonctionne »** termine toute configuration : une action de test et ce qu'on doit voir.

**2.8 Les étapes facultatives sont marquées dans l'intertitre** : « Étape 3 (facultatif) : orienter vers un service ». Un réglage facultatif d'une ligne va plutôt dans un encadré **Astuce** sous l'étape concernée.

**2.9 « Étape » désigne le pas de la procédure.** Un bloc ou un élément de l'outil se nomme par son nom (« le bloc Transfert »), jamais « Étape 5 ».

**2.10 Une capture qui illustre une étape est indentée sous elle** (3 espaces), pour rester dans la liste. Sinon la numérotation redémarre souvent à 1 après l'image.

## §3. Longueur et découpage

**3.1 Un article = une tâche.** S'il en sert deux (comprendre un indicateur ET l'améliorer), le couper et relier les deux par un lien. Un article qui contient la définition, la grille complète, deux contresens et les réglages est quatre articles en un.

**3.2 Un intertitre tous les 100 à 150 mots.** Un lecteur qui parcourt en diagonale doit trouver sa réponse en lisant les intertitres. Un article de 300 mots sans intertitre ne se parcourt pas.

**3.3 Aucun paragraphe de plus de 60 mots** (trois phrases). Un paragraphe de 80 mots est un mur : le couper, ou le transformer en liste.

**3.4 Ce qu'on coupe d'abord :**
- les phrases qui annoncent l'article (« Cette section explique… », « Cette page présente… ») ;
- les argumentations et les mises en garde rhétoriques. Avant : « Ne voyez pas cela comme un échec. Rien n'est cassé : ce que vous lisez, c'est enfin la réalité de vos conversations, telle qu'elle a toujours été. » Après : « Ce premier chiffre est souvent plus bas que prévu : c'est une nouvelle mesure, pas une baisse. » ;
- les redites d'une section à l'autre (dire une fois, puis renvoyer) ;
- le détail destiné à un autre lecteur (le développeur dans un article pour l'administrateur) : le sortir dans un article à part.

**3.5 Pas d'article orphelin.** Un article de moins de 80 mots qui n'est pas une page de rubrique se fond dans son parent. Exception : l'étape d'un parcours numéroté (« Étape 2 sur 3 »). À l'inverse, une page de rubrique n'est jamais vide.

**3.6 Le détail long va en fin d'article ou dans un article à part.** Moins de 300 mots (une FAQ, quelques cas limites) : en fin d'article, sous des intertitres en question. Plus de 300 mots (la grille complète d'un évaluateur, le détail de chaque champ d'un formulaire) : un article à part, relié par un lien.

**3.7 Une réécriture ne rallonge pas.** C'est la règle la plus souvent violée : appliquer un gabarit ajoute des sections, expliquer les termes ajoute des mots. Budget :
- un article de plus de 600 mots : le texte réécrit est **plus court** que l'original ;
- un article plus court : **+30 % au plus**, et seulement pour des sections qui manquaient (« Avant de commencer », « Vérifier que ça fonctionne », « Étapes suivantes »).

Pour tenir le budget : fusionner les étapes d'un même écran, ne pas redire après une capture ce qu'elle montre, ne pas redéfinir un terme déjà défini dans l'article parent (mettre un lien), mettre un réglage facultatif en encadré **Astuce**, supprimer toute phrase qui commente l'article (« La configuration se fait en 5 étapes »). Le script de mesure applique ce budget avec `--comparer`.

**3.8 Une procédure vit dans un seul article.** Si deux articles décrivent la même procédure, elle reste dans celui qui est le plus proche de la tâche du lecteur ; l'autre la résume en une phrase et met un lien. Si deux articles se contredisent (une adresse, un nom de menu), ne pas trancher : `[À VÉRIFIER : …]` et signaler la contradiction.

**3.9 Un découpage se publie dans l'ordre.** L'article qui reçoit le contenu coupé est créé et publié **avant** l'article raccourci, sinon l'information disparaît du centre d'aide.

## §4. Ton et vocabulaire

**4.1 Parler directement au lecteur.** En français, « vous » partout, « nous » rarement (pour recommander ou s'engager : « Nous recommandons de tester sur une page cachée »). Choisissez un registre (vouvoiement conseillé) et gardez-le dans tout l'article.

**4.2 Phrases de 15 mots en moyenne, 25 au plus.** Voix active, présent, verbes concrets.

**4.3 Mots à bannir** (le script les signale) : *simplement, facilement, fluide, en toute simplicité, idéal, puissant, sans effort, n'hésitez pas, il est important de noter, en effet, comme mentionné, incontournable, essentiel, révolutionnaire*. Ils promettent au lieu de décrire, ou remplissent la phrase.

**4.4 Le terme courant d'abord, le terme technique entre parenthèses une seule fois.** Ne pas expliquer ce que le lecteur de l'article sait déjà : un développeur qui installe un script sait ce qu'est HTML.
- Avant : « Saisissez l'URL de l'endpoint. »
- Après : « Saisissez l'adresse que l'outil doit appeler (l'endpoint de votre API). »
- Un bouton, un champ ou un onglet s'écrit **exactement comme à l'écran**, dans la langue de l'interface, en gras.
- Un nom de produit ou de fonction non défini dans l'article d'origine ne se définit pas de mémoire : lien vers l'article qui le présente, ou `[À VÉRIFIER : définition]`.

**4.5 Des chiffres exacts.** Durées, limites, quotas : la valeur précise. Avant : « en quelques étapes simples ». Après : « en 4 étapes, environ 15 minutes ». Si la valeur n'est pas connue : `[À VÉRIFIER : durée]`, jamais un flou.

**4.6 Dire les limites sans détour, avec le contournement.** Exemple : « Il n'est pas possible de mettre ce canal en pause. Pour l'arrêter temporairement, **désactivez la connexion** dans les paramètres du canal. » Une limite hors de votre contrôle se dit aussi : « Cette erreur se corrige chez le fournisseur de messagerie, pas dans l'outil. »

**4.7 Pas d'exclamation, pas d'humour gratuit, pas de métaphore.** Elles n'aident pas à trouver ni à faire.

## §5. Mise en forme

**5.1 Le gras est réservé aux éléments d'interface** (boutons, onglets, champs) et au terme-clé en tête de puce. Pas pour souligner une phrase entière.

**5.2 Chemin de navigation avec « > »** : `**Paramètres > Intégrations > Messagerie**`, en tête d'étape.

**5.3 Un encadré = une idée, en deux phrases au plus.** Dans Mindsay, le type dit ce qu'il contient : `info` (une précision), `warning` (une précaution), `tip` (un raccourci), `success` (le résultat attendu), `danger` (une action sans retour). Trois blocs enrichis par article au plus, encadrés compris : voir `blocs.md`.
- Pour un autre outil que Mindsay, écrivez l'encadré en citation : `> **Note :** …`, `> **Important :** …` ou `> **Astuce :** …`.
- Pas d'emoji : la couleur et l'icône du bloc suffisent.

**5.4 Pas de section importante sans visuel.** Une capture d'écran pour montrer où cliquer ou ce qu'on voit ; un schéma pour expliquer un fonctionnement, un calcul, un avant/après. Si l'article n'a pas l'image qu'il faut, la demander et la lister dans les points à faire.

**5.5 Une capture par écran, juste après l'étape qu'elle illustre, avec un texte alternatif** qui dit ce qu'elle montre : `![Formulaire de connexion avec le champ Adresse rempli](…)`.
- Regarder chaque capture avant de réécrire : elle donne les vrais noms de boutons et de champs, et contredit parfois le texte.
- Une capture qui montre un client réel ou le nom d'une personne se refait sur un compte de démonstration : la lister dans les points à vérifier.

**5.6 Tableaux pour comparer ou définir des valeurs**, toujours annoncés par une phrase.

**5.7 Intertitres.** Un verbe à l'infinitif pour une action (« Connecter la messagerie »), un groupe nominal précis pour un concept (« Les trois statuts »), une question pour un dépannage (« Le widget n'apparaît pas ? »). Jamais « Généralités », « Informations », « Détails ». Pas de titre de niveau 1 (`#`) dans le corps : le titre de l'article l'est déjà, les sections commencent à `##`.

**5.8 Fin d'article : la suite, pas une conclusion.** « Étapes suivantes » avec 1 à 3 liens, chacun suivi d'une phrase. Pour un lien vers un autre article du centre d'aide, utilisez la fonction de lien interne de l'éditeur plutôt qu'une adresse écrite en dur : le lien reste valable si l'article est renommé ou déplacé. Quand et comment renvoyer : voir `liens.md`. Dans un fichier markdown destiné à Mindsay, ce lien s'écrit `[texte](#/article/<identifiant de l'article>)` (ou `#/section/<identifiant>`), seulement vers une page de la même base.

## §6. Lisible par une IA

Un assistant qui s'appuie sur votre centre d'aide retrouve une section isolée et répond à partir d'elle, sans le reste de l'article.

**6.1 Chaque section se comprend seule.** Redire le nom de la fonction dans la section (« Dans le bloc Transfert, … »), pas « dans cet écran ».
**6.2 Chaque tableau et chaque bloc autonome est annoncé par une phrase.**
**6.3 Les intertitres reprennent les mots d'une question réelle** quand c'est possible (« Comment connecter ma messagerie ? »).
**6.4 Le public et l'accès sont dits** : rôle, option activée, abonnement chez un tiers.
**6.5 Les chiffres sont exacts** : une IA ne devine pas « quelques minutes ».
**6.6 Chaque sigle et terme de produit est défini à sa première apparition** dans l'article, ou relié à l'article qui le définit.
