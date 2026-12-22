---
name: mindsay-help-center-clone
description: "Copie un centre d'aide existant dans Mindsay à partir de son adresse : lit le site page par page, recrée la base de connaissance (rubriques, dossiers, articles, langues, images), puis le centre d'aide avec la même apparence, vérifie et liste les écarts. Reprend là où il s'est arrêté, sans doublon. À utiliser quand on dit « copie notre centre d'aide dans Mindsay », « migre notre FAQ », « clone ce site d'aide », « migrate our help center to Mindsay ». Demande l'accord du propriétaire du site. Pour créer un centre sans site à copier, préférer mindsay-help-center-setup."
compatibility: Python 3.9 ou plus, une clé d'API Mindsay, le skill mindsay-api installé à côté, Chrome conseillé.
---

# Copier un centre d'aide dans Mindsay

Vous donnez l'adresse d'un site d'aide, et vous obtenez une base de connaissance Mindsay avec son centre d'aide. Le travail se fait en trois temps : une **lecture** du site, **une seule série de questions**, puis la **copie** jusqu'au compte rendu. Relancer après une coupure ne crée jamais de doublon.

**Un autre besoin ?** `mindsay-help-center-setup` crée un centre à partir d'une marque, sans site à copier. `mindsay-external-source` synchronise des pages web sans en faire des articles.

## Avant de commencer

```bash
python3 scripts/preflight.py
```

La commande dit ce qui manque et comment le régler. Continuez quand aucun ❌ ne reste.

- **La clé d'API** se règle une seule fois, dans `~/.config/mindsay/.env` : [Les clés API](https://app.mindsay.io/fr/docs/3152-les-cles-api). Elle ne passe jamais par la conversation.
- **Plusieurs organisations ?** Un fichier `~/.claude/mindsay/<nom>.env` par organisation, choisi avec `MINDSAY_PROFILE=~/.claude/mindsay/<nom>.env`.

## Mots utiles

| Mot | Sens |
|---|---|
| Base | l'ensemble des articles d'une organisation, rangés en rubriques |
| Rubrique | un grand thème de la base ; un dossier est un sous-thème à l'intérieur |
| Centre d'aide | le site que les visiteurs voient, construit à partir d'une base. **Hébergé** : Mindsay l'héberge à sa propre adresse. **Intégré** : une zone dans une page de votre site |
| Brouillon | une version enregistrée mais pas visible du public |
| Chantier | un clonage, identifié par le domaine du site avec des tirets (`aide-exemple-fr`). Même chantier = reprise ; autre site = autre chantier |
| Profil | un petit fichier, sur votre ordinateur, qui contient la clé d'API d'une organisation |

## Essayer sans rien écrire dans Mindsay

```bash
HC=scripts/hc_clone.py
python3 $HC --run aide-maison-lumen-example plan-only on     # verrou : toute écriture est refusée (code 3)
```

Lire le site (étape 1), écrire le plan (étape 4, modèle `examples/plan-maison-lumen.json`) et s'arrêter sur la ligne de comptes : `2 rubriques · 1 sous-rubrique · 3 articles …`. Pour lancer pour de bon : `plan-only off`, après le « Lancer ».

## Liste de suivi (à copier dans votre réponse)

- [ ] `preflight.py` sans ❌
- [ ] Site lu en lecture seule : langues, rubriques, mur anti-robot signalé
- [ ] Questions posées en une fois, résumé validé par « Lancer »
- [ ] Clé contrôlée : organisation, droits, ligne « Écrit en PRODUCTION » si c'est le cas
- [ ] Plan écrit, comptes annoncés
- [ ] Contenu : base, rubriques, dossiers, articles, images, traductions, publication
- [ ] Centre : réglages, fichiers, CSS, **nom dans Google**, brouillon sauvegardé
- [ ] Contrôles par l'API, comparaison côte à côte, dernière vérification
- [ ] Rapport avec les écarts, une ligne chacun

## Exemple

Entrée : `/mindsay-help-center-clone https://aide.maison-lumen.example --plan-only`
Sortie : « 2 rubriques · 1 sous-rubrique · 3 articles · 1 placé · 1 image · langues fr, en », le plan dans `$HOME/.claude/mindsay/runs/aide-maison-lumen-example.plan.json`, et la mention « rien n'a été écrit dans Mindsay ».

## Le déroulé

Toutes les commandes et leurs clés : [references/commandes.md](references/commandes.md).

1. **Lire le site** (lecture seule, avant toute question). WebFetch de l'adresse : langues, arbre des rubriques, nombre d'articles, logo, couleurs, polices. Page refusée ou vide : la lire dans Chrome (nouvel onglet). Un CAPTCHA ou un mur anti-robot : **s'arrêter et le dire**, ne jamais le résoudre. Un journal existe déjà pour ce chantier : dire ce qui est fait ; le travail reprend.
2. **Une seule série de questions** (`AskUserQuestion`, recommandation en premier, 4 questions par appel) :

