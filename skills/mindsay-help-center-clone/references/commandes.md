# Les commandes de `hc_clone.py` et les clés d'étape

**Quand lire** : avant d'écrire dans Mindsay, pour choisir la bonne commande et nommer correctement une clé d'étape. Pour une erreur, voir [depannage.md](depannage.md).

## Sommaire
- Réglages communs
- Commandes
- Clés d'étape
- Codes de sortie

## Réglages communs

```bash
SKILL_DIR="<dossier de ce skill>"                       # celui qui contient SKILL.md
KB="$SKILL_DIR/../mindsay-api/scripts/kb.py"
HC="$SKILL_DIR/scripts/hc_clone.py"
PY=python3                                              # sous Windows : python
export MINDSAY_PROFILE="$HOME/.claude/mindsay/<profil choisi>.env"   # la clé reste dans ce fichier
```

`<chantier>` = le domaine du site avec les points remplacés par des tirets (`aide-exemple-fr`). Même chantier = reprise ; nouveau chantier = nouveau clone.
Le journal de reprise est `$HOME/.claude/mindsay/runs/<chantier>.json` ; le plan `…/<chantier>.plan.json` ; les corps de requête `…/<chantier>/`.

## Commandes

| Commande | Rôle |
| --- | --- |
| `$PY "$KB" get <chemin>` | Lecture (les écritures ne passent jamais directement par `kb.py`) |
| `$PY "$HC" --run <chantier> plan-only on\|off\|status` | Verrou « aucune écriture » : `on` au début, `off` au « Lancer » |
| `$PY "$HC" --run <chantier> contrat` | Dossier qui contient le contrat du Studio, fourni avec `mindsay-api` |
| `$PY "$HC" --run <chantier> step <clé> <MÉTHODE> <chemin> [json \| @fichier.json]` | **Toute écriture JSON**, une fois par clé ; relancée, rend l'identifiant enregistré |
| `$PY "$HC" --run <chantier> publish <clé> <idArticle> <CANAUX,…> <langues,…>` | Relecture → publication de chaque langue → canaux (articles seulement, jamais un dossier) |
| `$PY "$HC" --run <chantier> if-match <MÉTHODE> <chemin> <révision> [json \| @fichier.json]` | Sauvegarde et publication du brouillon du centre (`If-Match` obligatoire) |
| `$PY "$HC" --run <chantier> article-image <idArticle> <url \| fichier>` | Image du corps d'un article → `{id, url}` |
| `$PY "$HC" --run <chantier> centre-file <idCentre> <image\|font\|icon> <url \| fichier>` | Logo, images d'en-tête et de pied, polices woff2, icônes |
| `$PY "$KB" md2tiptap <fichier.md>` | Markdown → Tiptap (ni images ni tableaux : à construire à la main) |
| WebFetch, puis Claude in Chrome | Lecture des pages du site d'origine |

## Clés d'étape

Des **noms** qui identifient chaque écriture (jamais des identifiants) : `base`, `base-languages`, `section:<rubrique>`, `section-tr:<rubrique>:<langue>`, `folder:<chemin-de-rubrique>`, `folder-tr:<chemin-de-rubrique>:<langue>`, `article:<url>`, `article-body:<url>`, `article-tr:<url>:<langue>`, `placement:<url>:<rubrique>`, `publish:<url>`, `centre`, `centre-patch`, `centre-seo`.

Avant le premier appel de chaque sorte, lire ce que la requête accepte dans le contrat du Studio (`core.yaml`, dans le dossier que donne la commande `contrat` : chercher le chemin, puis le schéma). Le contrat l'emporte sur ce texte ; un 400 veut dire « relire », jamais « deviner un champ ».

## Codes de sortie

| Code | Sens |
| --- | --- |
| 0 | fait |
| 1 | le serveur a refusé, ou une langue reste hors ligne |
| 2 | mauvais usage, fichier ou JSON manquant |
| 3 | le chantier est en `plan-only` : rien n'a été écrit |
