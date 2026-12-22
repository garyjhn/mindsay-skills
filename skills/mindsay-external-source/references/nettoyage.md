# Nettoyer le texte lu : sélecteurs, rendu JavaScript, scénario

**Quand lire** : après la première synchronisation, quand `auditer` ne dit pas « propre ». Sommaire : ce que le moteur retire seul · trouver le bon sélecteur · rendu JavaScript · scénario (actions permises, exemples) · réglage d'une seule page · la boucle de contrôle.

## Ce que le moteur retire déjà

D'office : `script`, `style`, `header`, `footer`, `[role=dialog]`, `[class*=modal]` et les images. Tant qu'aucune liste n'est donnée, la liste de base `nav`, `aside`, `.cookie-banner` s'applique en plus. **Dès qu'on donne une liste, elle remplace la liste de base** : redonner `nav`, `aside`, `.cookie-banner` si on les veut encore (une liste vide `[]` n'en retire aucun). Ce qui reste souvent : menu de pays ou de langue, bandeau de cookies à d'autres noms, « articles liés », formulaire de lettre d'information, boutons de partage, fil d'Ariane, avis clients, pied de page à `div` plutôt que `footer`.

## Trouver le bon sélecteur (sans deviner)

1. `auditer` donne les **lignes qui reviennent sur la plupart des pages** : c'est presque toujours le texte du bloc à retirer.
2. Ouvrir une page du site (Chrome avec l'extension Claude, ou le navigateur intégré), chercher ce texte, regarder l'élément : sa `class` ou son `id` donnent le sélecteur (`#bandeau-cookies`, `.menu-pays`). Préférer un `id` ou une `class` **propre à ce bloc**. Demander à l'équipe web du site si le nom change d'une page à l'autre.
3. Vérifier qu'il **ne contient pas le contenu** : le sélecteur ne doit jamais être `main`, `article`, `body`, `section`, `#content`… (le script avertit). Retirer le contenu rend la page vide : verdict « à revoir ».
4. Un sélecteur par élément de la liste (`"#a"`, `".b"`), **jamais** « #a, .b » collé : refusé. Pas de virgule.
5. Poser : `python3 scripts/source_externe.py reglages <source> --selecteur "#bandeau-cookies" ".menu-pays"`. **Attention** : la liste donnée **remplace** l'ancienne et la liste de base ; redonner ceux à garder (le script avertit).
6. Les réglages ne s'appliquent qu'à la **prochaine synchronisation** : `synchroniser <source> --attendre` puis `auditer <source>`.

## Rendu JavaScript : toujours actif

Le moteur exécute le JavaScript de la page, on ne peut pas l'éteindre. Trois réglages pour les pages qui se construisent après coup :

| Symptôme (dans `auditer`) | Réglage |
|---|---|
| Texte très court, « Chargement… » | `--attente 8` (secondes, 0 à 25 ; 5 par défaut) |
| Le contenu apparaît dans un bloc précis | `--attendre-element '#avis'` : attend cet élément avant de lire |
| Le contenu se charge en descendant la page | `--defilement oui` |

## Scénario JavaScript : des clics, pas du code

Pour ce que les réglages ci-dessus ne couvrent pas : déplier une FAQ, refuser des cookies, cliquer « voir plus ». C'est une **liste d'actions** (fichier JSON), 30 au plus, 8 000 caractères au plus, **une seule clé par action**. Le JavaScript libre (`execute`) est **refusé** ; un champ inconnu fait échouer la lecture chez le moteur, crédits dépensés : le script les vérifie d'avance.

| Action | Champs permis (requis en gras) | Sert à |
|---|---|---|
| `click` | **selector**, ignore_if_not_visible, multiple | refuser les cookies, déplier, « voir plus » |
| `fill` | **selector**, **value**, clear | remplir un champ |
| `wait` | un nombre de millisecondes (pas un objet) | laisser le temps d'apparaître |
| `wait_for_selector` | selector, state, timeout, ignore | attendre un élément |
| `wait_for_navigation` | timeout | après un clic qui change de page |
| `scroll` | selector (`bottom` ou un sélecteur), element, infinite, click_selector | défiler ; jamais de champ `y` |
| `condition` | status_code, selector, selector_state, timeout, action | faire si, sinon passer |

Exemple (`examples/scenario-cookies-et-questions.json`) : refuser le bandeau, déplier toutes les questions, descendre, attendre.

```json
[{"click": {"selector": "#bandeau-cookies .refuser", "ignore_if_not_visible": true}},
 {"wait": 800},
 {"click": {"selector": ".faq-question", "multiple": true, "ignore_if_not_visible": true}},
 {"scroll": {"selector": "bottom"}},
 {"wait": 1200}]
```

`ignore_if_not_visible: true` évite l'échec quand le bandeau n'apparaît pas sur une page. Poser : `reglages <source> --scenario scenario.json` ; l'enlever : `--scenario aucun`. Le scénario vaut pour **toutes** les pages de la source ; le garder minimal.

## Une seule page différente

Une page qui a besoin d'un réglage que les autres n'ont pas (une FAQ à déplier) se règle **seule**, sans toucher la source : `PUT /core/external-pages/{id}/fetch-settings` (voir [api.md](api.md)), ou l'écran de la page (« Paramètres de la page »). Mettre `null` = « comme la source ».

## La boucle de contrôle (3 tours au plus)

1. `synchroniser` puis `auditer` : lire verdict, lignes répétées, pages courtes.
2. Un seul changement à la fois (un sélecteur, ou une attente, ou un scénario), puis `synchroniser` à nouveau (relecture forcée de toutes les pages : chaque page est facturée).
3. Au 3e tour sans « propre » : s'arrêter, dire ce qui reste, proposer d'exclure les pages en cause de la source plutôt que de les laisser sales.
4. Au verdict « propre », **lire quand même deux ou trois pages en entier** (écran de la page dans Mindsay, ou `GET /core/external-pages/{id}/passages`) : le verdict est un échantillon et ne voit pas le texte faux ou périmé.
5. Une page relue dont le texte change est **dépubliée** si elle a la dépublication automatique, et son relecteur est prévenu : prévenir avant de changer un réglage sur une source déjà vérifiée.
