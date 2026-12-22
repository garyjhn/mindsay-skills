---
name: mindsay-help-center-design
description: "Conçoit et code le design d'un centre d'aide Mindsay, hébergé ou intégré : entretien, lecture de la marque, direction artistique, trois gestes signature au plus, réglages du Studio, CSS, pages de parcours, traductions et vérification du rendu réel. À utiliser quand on dit « fais un beau centre d'aide », « refais le design de notre centre d'aide », « il ressemble à tous les autres », « ajoute une page de parcours », « design a help center ». Pour un brouillon rapide aux couleurs d'un site, préférer mindsay-help-center-setup."
compatibility: Python 3.9 ou plus et le skill mindsay-api installé à côté. Pour écrire dans Mindsay, une clé d'API et le skill mindsay-help-center-clone. Chrome conseillé.
---

# Concevoir un centre d'aide qui se remarque

Vous obtenez un brouillon de centre d'aide qui ressemble à l'entreprise et se lit vite. L'effet vient de **trois gestes signature au plus**, bien exécutés, sur un fond sobre. Rien n'est publié sans accord.

**Un autre besoin ?** `mindsay-help-center-setup` monte un brouillon rapide depuis un site. `mindsay-help-center-clone` recopie un centre existant. `mindsay-help-center-review` contrôle le résultat.

## Avant de commencer

```bash
python3 scripts/preflight.py             # concevoir et essayer, sans clé
python3 scripts/preflight.py --ecriture  # écrire dans Mindsay
```

La commande dit ce qui manque et comment le régler. La clé d'API se règle une seule fois, dans `~/.config/mindsay/.env` ([Les clés API](https://app.mindsay.io/fr/docs/3152-les-cles-api)), jamais dans la conversation. Les chemins ci-dessous partent du dossier de ce skill.

## Essayer sans rien écrire dans Mindsay

```bash
python3 scripts/contraste.py examples/maison-lumen/nuit/palette.json                  # contrastes : PASS ou la correction à faire
python3 scripts/controler_document.py examples/maison-lumen/nuit/document.json --css examples/maison-lumen/nuit/style.css
python3 examples/maison-lumen/exemple-ecrire-brouillon.py --direction nuit            # assemble, contrôle, écrit sortie-maison-lumen/ en local, n'envoie rien
```

L'exemple générique est la marque fictive « Maison Lumen », menée jusqu'au bout dans **deux directions** : `nuit` (fond sombre, lumière chaude, dégradés) et `clair` (fond teinté, trame de points, aplats). Mêmes composants, deux feuilles de style. À lire pour voir ce qui change d'une direction à l'autre, **pas à copier**.

## Les mots du métier

- **Studio** : l'écran de Mindsay où l'on règle un centre d'aide. **Brouillon** : la version de travail, invisible des visiteurs ; **publier** la met en ligne.
- **Hébergé** : un site d'aide complet à une adresse Mindsay. **Intégré** : une zone d'aide posée dans une page de votre propre site.
- **ADN de marque** : ce qui fait reconnaître l'entreprise sans son logo (couleur d'action, polices, formes, ton).
- **Geste signature** : un effet de design qui répond à une question du visiteur (où chercher ? où cliquer ? dans quel ordre ?). Trois au plus.
- **Page de parcours** : une page qui guide vers un but (« Passer ma première commande ») avec des étapes numérotées.
- **Contrat** : la liste exacte de ce que le Studio accepte, fournie avec `mindsay-api`. **Nom public** : un nom de classe CSS que le Studio promet de garder (`.mindsay-…`).

## Liste de suivi (à copier dans votre réponse)

```
- [ ] 0. preflight.py passe (ou la commande du manque est donnée)
- [ ] 1. Entretien : hébergé ou intégré, organisation + environnement, base, langues, adresse, nom dans Google, canaux réels. Résumé en 8 lignes, « Lancer »
- [ ] 2. Contrat relu (studio.md) ; marque lue (adn.md) ; fiche de 10 lignes validée
- [ ] 3. Concept en 5 lignes, 3 gestes signature au plus, chacun lié à une question du visiteur
- [ ] 4. Palette : scripts/contraste.py → PASS
- [ ] 5. Document + CSS : controler_document.py et preparer_css.py → PASS ; écrit en BROUILLON
- [ ] 6. Nom dans Google réglé (PATCH …/seo) avant de montrer
- [ ] 7. Rendu regardé (bureau, 1700 px, mobile, anglais) ; 3 tours de correction au plus
- [ ] 8. Dernière vérification (verifier.md §7) après la dernière publication, s'il y en a une
- [ ] 9. Rapport : fait / vérifié / non vérifié / limites du Studio / droits des visuels
```

## Les 7 phases

