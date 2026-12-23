# Les commandes de mindsay.py

Toutes acceptent `--base <id>` avant ou après le nom de la commande. `S` = dossier `scripts/` du skill.

## Sommaire
- Explorer : doctor, bases, sections, tree, find, link, read, check, export
- Écrire : create, update
- Mettre en ligne : publish, channels
- Ranger : move, delete, restore, image

## Explorer (ne modifie rien)

| Commande | Ce qu'elle fait | Exemple |
| --- | --- | --- |
| `doctor` | Vérifie clé, espace, connexion, bibliothèque markdown | `python3 $S/mindsay.py doctor` |
| `bases` | Liste les bases accessibles avec leur identifiant | `… bases` |
| `sections` | Liste les sections d'une base | `… --base <id> sections` |
| `tree [--section X]` | Arborescence : titre, statut, identifiant court | `… --base <id> tree --section Guides` |
| `find <motif>` | Cherche dans les titres | `… --base <id> find "widget"` |
| `link <motif>` | Donne le lien interne prêt à coller vers les articles dont le titre contient le motif, et signale ceux qui ne sont pas publiés | `… --base <id> link "boîte mail"` |
| `check <article>` | Contrôle un article : structure des blocs, liens internes, images, nombre de blocs enrichis, description, puis la page publique (adresse, code HTTP, titre affiché). Code de sortie 1 s'il y a une erreur | `… --base <id> check "Installer le widget"` |
| `read <article>` | Fiche et contenu. `--format md` (markdown seul), `json` (tout), `--out fichier`, `--publiee` (version en ligne au lieu du brouillon) | `… read "Installer le widget" --format md --out a.md` |
| `export --out <dossier>` | Copie toute la base sur l'ordinateur : un fichier markdown par article, par version et par langue, plus `index.json` (titre, section, canaux, dates, vérification, votes). `--archives` ajoute les articles archivés. S'arrête si le dossier n'est pas vide, et nomme chaque version non copiée | `… --base <id> export --out copie` |

`read` affiche la version de travail : le brouillon s'il existe, sinon la version publiée. La ligne « canaux » dit où l'article est visible. Un bloc sans écriture lisible est recopié en JSON et signalé.

## Écrire (brouillon seulement)

| Commande | Options | Garde-fous |
| --- | --- | --- |
| `create` | `--title` `--section` (nom ou id) `--file` `--parent` `--desc` ; `--publish --canaux …` pour publier aussitôt | Crée un brouillon, contrôle les blocs avant envoi. `--publish` exige `--canaux` et l'accord |
| `update <article>` | `--file` `--title` `--desc` ; `--publish --canaux …` | Sauvegarde automatique. Refuse de remplacer un brouillon en cours (`--ecraser-brouillon`) ou de faire disparaître un bloc (`--accepter-perte`) |

Une image écrite avec un chemin local, `![Le menu](captures/menu.png)`, est lue à côté du fichier markdown et envoyée à Mindsay.

Exemple : `python3 $S/mindsay.py --base <id> update "Installer le widget" --file a.md`

## Mettre en ligne

| Commande | Options | Garde-fous |
| --- | --- | --- |
| `publish <article>` | `--langues fr,en` (défaut : langue d'écriture) `--canaux centre-aide,agents,bots` | Affiche titre, langues et canaux ; demande l'accord (`--oui`) |
| `channels <article>` | `--canaux …` (liste vide : retire de partout) | Article déjà publié ; accord demandé |

Exemple : `… publish "Installer le widget" --canaux centre-aide` puis, après accord, `… --oui`.

## Ranger

| Commande | Ce qu'elle fait |
| --- | --- |
| `move <article>` | `--first`, `--last` ou `--position N` : l'ordre parmi les articles de même niveau |
| `delete <article>` | Suppression définitive. Titre exact ou identifiant, accord (`--oui`), sauvegarde automatique, refuse s'il y a des sous-articles (`--avec-enfants`) |
| `restore <fichier>` | Remet une sauvegarde en brouillon (recrée l'article s'il n'existe plus). `--version publiee` pour la version en ligne de la sauvegarde |
| `image <article>` | `--file image.png` téléverse et affiche l'adresse ; `--rehost` copie sur Mindsay les images externes de l'article |

Les sauvegardes sont dans `~/mindsay-sauvegardes/` (variable `MINDSAY_BACKUP_DIR` pour changer).
