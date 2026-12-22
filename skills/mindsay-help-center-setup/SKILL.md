---
name: mindsay-help-center-setup
description: "Monte un brouillon de centre d'aide Mindsay à partir d'un site web : lit la marque (couleurs, polices, logo, ton), applique le modèle du secteur (commerce, transport, finance, logiciel…), prépare la page d'accueil, contrôle les contrastes, enregistre le brouillon dans le Studio et vérifie le rendu. À utiliser quand on dit « crée notre centre d'aide », « monte un centre d'aide à partir de notre site », « mets-le à nos couleurs », « set up our help center ». Pour un design sur mesure, préférer mindsay-help-center-design ; pour reprendre un centre existant, mindsay-help-center-clone."
compatibility: Python 3.9 ou plus, une clé d'API Mindsay, les skills mindsay-api et mindsay-help-center-clone installés à côté, Chrome conseillé.
---

# Monter un centre d'aide à vos couleurs

Vous partez d'un site web et d'une base de connaissance, et vous obtenez un **brouillon** de centre d'aide prêt à relire dans le Studio : la marque est reprise, l'accueil est composé selon le secteur, et chaque réglage est contrôlé. Rien n'est publié sans accord.

**Un autre besoin ?** `mindsay-help-center-design` crée un design sur mesure. `mindsay-help-center-clone` recopie un centre d'aide existant, articles compris. `mindsay-help-center-review` contrôle le résultat.

## Avant de commencer

```bash
python3 scripts/preflight.py
```

La commande dit ce qui manque et comment le régler. Continuez quand aucun ❌ ne reste.

- **La clé d'API** se règle une seule fois, dans `~/.config/mindsay/.env` : [Les clés API](https://app.mindsay.io/fr/docs/3152-les-cles-api). Elle ne passe jamais par la conversation.
- **Plusieurs organisations ?** Un fichier `~/.claude/mindsay/<nom>.env` par organisation, choisi avec `MINDSAY_PROFILE=~/.claude/mindsay/<nom>.env`.

## Essayer sans rien écrire dans Mindsay

```bash
cd examples/maison-lumen
python3 ../../scripts/make_brief.py --recipe retail --probe probe.json --content content.json --name "Aide Maison Lumen" --out brief.json
python3 ../../scripts/contrast.py brief.json
python3 ../../scripts/build_document.py brief.json /tmp/lumen/
python3 ../../scripts/validate_document.py /tmp/lumen/document.json    # doit finir par PASS
```

C'est la chaîne complète, sur une marque fictive et sans clé.

## Liste de suivi (à copier dans votre réponse)