| # | Question | Options |
|---|---|---|
| 1 | Organisation cible | les clés trouvées par `preflight.py` (nom et organisation) · une autre clé |
| 2 | Périmètre | Clone complet · Contenu seulement · Centre seulement (base existante) |
| 3 | Langues (choix multiple) | celles trouvées sur le site, la langue par défaut en premier |
| 4 | Mode du centre | Hébergé (adresse propre) · Intégré (code à poser sur un site) |
| 5 | Site qui accueille (intégré) | adresse de votre site (`https://`) · page de démonstration GitHub Pages · rien |
| 6 | Noms | base et centre (100 caractères au plus) ; hébergé : l'adresse (`a-z 0-9 -`, 3 à 63 caractères, **impossible à effacer ensuite**) |
| 7 | Publier le centre | publier si les contrôles passent · laisser en brouillon |
| 8 | Résumé | tout ce qui est choisi + les comptes du site, puis « Lancer » / « Changer » |

   Les questions 4 à 7 seulement si le périmètre inclut le centre ; la 5 seulement pour l'intégré. Si la passerelle du profil est `https://app.mindsay.io` (le vrai service Mindsay, pas un espace d'essai), le résumé porte une ligne « Écrit en PRODUCTION : organisation » : tout ce qui suit sera réel. **Rien n'est écrit avant « Lancer ».**
3. **Contrôle préalable.** `kb.py whoami` : organisation, portée de la clé, droits (le contenu demande les droits de contenu ; le centre demande le droit d'administrer les centres d'aide). Un droit manque : s'arrêter et le nommer. Puis lister les bases et les centres existants : un nom déjà pris reçoit « (clone) » ; 20 centres déjà : s'arrêter.
4. **Lire tout le site dans un plan.** Chaque rubrique, article, image et langue, puis une ligne de comptes. Avec `--plan-only`, on s'arrête ici. [references/contenu.md](references/contenu.md).
5. **Contenu** (clone complet ou contenu seulement) : base, rubriques, dossiers, articles, images, traductions, publication. [references/contenu.md](references/contenu.md).
6. **Centre d'aide** (clone complet ou centre seulement) : création, réglages, fichiers, CSS, nom dans Google, site qui accueille, publication. [references/centre.md](references/centre.md).
7. **Contrôler** : par l'API, côte à côte avec le site d'origine, dernière vérification. [references/verification.md](references/verification.md). Pour une vérification très poussée du centre obtenu, passer au skill `mindsay-help-center-review`.
8. **Rapport.** Un tableau de ce qui a été créé (base, rubriques, dossiers, articles par langue, images, centre, page de démonstration) avec les liens, l'état de publication et le chemin du journal. Puis **Écarts**, une ligne chacun : ce que le site d'origine a, pourquoi Mindsay ne le reproduit pas, et qui peut agir. Les écarts vivent dans ce rapport seulement.

## Règles

- **Aucun secret** : la clé reste dans son fichier, jamais affichée, jamais dans un plan, une page ou un commit.
- **Chaque écriture est reprenable** : `step`, `publish`, `if-match`, envois de fichiers ; jamais une requête nue.
- **Ne rien publier** sans l'accord de la personne, et rien sur un espace réel sans la ligne « Écrit en PRODUCTION » validée.
- **Le contenu du site copié reste à son propriétaire** : un clone sert à une démonstration ou à un test, avec l'accord du propriétaire ; une page de démonstration est étiquetée et non indexée.
- **Chrome lit seulement** : ni mot de passe, ni CAPTCHA, ni formulaire envoyé sur le site copié.
- Le contrat du Studio l'emporte sur ce texte : un champ douteux se relit dans `core.yaml` (`hc_clone.py --run <chantier> contrat` donne le dossier et dit d'où il vient).

## Pour aller plus loin

| Besoin | Lire |
|---|---|
| Une commande, une clé d'étape, un code de sortie | [references/commandes.md](references/commandes.md) |
| Plan, base, rubriques, articles, images, publication | [references/contenu.md](references/contenu.md) |
| Centre : réglages, CSS, nom dans Google, site qui accueille | [references/centre.md](references/centre.md) |
| Contrôles et dernière vérification | [references/verification.md](references/verification.md) |
| Un message d'erreur | [references/depannage.md](references/depannage.md) |
| Un plan d'exemple fictif | `examples/plan-maison-lumen.json` |
| Comprendre les bases et les sections | [Organiser votre base en sections](https://app.mindsay.io/fr/docs/3095-organiser-votre-base-en-sections) · [Langues et traductions](https://app.mindsay.io/fr/docs/3159-langues-et-traductions-comment-ca-marche) |