| # | Phase | Ce qu'on fait | Quand lire |
|---|---|---|---|
| 1 | Entretien | Deux tours de questions (cadrage, puis direction). Résumer, attendre « Lancer » | [entretien.md](references/entretien.md) |
| 2 | S'informer | Contrat, noms publics, centre en ligne ou exemple | [studio.md](references/studio.md) |
| 3 | Lire l'ADN | Couleurs, polices, formes, ton, motifs, imagerie du site | [adn.md](references/adn.md) |
| 4 | Concevoir | Concept, gestes signature, plan de l'accueil, pages intérieures, parcours | [design.md](references/design.md), [inspirations.md](references/inspirations.md) |
| 5 | Coder | Document, CSS, fichiers, pages, traductions, nom dans Google | [coder.md](references/coder.md) |
| 6 | Vérifier | Le vrai rendu, comme un visiteur pressé et un directeur artistique | [verifier.md](references/verifier.md) |
| 7 | Rapporter | Une ligne par fait ; dire ce qui est vérifié et ce qui ne l'est pas | ci-dessous |

Avant d'écrire du CSS ou un appel d'API : [pieges.md](references/pieges.md) (ce qu'on voit, la cause, le remède).

## Exemple

**Entrée** : « Fais un beau centre d'aide pour https://maison-lumen.example, hébergé, en français et en anglais. »
**Sortie** (extrait du rapport) :
- Centre hébergé, brouillon enregistré, **non publié** ; organisation et environnement dits.
- Direction : clair éditorial chaud (le site a déjà un fond crème et du terracotta). Gestes : bandeau de marque, tuiles « Je veux… », parcours numéroté ; deux pages de parcours créées.
- Contrastes : 7 paires, PASS (la couleur d'action `#B4532A` donne 4,99:1 sur blanc).
- Nom dans Google réglé ; vérifié à 1440, 1700 et 390 px, en français et en anglais ; survol à la souris non vérifié.
- Limites du Studio : pas de bascule sombre, polices de la liste absentes du mode intégré. Droits : polices et visuels à confirmer avec la marque.

## Règles de sécurité

1. **Poser les questions avant d'écrire.** Rien n'est écrit chez Mindsay avant un « Lancer » clair. Toujours demander hébergé ou intégré (définitif).
2. **Le contenu vient de la base.** Jamais d'article, de chiffre ou de canal de contact inventé. Un bloc sans contenu est retiré.
3. **Brouillon par défaut.** Publier seulement sur accord, jamais sur un centre en service pour « tester » : dupliquer le centre, publier la copie, la supprimer (`coder.md` §7bis).
4. **Dire où l'on écrit.** Une passerelle `app.mindsay.io` = production : annoncer « Écrit en PRODUCTION : organisation » avant d'écrire.
5. **Ne rien affirmer sur le Studio de mémoire** : relire `studio.md` et le contrat.
6. **Nom dans Google** : vide, le centre prend le nom de l'organisation. Toujours le régler avant de montrer.
7. **Lisible d'abord** : contraste texte ≥ 4,5:1, mouvement réduit respecté, mobile vérifié. Droits des polices et visuels : à dire dans le rapport.
8. **Site bloqué** (mur anti-robot, CAPTCHA) : s'arrêter, le dire, demander un guide de marque ou deux captures. Jamais contourner.

## Pour aller plus loin

| Besoin | Lire |
|---|---|
| Les questions à poser, hébergé ou intégré | [entretien.md](references/entretien.md) |
| Lire une marque et remplir la fiche ADN | [adn.md](references/adn.md) |
| Ce que le Studio sait faire, les formes du document, où le vérifier | [studio.md](references/studio.md) |
| Beau = quoi ? gestes signature (quand les utiliser, quand les éviter), directions, palette, parcours | [design.md](references/design.md) |
| S'inspirer de centres d'aide réussis (14 principes) | [inspirations.md](references/inspirations.md) |
| Créer le centre, écrire le brouillon, CSS, fichiers, traductions | [coder.md](references/coder.md) |
| Vérifier le rendu, dernière vérification | [verifier.md](references/verifier.md) ; pour un contrôle poussé et indépendant : skill `mindsay-help-center-review` |
| Un résultat surprenant | [pieges.md](references/pieges.md) |
| Faire la même chose à l'écran | [Habiller votre centre d'aide](https://app.mindsay.io/fr/docs/4256-habiller-votre-centre-d-aide-couleurs-polices-logo) · [CSS et HTML](https://app.mindsay.io/fr/docs/4262-personnaliser-avec-du-css-et-du-html) · [Publier et restaurer une version](https://app.mindsay.io/fr/docs/4261-publier-depublier-et-restaurer-une-version) |
