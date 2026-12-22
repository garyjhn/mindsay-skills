---
name: mindsay-api
description: "Appelle l'API Mindsay avec une clé d'API : créer une base et ses sections, gérer groupes et accès, importer ou publier des articles en nombre sans doublon, comprendre une réponse 403 ou 409. À utiliser quand on dit « crée une base », « importe ces 200 articles », « donne accès à ce groupe », « appelle l'API Mindsay », « use the Mindsay API ». Pour lire ou modifier quelques articles, préférer mindsay-knowledge-base. Sert aussi de socle aux skills du centre d'aide."
---

# Appeler l'API Mindsay

Vous pilotez un espace Mindsay par son API, avec la clé de la personne : bases, sections, groupes et articles, un par un ou par centaines. Chaque écriture est annoncée avant, et relue après.

**Pour lire, corriger ou publier quelques articles**, prenez plutôt `mindsay-knowledge-base` : il écrit tous les blocs de l'éditeur et garde une sauvegarde.

## Avant de commencer

1. **Python 3.9 ou plus**, sans rien installer.
2. **Une clé d'API Workspace.** La personne la crée dans **Paramètres › Intégrations › Clés API** et y coche les permissions utiles. Marche à suivre : [Les clés API](https://app.mindsay.io/fr/docs/3152-les-cles-api).
3. **La clé dans un fichier privé.** La personne écrit elle-même cette ligne dans `~/.config/mindsay/.env`. La clé ne passe jamais par la conversation :
   ```
   MINDSAY_API_KEY=msk_…
   ```
4. **Le contrôle**, sans aucune écriture :
   ```bash
   python3 scripts/kb.py whoami
   python3 scripts/kb.py get /core/bases
   ```

**Plusieurs organisations ?** Créez un fichier par organisation, `~/.claude/mindsay/<nom>.env`, avec la même ligne. Demandez laquelle utiliser à chaque nouvelle tâche, puis indiquez-la : `MINDSAY_PROFILE=~/.claude/mindsay/<nom>.env python3 scripts/kb.py whoami`.

## Le déroulé

```
- [ ] 1. whoami : la bonne organisation, les bonnes permissions
- [ ] 2. Lister l'existant
- [ ] 3. Annoncer le plan et attendre l'accord
- [ ] 4. Écrire
- [ ] 5. Relire ce que verra le lecteur
- [ ] 6. Rendre le compte
```

**1. Vérifier la clé.** Dites ces trois points à la personne avant toute écriture :

| Champ de `whoami` | Ce qu'il change |
| --- | --- |
| `company.name` | L'organisation qui sera modifiée. Une erreur ici est la plus coûteuse |
| `keys[].scope` | `TENANT` : toutes les bases. `GROUP` : celles du groupe du propriétaire, et aucune s'il n'a pas de groupe |
| `keys[].permissions` | L'écriture prévue doit y figurer, sinon l'API répond 403 |

**2. Lister avant de créer** : `get /core/bases`, `get /core/bases/<id>/sections`, `get /rbac/groups`. Une base « absente » est parfois seulement invisible pour cette clé.

**3. Annoncer le plan** : bases, sections, nombre d'articles, canaux. Attendez un accord explicite. Une lecture n'en demande pas.

**4. Écrire** avec les commandes ci-dessous.

**5. Relire.** Un code de succès ne prouve pas que l'article s'affiche. Rejouez la requête du lecteur :

```bash
python3 scripts/kb.py get "/core/articles?baseId=<id>&channel=HELP_CENTER&status=PUBLISHED"
```

**6. Rendre le compte** : ce qui est créé, ce qui est visible, ce qui ne l'est pas, ce qui reste à faire à la main.

## Exemple

**Demande** : « Ajoute ces 4 articles dans la section Livraison et affiche-les dans le centre d'aide. »

**Avant d'écrire** : « Organisation Maison Lumen. Je vais créer 4 articles dans *Livraison* et les diffuser dans le centre d'aide. Je lance ? »

**Après** : « 4 articles créés et publiés. Les 4 apparaissent dans la section *Livraison* du centre d'aide. »

## Les routes courantes

Adresse : `https://app.mindsay.io/gw/api`, puis `/core` pour le contenu ou `/rbac` pour les personnes. Le client ajoute les en-têtes `X-Api-Key` et `X-Tenant-Id`.

