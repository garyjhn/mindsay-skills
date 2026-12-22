---
name: mindsay-external-source
description: "Synchronise un site web dans une base de connaissance Mindsay, sans menus, bandeaux ni pages inutiles : analyse le site, choisit les pages qui répondent à de vraies questions, crée la source externe, nettoie le texte lu, puis le contrôle avant de le donner aux Bots. À utiliser quand on dit « importe notre site », « synchronise ces pages », « crée une source externe », « les pages importées sont sales », « enlève le bandeau cookies », « sync a website into Mindsay ». N'écrit pas d'articles et ne copie pas un centre d'aide."
compatibility: Python 3.9 ou plus, une clé d'API Mindsay et le skill mindsay-api installé à côté.
---

# Synchroniser un site web dans Mindsay

Vous partez d'un site et vous obtenez une source externe **petite, propre et contrôlée**, que l'Espace agents et les Bots peuvent citer.

**Le principe : moins de pages, mais les bonnes.** Chaque page lue est facturée et compte dans le plafond de l'organisation. Une page de bruit (panier, mentions légales, liste générée) donne de mauvaises réponses.

**Un autre besoin ?** Pour écrire des articles : `mindsay-article-writer`. Pour recréer un centre d'aide sous forme d'articles : `mindsay-help-center-clone`.

## Avant de commencer

```bash
python3 scripts/preflight.py
```

La commande dit ce qui manque et comment le régler. Continuez quand aucun ❌ ne reste. La clé se règle une seule fois, dans `~/.config/mindsay/.env` ([Les clés API](https://app.mindsay.io/fr/docs/3152-les-cles-api)). Permissions utiles : [Permissions des sources externes](https://app.mindsay.io/fr/docs/3147-permissions-des-sources-externes).

Sur `app.mindsay.io`, toute écriture demande l'accord de la personne, puis l'option `--production-ok`.

## Le déroulé

```
- [ ] 1. Cadrer : questions à couvrir, langue, plafond de pages, base cible
- [ ] 2. Analyser le site une seule fois, avec ses chemins exclus
- [ ] 3. Trier et faire relire le plan
- [ ] 4. Créer la source, Bots éteints
- [ ] 5. Synchroniser et auditer
- [ ] 6. Nettoyer, trois tours au plus
- [ ] 7. Ouvrir aux Bots, avec accord
- [ ] 8. Rendre le compte
```

**1. Cadrer.** Demandez en une fois ce qui manque : le site, la base cible, les langues utiles, le plafond de pages, la personne qui relira. Lisez [analyse-et-tri.md](references/analyse-et-tri.md).

**2. Analyser.** Simulez d'abord, relisez, puis relancez sans `--dry-run` :

```bash
python3 scripts/source_externe.py analyser https://maison-lumen.example --base <id> --exclure '/blog/*' --dry-run
python3 scripts/source_externe.py suivre <analyse>
```

Les chemins exclus se posent **ici** : donnés plus tard, ils n'économisent aucune lecture. Les sous-domaines et les adresses contenant « ? » sont ignorés par défaut.

**3. Trier.** Relisez le plan avec la personne : retirez les pages qui ne répondent à aucune question, ajoutez celles qui manquent.

```bash
python3 scripts/source_externe.py trier <analyse> --langues fr --max 50 --sortie plan.json
```

**4. Créer.** Les Bots restent éteints ; seul l'Espace agents voit les pages.

```bash
python3 scripts/source_externe.py creer plan.json --base <id> --nom "Site Maison Lumen" --frequence WEEKLY
```

**5. Synchroniser et auditer.** Le verdict est **propre**, **à nettoyer** ou **à revoir**.

```bash
python3 scripts/source_externe.py synchroniser <source> --attendre
python3 scripts/source_externe.py auditer <source>
```

**6. Nettoyer.** Un changement à la fois, puis reprenez l'étape 5. Après trois tours sans verdict « propre », arrêtez-vous et proposez de retirer les pages en cause. Lisez [nettoyage.md](references/nettoyage.md).

| Ce qui reste dans le texte | Réglage |
| --- | --- |
| Menu, bandeau, pied de page | `reglages <source> --selecteur "#bandeau-cookies" ".menu-pays"` |
| Contenu qui arrive après coup | `--attente 8`, `--attendre-element '#avis'` ou `--defilement oui` |
| Questions à déplier | `--scenario scenario.json` |

**7. Ouvrir aux Bots**, quand le verdict est « propre » et que la personne est d'accord : `source_externe.py diffuser <source> --bots`.

**8. Rendre le compte**, au format ci-dessous.

## Exemple

**Demande** : « Importe maison-lumen.example dans la base Livraison, en français, sans le blog. »

**Compte rendu** :

```markdown
Source « Site Maison Lumen » créée dans la base Livraison, synchronisée chaque semaine.
- Pages : 13 gardées sur 22 (accueil, livraison, retours, entretien, contact).
- Écartées : 9 (mentions légales, panier, compte, recherche, autre langue).
- Réglages : bandeau de cookies et menu de pays retirés.
- Verdict : propre, sur les pages contrôlées. Deux pages lues en entier.
- Visible par : l'Espace agents. Bots éteints, en attente de votre accord.
```

## Règles

- **Rien n'est lancé « pour voir ».** Une analyse et chaque page lue sont facturées : `--dry-run` d'abord.
- **Les Bots restent éteints jusqu'au contrôle.** Par défaut, Mindsay leur donne chaque page dès son entrée dans la source.
- **Pas de JavaScript libre.** Mindsay accepte des actions (cliquer, attendre, défiler), pas du code.
- **Jamais** de site privé, d'adresse locale ou de page derrière un compte. Devant un CAPTCHA, arrêtez-vous et dites-le.
- **Dites ce qui n'est pas vérifié.** Un verdict porte sur un échantillon, pas sur toutes les pages.

## Pour aller plus loin

| Besoin | Lire |
| --- | --- |
| Choisir les pages, les chemins, le plafond, la fréquence | [analyse-et-tri.md](references/analyse-et-tri.md) |
| Nettoyer le texte, écrire un scénario de clics | [nettoyage.md](references/nettoyage.md) |
| Comprendre une route ou un code d'erreur | [api.md](references/api.md) |
| Faire la même chose à l'écran | [Synchroniser un site web](https://app.mindsay.io/fr/docs/3169-synchroniser-un-site-web-source-externe) |
