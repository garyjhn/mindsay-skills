---
name: mindsay-help-center-review
description: "Contrôle un centre d'aide Mindsay comme un visiteur très exigeant : l'ouvre dans un navigateur, clique, cherche, passe en téléphone et au clavier, mesure contrastes, débordements et liens morts, puis rend un rapport noté sur 10 avec preuves et corrections. Peut comparer à une maquette ou à un autre centre. À utiliser quand on dit « vérifie le centre d'aide », « sois pointilleux », « est-ce que c'est propre ? », « teste-le comme un utilisateur », « audit our help center », ou avant une mise en ligne. Ne modifie rien."
compatibility: Un outil de navigateur (Claude in Chrome ou équivalent) et Python 3.9 ou plus. Aucune clé d'API.
---

# Contrôler un centre d'aide

Vous obtenez un rapport clair avant de montrer le centre : ce qui bloque, ce qui se voit, ce qui peut attendre, avec une preuve et une correction pour chaque point. Le skill **mesure** ce qui se mesure (sondes) et **regarde** le reste (grille). Il ne modifie rien.

**Pour corriger ensuite** : `mindsay-help-center-design` pour l'apparence, `mindsay-help-center-setup` pour les réglages.

## Avant de commencer

```bash
python3 scripts/preflight.py
```

Il vérifie Python, la présence des scripts, Chrome et Node (conseils). Il ne peut pas voir vos outils de navigateur : assurez-vous d'en avoir un dans la session (Claude in Chrome, `chrome-devtools` ou le navigateur intégré). Sans navigateur, seul le contrôle des liens est possible : dites-le.

## Premier essai en 5 minutes (rien n'est touché)

```bash
python3 -m http.server 8765 --bind 127.0.0.1 &        # sert le dossier du skill, en local seulement
```

Ouvrez `http://127.0.0.1:8765/examples/page-avec-defauts.html` dans le navigateur, fixez la fenêtre à 1280 × 800, collez le contenu de `scripts/sondes.js` dans l'outil JavaScript du navigateur : il rend un texte JSON. Enregistrez-le (`sondes.json`), puis :

```bash
python3 scripts/rapport.py sondes.json --nom "Page d'essai" --out rapport.md
```

Le rapport doit nommer une quinzaine de défauts, dont des bloquants (page trop large, image cassée, texte illisible). La liste attendue est dans `examples/defauts-attendus.json`. Faites la même chose avec `page-propre.html` : aucun défaut.

## Liste de suivi (à copier dans votre réponse)

- [ ] Accès : le centre s'ouvre sans connexion ni vérification anti-robot (sinon, arrêt et question)
- [ ] Pages choisies : accueil, une page de parcours ou de rubrique, un article long, la recherche, le pied de page
- [ ] Largeurs : 1440 px, 390 px (téléphone), 1700 px
- [ ] Sondes passées sur chaque page et chaque largeur
- [ ] Parcours réel : chaque tuile cliquée, 3 recherches, Tab ×10, défilement de 5 crans, retour arrière
- [ ] Liens vérifiés par `controle_liens.py` (1 requête par seconde)
- [ ] Console et réseau relus sans erreur
- [ ] Comparaison faite si une référence est donnée
- [ ] Rapport rendu avec note, preuves, corrections et « Non vérifié »

## Le déroulé

1. **Cadrer** : adresse du centre, pages à voir, langues, référence éventuelle (maquette, capture, centre à égaler). Un centre en brouillon se voit dans l'aperçu du Studio ; sinon il faut une adresse publique.
2. **Ouvrir, fixer la fenêtre** à une taille connue, **attendre 2,5 secondes** (les animations d'entrée faussent les premières mesures). Noter la largeur avec chaque mesure.
3. **Mesurer** : copiez le contenu de `scripts/sondes.min.js` (la sonde, version compacte) dans l'outil JavaScript du navigateur : elle se range dans la page sous le nom `__sonde`, puis `JSON.parse(__sonde())` rend les mesures. Rappelez `__sonde()` après un changement de taille ou un défilement, sans rien recoller ; un rechargement complet de la page l'efface. Le texte doit être collé tel quel : beaucoup de sites interdisent `eval`. Contrôles « Sonde » de [grille.md](references/grille.md) : contrastes, débordements, tailles, liens, titres, nom dans Google, focus clavier.
4. **Regarder et cliquer** : les contrôles « à l'œil » de la grille, dans cet ordre : premier regard, texte, espaces, états, navigation, recherche, pages intérieures, mobile, langues. Un mot coupé, un bord mal aligné ou une ombre en trop comptent.
5. **Vérifier les liens** : récupérer les adresses de la page (`JSON.stringify([...new Set([...document.querySelectorAll('a[href]')].map(a => a.href).filter(h => /^https?:/.test(h)))])`), les mettre une par ligne dans un fichier, puis `python3 scripts/controle_liens.py liens.txt`.
6. **Comparer** si on a une référence : [comparer.md](references/comparer.md).
7. **Rendre compte** : `scripts/rapport.py` avec les JSON des sondes, des liens et vos constats à la main ([rapport.md](references/rapport.md)).
8. **Boucler** si on vous demande de corriger : corriger, attendre 60 secondes ou recharger sans cache, refaire les mêmes mesures. Trois tours au plus.

## Exemple

**Entrée** : « Vérifie le centre d'aide https://aide.exemple.org avant que je le montre. Sois très pointilleux. »

**Sortie** (extrait) :

```markdown
Note : 6 / 10 (plafonnée par le bloquant) : 1 bloquant, 3 importants, 4 détails. Tour 1 sur 3.
Bloquants : [NA-07] la tuile « Retours » mène à « Livraison » (cliquée, titre d'arrivée relevé).
Importants : [TY-05] titre du bandeau coupé au trait d'union à 390 px · [CO-01] gris des dates : 3,4:1 · [ET-02] boutons sans focus visible.
Non vérifié : survol à la souris, version anglaise, mode intégré.
```

## Règles

- **Lecture seule.** Ne remplissez ni ne validez aucun formulaire, chat, avis ou bouton « envoyer » d'un centre qui n'est pas à vous : cela crée de vrais messages.
- **Doucement.** Jamais plus d'une requête par seconde sur un centre public : au-delà, des lectures peuvent être refusées. Une page ouverte compte pour 10 à 30 requêtes : ne lancez pas le contrôle des liens pendant que vous parcourez des pages.
- **Arrêt propre** devant un CAPTCHA, une demande de connexion ou un accès refusé : le dire, ne rien contourner, ne saisir aucun mot de passe.
- **Honnêteté.** Une mesure sans preuve n'est pas un constat ; ce qui n'a pas été regardé s'écrit dans « Non vérifié ». Ne jamais écrire « parfait » sans cette section.
- **Pas d'invention** : un défaut n'existe que s'il est mesuré ou vu.

## Pour aller plus loin

| Besoin | Lire |
|---|---|
| Les contrôles, comment les tester, les seuils, la gravité | [references/grille.md](references/grille.md) |
| Comparer à une maquette, une capture ou un autre centre | [references/comparer.md](references/comparer.md) |
| Le format du rapport, la note, la boucle de correction | [references/rapport.md](references/rapport.md) |
| Un résultat qui paraît faux, un outil qui se fige, une page protégée | [references/pieges.md](references/pieges.md) |
| Corriger soi-même dans le Studio | [Dépannage du centre d'aide](https://app.mindsay.io/fr/docs/4265-depannage-du-centre-d-aide) · [Régler les pages](https://app.mindsay.io/fr/docs/4259-regler-les-pages-de-section-d-article-et-de-recherche) |