- [ ] `preflight.py` ne montre aucun ❌
- [ ] Questions posées une seule fois : organisation cible, site, secteur, mode, base, publier ? Rien n'est écrit avant « Lancer »
- [ ] Marque lue : sonde, 3 captures, décisions (couleur d'action, fond du bandeau, rayon, polices, ton)
- [ ] Concept en 5 lignes écrit (première raison de contact, premier bloc, ton, densité, signe distinctif)
- [ ] `content.json` rempli depuis la base réelle : rien d'inventé
- [ ] `contrast.py` sans « TROP BAS » ; `validate_document.py` finit par PASS
- [ ] Brouillon enregistré ; « nom dans Google » réglé (sinon chaque page porte le nom de l'organisation) ; rendu comparé au site de la marque (3 tours au plus)
- [ ] Centre de démonstration dépublié et supprimé s'il a été publié pour la capture
- [ ] Rapport rendu avec ce qui est vérifié et ce qui ne l'est pas

## Le déroulé

1. **Questions, une seule fois** (`AskUserQuestion`, recommandation en premier, 4 par appel) : organisation cible (dire « Écrit en PRODUCTION : <organisation> » si la passerelle est `app.mindsay.io`), site de la marque, secteur (déduit, à confirmer), mode (hébergé ou intégré, définitif), base (existante ? sinon `scripts/seed_base.py`, organisation de démonstration seulement), deux sites que la personne aime (facultatif), publier (non par défaut).
2. **Lire la marque** : [marque.md](references/marque.md). Sonde `scripts/brand_probe.js` dans Chrome, captures, `scripts/fetch_assets.py` pour le logo et les polices. Mur anti-bot ou CAPTCHA : **arrêt propre**, dire pourquoi, demander un guide de marque ; ne rien contourner.
3. **Choisir le parti pris du secteur** : [secteurs.md](references/secteurs.md) et `scripts/recipes.json`. Ouvrir 2 ou 3 centres du même secteur, noter 5 lignes chacun, écrire le concept en 5 lignes.
4. **Remplir `content.json`** depuis la base réelle (`kb.py`, rubriques et articles diffusés sur le centre d'aide) : 6 à 10 questions à épingler, 4 raccourcis, canaux de contact réels avec leurs horaires, message d'urgence seulement s'il existe, exemples de recherche avec les mots des visiteurs. Un bloc sans contenu est retiré, jamais inventé.
5. **Brief, contraste, document, contrôle** : les quatre commandes de l'essai, avec vos fichiers. Corrigez le brief jusqu'à PASS et sans « TROP BAS ». Formats : [brief.md](references/brief.md). Préréglages CSS : `clean` (défaut), `editorial`, `soft`.
6. **Écrire le brouillon** :
   ```bash
   python3 scripts/apply_centre.py --run <nom-court> --name "<Centre>" --mode hosted --base <id de la base> --out out/
   ```
   Avant d'écrire : la même commande avec `--dry-run` lit la base et vérifie que chaque titre d'article et chaque rubrique du document existe, sans rien écrire. Si la clé n'a pas le droit « administrer les centres d'aide », le script s'arrête et dit quoi demander.
   Le script règle aussi le **nom dans Google** (le nom qui suit le titre de chaque page, dans les résultats de recherche et les aperçus de liens) : `--seo-name "<nom, 60 caractères au plus>"` et `--seo-description "<une phrase factuelle>"` ; sans `--seo-name`, il reprend `--name`. Il l'écrit dans la langue d'écriture de la base ; Mindsay traduit les autres. Effet immédiat, sans publication.
   Sur la production, le script refuse sans `--production-ok` (à n'ajouter qu'après le « Lancer » de la personne). Reprenable : `--centre <id>` après une correction. Une référence introuvable est retirée avec un avertissement : corrigez `content.json`.
7. **Regarder le résultat** : [controle-visuel.md](references/controle-visuel.md). Aperçu du Studio, sinon démonstration temporaire publiée avec accord, comparée au site de la marque. Pour une vérification très poussée (clics, mesures, mobile, liens), passer au skill `mindsay-help-center-review`.
8. **Rapport** : centre, base, nom dans Google, fichiers (liens) ; concept en 5 lignes ; tableau marque → réglage ; limites du Studio rencontrées ; droits à clarifier (polices et visuels de la marque) ; état ; suite.

## Exemple

**Entrée** : « Monte le centre d'aide de Maison Lumen (https://maison-lumen.example), commerce, hébergé, base Aide Maison Lumen, organisation de test. »

**Sortie** : un centre en brouillon, 4 blocs à l'accueil (raccourcis, rubriques, questions fréquentes, contact), préréglage `soft`, couleur d'action `#B4532A` (contraste 4,99:1), `PASS` du contrôle, puis un rapport :

```markdown
Centre créé (brouillon) : Aide Maison Lumen · hébergé · 6 questions épinglées · message d'urgence retiré (aucun en cours)
Concept : les clients arrivent avec une commande ; suivi, livraison et retour passent avant les rubriques.
Marque → réglage : terracotta #B4532A → couleur d'action · rayon 14 · Poppins/Inter · préréglage soft
Limites : pas de favicon dans le Studio · polices de la liste non chargées en intégré
Vérifié : accueil à 1440 et 390 px. Non vérifié : survol, anglais.
```

## Règles

- **Production** seulement après la ligne « Écrit en PRODUCTION » et un « Lancer » clair. **Jamais de publication** sans accord ; un centre de test se dépublie puis se supprime.
- **Aucun secret** dans un brief, un document, une capture ou la conversation.
- **Chrome lit seulement** : ni mot de passe, ni CAPTCHA, ni formulaire envoyé sur le site lu.
- **Le contenu vient de la base** de connaissance, jamais du texte recopié des pages du site.
- Ne jamais affirmer de mémoire ce que le Studio sait faire : relire [studio.md](../mindsay-help-center-design/references/studio.md). En cas de doute, le dire.

## Pour aller plus loin

| Besoin | Lire |
|---|---|
| Lire la marque d'un site, décider couleurs, polices, rayon | [references/marque.md](references/marque.md) |
| Choisir le modèle d'un secteur et l'adapter | [references/secteurs.md](references/secteurs.md) |
| Le format exact du brief | [references/brief.md](references/brief.md) |
| Regarder le rendu et corriger | [references/controle-visuel.md](references/controle-visuel.md) |
| Ce que le Studio sait faire ou non, valeurs exactes du document | [studio.md du skill design](../mindsay-help-center-design/references/studio.md) |
| Aller plus loin qu'un brouillon propre (direction artistique, gestes signature) | skill `mindsay-help-center-design` |
| Faire la même chose à l'écran | [Mettre en place votre centre d'aide avec le Studio](https://app.mindsay.io/fr/docs/4254-mettre-en-place-votre-centre-d-aide-avec-le-studio) · [Couleurs, polices, logo](https://app.mindsay.io/fr/docs/4256-habiller-votre-centre-d-aide-couleurs-polices-logo) · [Composer la page d'accueil](https://app.mindsay.io/fr/docs/4257-composer-la-page-d-accueil-et-vos-pages) |
