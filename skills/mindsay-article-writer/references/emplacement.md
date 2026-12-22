# Où écrire l'article : regarder la structure avant d'écrire

Un excellent article au mauvais endroit, ou en double d'un article existant, ne sert à personne. Avant d'écrire une ligne, regardez ce que la base contient déjà.

## Sommaire
- Les cinq questions à se poser
- Comment regarder la structure
- Les conventions de rangement
- Ce que le brief doit dire

## Les cinq questions à se poser

1. **Un article existe-t-il déjà sur ce sujet ?** Cherchez par mots-clés, y compris des synonymes. S'il existe, on le met à jour plutôt que d'en créer un second.
2. **S'il existe, couvre-t-il la même tâche ?** Un article = une tâche. Deux tâches dans un article demandent de le couper en deux.
3. **Dans quelle section le lecteur le cherchera-t-il ?** Pensez à ce qu'il fait (« connecter », « comprendre », « réparer »), pas à l'organigramme de votre équipe.
4. **Quel est l'article parent ?** Une fonctionnalité a une page d'ensemble ; ses procédures sont des articles enfants. S'il n'y a pas de parent, l'article se range à la racine de sa section.
5. **Qui doit le lire ?** Les clients (centre d'aide), les conseillers (Espace agents), un bot. Cela décide des canaux de diffusion.

## Comment regarder la structure

Avec le skill `mindsay-knowledge-base` (une clé d'API est requise). `S` est son dossier `scripts/`.

```bash
python3 $S/mindsay.py bases                              # quelle base ?
python3 $S/mindsay.py --base <id> tree                   # sections, articles et sous-articles
python3 $S/mindsay.py --base <id> find "mot-clé"         # un article du même sujet existe-t-il ?
python3 $S/mindsay.py --base <id> read "<titre>"         # le ton et le niveau de détail d'un voisin
```

Sans accès à Mindsay, demandez à la personne : la section, l'article parent, un article voisin à imiter, et les lecteurs visés.

Lisez au moins l'article parent et deux articles voisins : le nouvel article reprend leurs noms d'éléments, leur niveau de détail et leur façon de s'ouvrir.

## Les conventions de rangement

- **Titre** : un verbe et un objet, au présent de l'impératif ou à l'infinitif selon les voisins (« Connecter votre boîte mail »). Pas de numéro, pas de « Comment… ? » sauf FAQ.
- **Description** : une phrase de 15 à 20 mots, à l'indicatif, qui dit ce que le lecteur fait ou obtient (« Vous reliez Gmail ou Outlook à Mindsay pour recevoir vos e-mails dans la boîte partagée. »). Elle sert dans les résultats de recherche.
- **Ordre** : du plus général au plus précis, ou dans l'ordre où le lecteur fait les choses. Un article de dépannage va après les articles de configuration qu'il complète.
- **Liens** : chaque article renvoie vers son parent et ses voisins directs, avec le lien interne de l'éditeur (`[texte](#/article/<identifiant>)`), jamais une adresse écrite en dur.
- **Canaux** : un article vu par les clients se diffuse dans le centre d'aide ; une consigne interne seulement dans l'Espace agents.

## Ce que le brief doit dire

Ajoutez une ligne **Emplacement** au brief :

> Emplacement : base *Aide produit* › section *Boîte de réception* › sous l'article *Boîtes mail*, après *Ajouter une boîte mail*. Aucun article existant ne couvre la déconnexion d'une boîte. Diffusion : centre d'aide.

Faites-la valider par la personne **avant** de créer l'article : déplacer un article publié après coup casse les liens et les habitudes des lecteurs.

Documentation Mindsay : [Organiser votre base en sections](https://app.mindsay.io/fr/docs/3095-organiser-votre-base-en-sections) · [Choisir où un article est diffusé](https://app.mindsay.io/fr/docs/3102-choisir-ou-un-article-est-diffuse).
