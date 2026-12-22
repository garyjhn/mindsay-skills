# Analyser un site et choisir les pages

**Quand lire** : avant de lancer l'analyse, et pendant le tri. Sommaire : le but · chemins · sous-domaines et « ? » · plafond et crédits · tri · langues et fréquence · analyse incomplète.

## Le but : peu de pages, toutes utiles

Une page utile répond à une question qu'un visiteur pose vraiment (livraison, retours, tarifs, fonctionnement). Une page inutile fait des réponses fausses ou longues : conditions générales citées à la place d'une réponse, panier, page 2 d'une liste. Commencer par **le plus petit périmètre qui répond aux 20 questions les plus fréquentes**, puis élargir si des réponses manquent. Retirer une page est facile ; défaire des mauvaises réponses est long.

## Les chemins (le seul levier qui économise la lecture)

- `--exclure '/blog/*' '/cgu'` : chemins que l'analyse ne rapporte pas. Un chemin seul, sans nom de site, `*` pour « toute suite de caractères, `/` compris ». 50 au plus.
- `--garder '/aide/*'` : à la place, ne garder que ces chemins. **Jamais les deux listes ensemble** : Mindsay refuse.
- Ils se posent **à l'analyse, et seulement là** : le moteur explore le site avec eux. Posés après coup, les pages ont déjà été lues et facturées. Pour changer de périmètre après coup : relancer une analyse.
- Dans le doute : `--garder` pour un site dont on connaît la zone utile (un sous-dossier d'aide), `--exclure` pour un site dont on veut tout sauf quelques zones (blog, boutique).

## Sous-domaines et adresses à « ? »

- **Sous-domaines : non** par défaut (`aide.exemple.fr` n'est pas rapporté par l'analyse de `exemple.fr`). Choix **définitif**, fait à l'analyse. `www.exemple.fr` et `exemple.fr` sont toujours le même site. Si la documentation vit sur un sous-domaine, analyser **ce** sous-domaine comme site à part.
- **Adresses à « ? » : ignorées** par défaut (filtres, recherches, cartes). Les garder seulement si le site met de vrai contenu derrière (`--garder-points-interrogation`). Mindsay les liste, on peut les relire dans l'écran de la source.
- Les doublons (http/https, `www.`, barre finale, ancre, `utm_*`) sont fusionnés automatiquement.

## Plafond, crédits, budget

- Le **plafond de pages** de l'organisation vaut pour toutes les sources. Une sélection au-delà est refusée en entier (rien n'est créé) avec les chiffres.
- Une analyse consomme des crédits de lecture ; chaque page cochée est ensuite lue (donc facturée) à chaque synchronisation.
- Une analyse **incomplète** (budget atteint, durée dépassée, moteur limité à 5 000 pages) : relancer repart de zéro et s'arrête au même endroit. **Réduire le périmètre** (chemins) au lieu de relancer.
- Une analyse prête **expire au bout de 24 h** : créer la source dans la journée.

## Le tri (`trier`)

`trier` classe les pages trouvées. Il écarte, avec la raison : mentions légales et cookies, connexion et compte, panier et paiement, résultats de recherche, listes générées (étiquettes, auteurs, archives, page 2…), flux et pages techniques, plan du site, remerciements et inscriptions, fichiers (un PDF se téléverse comme document), pages d'erreur, versions imprimables, autres langues si `--langues`, autres sous-domaines. Avec `--max N`, il garde d'abord les pages les moins profondes (les plus générales).

C'est une **proposition**, pas une décision : relire le plan (`plan.json`), retirer ce qui ne sert à rien, **rajouter** une page écartée à tort (par exemple des conditions de livraison dans `/cgv`). Compter les pages par rubrique : une rubrique de 300 articles de blog écrase 10 pages d'aide dans les réponses ; l'exclure à l'analyse.

Quand `trier` propose des chemins (« ces chemins économisent la lecture »), c'est que beaucoup de pages écartées partagent un préfixe : relancer l'analyse avec ces chemins **seulement si l'analyse n'a pas encore été payée** ; sinon, retirer les pages de la sélection suffit (elles sont gardées « retirées » et ne reviennent pas).

## Langues et fréquence

- Garder **une langue par source** quand le site a des préfixes (`/fr/`, `/en/`) ; créer une source par langue utile si besoin. Mindsay détecte la langue de chaque page ; corriger une page mal détectée dans son écran.
- Fréquence : `HOURLY` tarifs et disponibilités (peu de pages seulement) · `DAILY` actualités · `WEEKLY` centre d'aide (**le bon défaut**) · `MONTHLY` conditions · `QUARTERLY` pages stables · `MANUAL` jamais toute seule. Une page peut avoir sa fréquence propre.
- Une **redécouverte** (périodique ou « Relancer l'analyse ») ajoute les pages nouvelles, publiées sur les canaux de la source, sans geste humain : d'où l'intérêt de garder les Bots éteints tant que la source n'est pas maîtrisée, et de relire les « nouvelles pages ».