```
/core/bases                                    GET POST
/core/bases/{id}                               GET PUT DELETE
/core/bases/{id}/sections                      GET POST
/core/articles?baseId=&sectionId=&status=&channel=   GET
/core/articles                                 POST
/core/articles/{id}                            GET PUT DELETE
/core/articles/{id}/submit-review | publish | unpublish | archive   PUT
/core/articles/{id}/channels                   PUT
/core/articles/search?q=                       GET
/rbac/company  /rbac/api-keys/me  /rbac/users  /rbac/roles  /rbac/groups   GET
```

```bash
python3 scripts/kb.py post /core/bases '{"name": "Aide produit", "icon": "BookOpen"}'
```

Les champs de chaque route sont dans [le contrat](references/contract/README.md), qui l'emporte sur ce texte.

## Publier

Un article s'affiche quand il est **publié** et qu'il a au moins un **canal**. La commande `diffuse` enchaîne relecture, publication et canaux :

```bash
python3 scripts/kb.py diffuse <id de l'article> HELP_CENTER INTERNAL_AGENTS
```

| Canal | Où l'article s'affiche |
| --- | --- |
| `HELP_CENTER` | Le centre d'aide public |
| `INTERNAL_AGENTS` | L'Espace agents et l'extension Chrome |
| `EXTERNAL_CONNECTORS` | Les bots et les connecteurs |

- La publication nomme les langues. En mode « langues liées », publier une langue met aussi en ligne les autres, brouillons compris : prévenez la personne.
- Un sous-article s'affiche sous son parent si le parent a le même canal.

## Écrire en nombre, sans doublon

Au-delà de quelques écritures, écrivez un script qui importe `kb.py` et passe par `step`. Chaque clé n'est exécutée qu'une fois : relancer le script après une coupure ne crée rien en double.

```python
from kb import step, diffuse, md_to_tiptap

base = step("base", "POST", "/core/bases", {"name": "Aide produit", "icon": "BookOpen"})
section = step("section:livraison", "POST", f"/core/bases/{base}/sections", {"name": "Livraison"})
article = step("article:delais", "POST", "/core/articles", {
    "baseId": base, "sectionId": section, "title": "Connaître les délais de livraison",
    "description": "Vous trouvez le délai de chaque mode de livraison.",
    "content": md_to_tiptap(open("delais.md", encoding="utf-8").read()),
})
diffuse(article, ["HELP_CENTER"])
```

- Le journal est dans `manifest.json` ; `MINDSAY_MANIFEST` en choisit un autre.
- `md_to_tiptap` convertit les titres, listes, citations, extraits de code et liens. Pour les tableaux, images et blocs de l'éditeur, utilisez `md2tiptap.convert` du skill `mindsay-knowledge-base`.
- Le client réessaie seul les réponses 429, 502, 503 et 504. Un 400, un 403 ou un 409 est une réponse, pas une panne : corrigez avant de relancer.

## Dépannage

| Ce que vous voyez | Cause | Que faire |
| --- | --- | --- |
| 401 | Clé incomplète, expirée ou révoquée | En créer une autre |
| 403 sur une base | La clé a la portée d'un groupe sans accès | Donner l'accès au groupe, ou utiliser la clé d'un Admin |
| 403 sur une écriture | Permission absente de la clé | Les permissions d'une clé ne changent pas : en créer une autre |
| Recherche vide | Mauvais paramètre | `?q=`, et la liste est dans `items` |
| Article publié mais invisible | Aucun canal | `diffuse`, ou `put /core/articles/<id>/channels` |
| Accès perdus après la modification d'un groupe | `PUT /rbac/groups/{id}` remplace toute la liste | Renvoyer aussi les accès existants |

## Règles de sécurité

- La clé reste dans son fichier : jamais dans une commande, un script ou une réponse. Si elle a été collée dans la conversation, conseillez de la révoquer.
- Une suppression demande un accord pour cet élément précis.
- Aucun contenu de test dans un espace réel.

Documentation Mindsay : [Les clés API](https://app.mindsay.io/fr/docs/3152-les-cles-api) · [Toutes les permissions](https://app.mindsay.io/fr/docs/3145-toutes-les-permissions-de-mindsay) · [Groupes et règles d'accès](https://app.mindsay.io/fr/docs/3151-groupes-et-regles-d-acces-le-detail) · [Réglages d'une base](https://app.mindsay.io/fr/docs/3158-reglages-d-une-base-de-connaissances-tous-les-champs).
