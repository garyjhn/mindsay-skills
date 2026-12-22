# Phase 3 : lire l'ADN de l'entreprise

**Quand lire** : après l'entretien, avant de concevoir. Sert à transformer un site en une fiche de 10 lignes validée avec la personne.

L'ADN n'est pas « sa couleur ». C'est ce qui fait qu'on reconnaît l'entreprise sans voir son logo : la couleur d'action, la gravité de la typographie, le rayon des coins, la densité, le ton des phrases, le genre d'images. Un centre d'aide qui reprend cinq de ces signes est reconnaissable ; un qui n'en reprend qu'un seul est un gabarit.

## 1. Lire le site (Chrome, lecture seule)
Ouvrir **l'accueil, une page de service et un pied de page**. Ne rien envoyer (ni formulaire, ni mot de passe, ni CAPTCHA). Mur anti-robot : s'arrêter et le dire.

Relever avec une sonde dans la page (JavaScript d'inspection, jamais pour modifier) :
```js
const px = (e,p)=>getComputedStyle(e)[p];
const q = s=>document.querySelector(s);
({
  fond: px(document.body,'backgroundColor'), texte: px(document.body,'color'), police: px(document.body,'fontFamily'),
  h1: q('h1') && {police:px(q('h1'),'fontFamily'), taille:px(q('h1'),'fontSize'), poids:px(q('h1'),'fontWeight'), interlettre:px(q('h1'),'letterSpacing'), casse:px(q('h1'),'textTransform')},
  bouton: (b=>b&&{fond:px(b,'backgroundColor'), texte:px(b,'color'), rayon:px(b,'borderRadius'), ombre:px(b,'boxShadow')})(q('a[class*=btn],button[class*=btn],a[class*=button],button')),
  lien: q('a') && px(q('a'),'color'),
  carte: (c=>c&&{rayon:px(c,'borderRadius'), bordure:px(c,'border'), ombre:px(c,'boxShadow')})(q('[class*=card]')),
  degrades: [...document.querySelectorAll('*')].map(e=>px(e,'backgroundImage')).filter(v=>v.includes('gradient')).slice(0,5)
})
```
`/mindsay-help-center-setup` fournit une sonde plus complète (`scripts/brand_probe.js`) et `fetch_assets.py` pour récupérer le logo et les polices : à utiliser si tu gagnes du temps, pas obligatoire.

Prendre des **captures** (accueil, page de service, pied) pour les avoir sous les yeux pendant la conception. Récupérer le **logo** (SVG ou PNG fond transparent, vérifier s'il y a une version blanche) et noter la **police** exacte (les polices de la liste du Studio ne se chargent pas partout : voir `studio.md`).

## 2. La fiche ADN (10 lignes, à valider avec l'utilisateur)
1. Couleur d'action (hex) et sa version foncée pour les liens ; contraste sur blanc.
2. Couleur de fond du site (blanc, teinté, sombre ?) et teinte des surfaces.
3. Police des titres, police du texte, poids, casse (majuscules ? interlettrage ?).
4. Rayon des coins (0, 4, 8, 16, pilule) : le centre doit parler la même forme.
5. Ombres et bordures : plat, bordé, ou ombré.
6. Dégradés, motifs, formes que le site utilise déjà (c'est le matériau du « waouh »).
7. Imagerie : photos, illustrations, icônes (trait ou plein), 3D, rien.
8. Ton des phrases : tutoiement ou vouvoiement, direct ou chaleureux, humour ou sérieux.
9. Densité : aéré ou serré ; largeur de lecture.
10. Ce qui est **interdit** par la marque (couleurs, mots, usages du logo), si l'entreprise a une charte.

Montre la fiche et demande « c'est bien elle ? » avant de concevoir.

## 3. Reprendre un maximum, rester minimaliste
- **Reprendre** : la couleur d'action telle quelle, la police, le rayon, un motif ou dégradé déjà présent, le vocabulaire, les illustrations existantes.
- **Dériver** (jamais copier au hasard) : à partir de la teinte de marque, calculer une famille (fond nuit, teintes de surface, accents voisins de 25 à 50 degrés). Une seule famille de teinte donne un résultat dessiné ; trois teintes sans lien donnent un résultat décoré.
- **Retirer** ce qui ne sert pas la tâche du visiteur (trouver une réponse). Un bloc par intention : trouver, démarrer, parcourir, se tenir informé, demander de l'aide. Plus de 5 blocs à l'accueil = en retirer.
- **Budget de waouh** : au plus trois gestes signature (catalogue dans `design.md`). Chaque geste doit pouvoir se justifier par l'ADN (« le site utilise déjà un fond nuit avec dégradé, donc le bandeau aussi »).

## 4. Sans site à lire
Demander un guide de marque ou deux captures d'écrans de produit. À défaut, partir d'une direction (Clair éditorial est la plus sûre), le dire, et laisser la couleur d'action à confirmer. Ne jamais inventer une marque.

## 5. Droits
Les polices, logos et visuels d'une marque sont à leur titulaire : le centre les utilise avec l'accord de l'entreprise (c'est son centre). Le noter dans le rapport quand c'est un prospect ou une démonstration.
