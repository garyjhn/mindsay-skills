// Sondes de vérification d'une page de centre d'aide.
// À coller dans l'outil « JavaScript » d'un navigateur piloté (ou à lancer dans la console), sur la page ouverte.
// Elle ne modifie rien : elle mesure, puis rend UN petit JSON (texte) :
//   { page, viewport, mesures, constats: [ { id, gravite, titre, compte, exemples } ] }
// Les identifiants (MO-01, CO-01…) renvoient à references/grille.md.
// Option : définir avant l'appel  window.__SONDES = { focus: false }  pour sauter le parcours du focus clavier.
(() => {
  const opt = Object.assign({ focus: true, maxExemples: 5, maxFocus: 40 }, window.__SONDES || {});
  const constats = [];
  const add = (id, gravite, titre, liste) => {
    if (!liste || !liste.length) return;
    constats.push({ id, gravite, titre, compte: liste.length, exemples: liste.slice(0, opt.maxExemples) });
  };
  const cs = (e) => getComputedStyle(e);
  const visible = (e) => {
    const r = e.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) return false;
    const s = cs(e);
    return s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0;
  };
  const court = (t, n = 60) => (t || '').replace(/\s+/g, ' ').trim().slice(0, n);
  const decrire = (e) => {
    let s = e.tagName.toLowerCase();
    if (e.id) s += '#' + e.id;
    const c = [...e.classList].slice(0, 2).join('.');
    if (c) s += '.' + c;
    const t = court(e.textContent, 40);
    return t ? s + ' « ' + t + ' »' : s;
  };
  const tous = [...document.body.querySelectorAll('*')];

  // ---- couleurs (contraste réel) -------------------------------------------------
  const rgba = (c) => {
    const m = (c || '').match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  };
  const sur = (fg, bg) => ({ r: fg.r * fg.a + bg.r * (1 - fg.a), g: fg.g * fg.a + bg.g * (1 - fg.a), b: fg.b * fg.a + bg.b * (1 - fg.a), a: 1 });
  const lum = (c) => {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  // fond effectif : on remonte les parents ; une image ou un dégradé de fond rend la mesure impossible (null)
  const fond = (e) => {
    let acc = null;
    for (let n = e; n && n.nodeType === 1; n = n.parentElement) {
      const s = cs(n);
      if (s.backgroundImage && s.backgroundImage !== 'none') return null;
      const c = rgba(s.backgroundColor);
      if (c && c.a > 0) {
        acc = acc ? sur(acc, c) : c;
        if (c.a >= 1) return acc;
      }
    }
    return acc ? sur(acc, { r: 255, g: 255, b: 255, a: 1 }) : { r: 255, g: 255, b: 255, a: 1 };
  };
  const faibles = [], nonMesures = new Set();
  let textesMesures = 0;
  for (const e of tous) {
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'SVG'].includes(e.tagName.toUpperCase())) continue;
    const aTexte = [...e.childNodes].some((n) => n.nodeType === 3 && n.nodeValue.trim().length > 0);
    if (!aTexte || !visible(e)) continue;
    const s = cs(e);
    const fg = rgba(s.color);
    const bg = fond(e);
    if (!fg || !bg) { nonMesures.add(decrire(e).slice(0, 40)); continue; }
    const c = ratio(sur(fg, bg), bg);
    textesMesures++;
    const px = parseFloat(s.fontSize), gras = parseInt(s.fontWeight, 10) >= 700;
    const grand = px >= 24 || (px >= 18.66 && gras);
    const seuil = grand ? 3 : 4.5;
    if (c < seuil) faibles.push({ el: decrire(e), ratio: Math.round(c * 100) / 100, seuil, taille: px });
  }
  add('CO-01', 'important', 'Texte dont le contraste est sous le seuil (4,5:1, ou 3:1 pour un grand texte)', faibles.filter((f) => f.ratio >= 3));
  add('CO-01', 'bloquant', 'Texte presque illisible (contraste sous 3:1)', faibles.filter((f) => f.ratio < 3));

  // ---- mise en page ---------------------------------------------------------------
  const iw = document.documentElement.clientWidth;
  const debord = document.documentElement.scrollWidth - iw;
  if (debord > 1) {
    const fautifs = tous.filter((e) => visible(e) && e.getBoundingClientRect().right > iw + 1 && cs(e).position !== 'fixed')
      .map((e) => decrire(e) + ' → ' + Math.round(e.getBoundingClientRect().right) + ' px');
    constats.push({ id: 'MO-01', gravite: 'bloquant', titre: 'Défilement horizontal : la page est ' + Math.round(debord) + ' px plus large que l\'écran', compte: fautifs.length, exemples: fautifs.slice(0, opt.maxExemples) });
  }

  // ---- typographie ------------------------------------------------------------------
  const coupes = tous.filter((e) => visible(e)).map((e) => {
    const s = cs(e);
    const ell = s.textOverflow === 'ellipsis' && e.scrollWidth > e.clientWidth + 1;
    const clamp = (s.webkitLineClamp && s.webkitLineClamp !== 'none') && e.scrollHeight > e.clientHeight + 1;
    return { e, ell, clamp };
  });
  // une ligne coupée par « … » perd de l'information (important) ; un résumé volontairement limité à N lignes se vérifie à l'œil (détail)
  add('TY-03', 'important', 'Texte coupé par « … » : l\'information est perdue', coupes.filter((x) => x.ell && !x.clamp).map((x) => decrire(x.e)));
  add('TY-03', 'detail', 'Texte volontairement limité à quelques lignes (à relire : l\'essentiel reste-t-il lisible ?)', coupes.filter((x) => x.clamp).map((x) => decrire(x.e)));
  const majusc = tous.filter((e) => {
    if (!visible(e) || ![...e.childNodes].some((n) => n.nodeType === 3 && n.nodeValue.trim())) return false;
    const s = cs(e), px = parseFloat(s.fontSize), ls = parseFloat(s.letterSpacing);
    return s.textTransform === 'uppercase' && !isNaN(ls) && ls / px >= 0.08;
  }).map((e) => decrire(e));
  add('TY-02', 'detail', 'Majuscules espacées (plus dur à lire que du texte normal)', majusc);

  const petits = tous.filter((e) => visible(e) && [...e.childNodes].some((n) => n.nodeType === 3 && n.nodeValue.trim().length > 3) && parseFloat(cs(e).fontSize) < 14 && parseFloat(cs(e).fontSize) > 0)
    .map((e) => decrire(e) + ' (' + cs(e).fontSize + ')');
  add('TY-01', 'detail', 'Texte plus petit que 14 px', petits);

  // texte d'exemple (placeholder) d'un champ : trop long pour la largeur du champ, il est coupé sans « … »
  const placeholdersCoupes = [...document.querySelectorAll('input[placeholder],textarea[placeholder]')].filter(visible).filter((i) => {
    const s = cs(i), cv = document.createElement('canvas').getContext('2d');
    cv.font = s.fontStyle + ' ' + s.fontWeight + ' ' + s.fontSize + ' ' + s.fontFamily;
    const dispo = i.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight);
    return cv.measureText(i.placeholder).width > dispo + 1;
  }).map((i) => '« ' + court(i.placeholder, 60) + ' » dans un champ de ' + Math.round(i.clientWidth) + ' px');
  add('RE-06', 'important', 'Texte d\'exemple du champ coupé (le visiteur ne lit pas la fin)', placeholdersCoupes);
  const policesKo = [];
  try { document.fonts.forEach((f) => { if (f.status === 'error') policesKo.push(f.family.replace(/["']/g, '')); }); } catch (e) {}
  // une police déclarée mais jamais demandée reste « unloaded » : on force le chargement de celles qui sont utilisées
  try { document.fonts.forEach((f) => { if (f.status === 'unloaded') f.load().catch(() => {}); }); } catch (e) {}
  add('TY-04', 'important', 'Police de la marque déclarée mais non chargée (le navigateur en utilise une autre)', [...new Set(policesKo)]);

  // ---- images -----------------------------------------------------------------------
  const imgs = [...document.images].filter((i) => visible(i) || i.complete);
  add('CT-04', 'bloquant', 'Image cassée (le fichier ne se charge pas)', imgs.filter((i) => i.complete && i.naturalWidth === 0 && i.currentSrc).map((i) => court(i.currentSrc, 80)));
  add('CT-03', 'important', 'Image sans texte alternatif (attribut alt absent)', imgs.filter((i) => !i.hasAttribute('alt')).map((i) => court(i.currentSrc || i.src, 80)));

  // ---- liens ------------------------------------------------------------------------
  const liens = [...document.querySelectorAll('a')].filter(visible);
  const nom = (a) => (a.getAttribute('aria-label') || a.textContent || a.getAttribute('title') || (a.querySelector('img[alt]') || {}).alt || '').trim();
  add('NA-01', 'important', 'Lien sans nom (rien à lire ni à annoncer)', liens.filter((a) => !nom(a) && !a.querySelector('svg[aria-label],img[alt]:not([alt=""])')).map(decrire));
  add('NA-02', 'important', 'Lien qui ne mène nulle part (pas d\'adresse, « # » ou javascript:)', liens.filter((a) => {
    const h = a.getAttribute('href');
    return h === null || h.trim() === '' || h.trim() === '#' || /^javascript:/i.test(h.trim());
  }).map(decrire));
  const memeSite = (a) => { try { const u = new URL(a.href, location.href); return location.protocol === 'file:' ? u.protocol === 'file:' : u.origin === location.origin; } catch (e) { return false; } };
  add('NA-03', 'important', 'Lien vers une page du même site qui s\'ouvre dans un nouvel onglet', liens.filter((a) => a.target === '_blank' && memeSite(a) && a.getAttribute('href') && a.getAttribute('href') !== '#').map(decrire));
  // adresse interne écrite « en dur » avec un identifiant d'article ou de rubrique : elle casse dès que le centre change d'adresse
  if (location.protocol !== 'file:') {
    add('NA-04', 'detail', 'Lien interne écrit en dur avec un identifiant (préférer le lien interne du centre)', liens.filter((a) => memeSite(a) && /\/(article|section)-[0-9a-f]{8}-[0-9a-f]{4}-/i.test(a.getAttribute('href') || '') && /^https?:\/\//i.test(a.getAttribute('href') || '')).map((a) => court(a.href, 90)));
  }

  // ---- titres, langue, métadonnées ---------------------------------------------------
  const titres = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(visible);
  const problemesTitres = [];
  const h1 = titres.filter((h) => h.tagName === 'H1');
  if (h1.length !== 1) problemesTitres.push(h1.length + ' titre(s) de niveau 1 (il en faut un seul)');
  let prec = 0;
  for (const h of titres) {
    const n = +h.tagName[1];
    if (prec && n > prec + 1) problemesTitres.push('saut de niveau : h' + prec + ' puis h' + n + ' « ' + court(h.textContent, 40) + ' »');
    prec = n;
  }
  add('AC-03', 'important', 'Hiérarchie des titres incorrecte', problemesTitres);
  if (!document.documentElement.getAttribute('lang')) constats.push({ id: 'AC-01', gravite: 'important', titre: 'Attribut lang absent sur la page (lecteurs d\'écran, traduction, césure)', compte: 1, exemples: [] });
  const titre = (document.title || '').trim();
  if (!titre) constats.push({ id: 'SE-01', gravite: 'important', titre: 'Titre de la page vide (onglet, Google, partage)', compte: 1, exemples: [] });
  else if (titre.length > 70) constats.push({ id: 'SE-01', gravite: 'detail', titre: 'Titre de la page trop long (' + titre.length + ' caractères, 60 conseillés)', compte: 1, exemples: [court(titre, 90)] });
  const meta = (sel) => { const m = document.querySelector(sel); return m ? (m.getAttribute('content') || '').trim() : ''; };
  const siteName = meta('meta[property="og:site_name"]');
  const nomTitre = (titre.split(/ [·|\u2013\u2014-] /).slice(1).pop() || '').trim();
  if (!siteName && !nomTitre) constats.push({ id: 'SE-02', gravite: 'important', titre: 'Nom du site absent (og:site_name) et absent du titre : Google et les réseaux affichent un nom par défaut', compte: 1, exemples: [] });
  else if (!siteName) constats.push({ id: 'SE-02', gravite: 'detail', titre: 'og:site_name absent (le titre porte le nom : « ' + court(nomTitre, 40) + ' ») : les aperçus de liens peuvent afficher l\'adresse au lieu du nom', compte: 1, exemples: [] });
  if (!meta('meta[name="description"]')) constats.push({ id: 'SE-03', gravite: 'detail', titre: 'Description de la page absente', compte: 1, exemples: [] });
  if (!document.querySelector('meta[name="viewport"]')) constats.push({ id: 'MO-02', gravite: 'important', titre: 'Balise viewport absente : le téléphone affiche la page en version bureau réduite', compte: 1, exemples: [] });

  // ---- zones cliquables ----------------------------------------------------------------
  const mobile = iw <= 600;
  const cibles = [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[tabindex="0"]')].filter(visible).filter((e) => {
    if (e.tagName === 'A' && cs(e).display === 'inline' && e.parentElement && [...e.parentElement.childNodes].some((n) => n.nodeType === 3 && n.nodeValue.trim())) return false; // lien dans une phrase : exception
    return true;
  });
  const mesure = (e) => { const r = e.getBoundingClientRect(); return Math.round(Math.min(r.width, r.height)); };
  const sansNom = (e) => e.tagName === 'A' && !nom(e);
  add('AC-02', 'important', 'Zone cliquable minuscule (moins de 16 px)', cibles.filter((e) => mesure(e) < 16 && !sansNom(e)).map((e) => decrire(e) + ' ' + mesure(e) + ' px'));
  add('AC-02', 'detail', 'Zone cliquable un peu sous le minimum de 24 px (entre 16 et 23 px)', cibles.filter((e) => mesure(e) >= 16 && mesure(e) < 24 && !sansNom(e)).map((e) => decrire(e) + ' ' + mesure(e) + ' px'));
  if (mobile) add('MO-03', 'detail', 'Zone cliquable sous 44 px sur téléphone (cible confortable)', cibles.filter((e) => mesure(e) >= 24 && mesure(e) < 44).map((e) => decrire(e) + ' ' + mesure(e) + ' px'));

  // ---- barres collées en haut qui se recouvrent -------------------------------------------
  // On défile vraiment de 600 px (puis on revient) et on mesure les rectangles réels : un « sticky » bloqué par son parent ne compte pas.
  const collees = tous.filter((e) => ['sticky', 'fixed'].includes(cs(e).position) && visible(e) && cs(e).pointerEvents !== 'none').filter((e) => {
    const r = e.getBoundingClientRect();
    return r.height > 0 && r.height < innerHeight * 0.4 && r.width > iw * 0.5;
  });
  const recouvre = [];
  if (collees.length > 1) {
    const y0 = window.scrollY, cible = Math.min(600, Math.max(0, document.documentElement.scrollHeight - innerHeight));
    window.scrollTo(0, cible);
    const reels = collees.map((e) => ({ e, r: e.getBoundingClientRect() })).filter((x) => x.r.top < 200 && x.r.bottom > 0);
    for (let i = 0; i < reels.length; i++) for (let j = i + 1; j < reels.length; j++) {
      const a = reels[i], b = reels[j];
      if (a.e.contains(b.e) || b.e.contains(a.e)) continue;
      const chevauche = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
      if (chevauche > 2) recouvre.push(decrire(a.e) + ' et ' + decrire(b.e) + ' se recouvrent de ' + Math.round(chevauche) + ' px après un défilement de ' + Math.round(cible) + ' px');
    }
    window.scrollTo(0, y0);
  }
  add('FB-02', 'important', 'Deux barres collées en haut se recouvrent quand on défile', recouvre);

  // ---- focus clavier visible ---------------------------------------------------------------
  // Un focus donné par script n'active pas toujours l'anneau du navigateur (:focus-visible). Deux méthodes :
  //  1) si :focus-visible s'applique, on compare l'apparence avant / après ;
  //  2) sinon on lit les règles CSS : un « outline: none » sans autre signe (ombre, bordure, fond) sur un élément focalisable est fautif.
  let focusMesures = 0, focusLus = 0;
  if (opt.focus) {
    const regles = [];
    const parcourir = (liste) => { for (const r of liste) { if (r.cssRules && r.type !== 1) parcourir(r.cssRules); else if (r.type === 1) regles.push(r); } };
    for (const f of document.styleSheets) { try { parcourir(f.cssRules); } catch (x) {} }
    const aucun = (st) => st.outlineStyle === 'none' || /^(none|0|0px)$/i.test((st.outline || '').trim().split(' ')[0] || '') || (st.outlineWidth === '0px');
    const autreSigne = (st) => !!(st.boxShadow && st.boxShadow !== 'none') || (st.borderColor && st.borderColor !== '') || (st.backgroundColor && st.backgroundColor !== '') || (st.textDecoration && st.textDecoration !== '') || (st.textDecorationLine && st.textDecorationLine !== '');
    const supprime = (e) => {
      let coupe = false, remplace = false;
      for (const r of regles) {
        const sel = r.selectorText || '';
        const avecFocus = /:focus/.test(sel);
        const base = sel.split(',').map((x) => x.replace(/:focus(-visible|-within)?/g, '').trim()).filter(Boolean);
        let touche = false;
        for (const b of base) { try { if (e.matches(b)) touche = true; } catch (x) {} }
        if (!touche) continue;
        const st = r.style;
        if (aucun(st) && st.length) coupe = true;
        if (avecFocus && !aucun(st) && (st.outlineStyle && st.outlineStyle !== 'none' || autreSigne(st))) remplace = true;
      }
      return coupe && !remplace;
    };
    const cands = [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary,[tabindex="0"]')].filter(visible).slice(0, opt.maxFocus);
    const sig = (e) => { const s = cs(e); return [s.outlineStyle, s.outlineWidth, s.outlineColor, s.boxShadow, s.borderColor, s.backgroundColor, s.textDecorationLine, s.color].join('|'); };
    const invisibles = [], aConfirmer = [];
    const actif = document.activeElement;
    const famille = (e) => { const l = [e]; for (let n = e.parentElement, k = 0; n && k < 3; n = n.parentElement, k++) l.push(n); return l; };
    for (const e of cands) {
      const avant = sig(e), fam = famille(e), avantFam = fam.map(sig);
      try { e.focus({ preventScroll: true }); } catch (x) { continue; }
      let mesure = false;
      try { mesure = e.matches(':focus-visible'); } catch (x) {}
      const s = cs(e);
      if (mesure) {
        focusMesures++;
        const contour = s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0;
        if (!contour && sig(e) === avant) invisibles.push(decrire(e));
      } else {
        focusLus++;
        const changeAilleurs = fam.some((n, i) => sig(n) !== avantFam[i]);
        if (!changeAilleurs && supprime(e)) aConfirmer.push(decrire(e));
      }
      e.blur();
    }
    if (actif && actif.focus) try { actif.focus({ preventScroll: true }); } catch (x) {}
    add('ET-02', 'important', 'Élément sans signe visible quand il reçoit le focus clavier (mesuré avec :focus-visible)', invisibles);
    add('ET-02', 'detail', 'Focus clavier peut-être invisible (lu dans le CSS, à confirmer en appuyant vraiment sur Tab)', aConfirmer);
  }

  const mesures = {
    titrePage: court(titre, 90), siteName: siteName || null, nomDansLeTitre: nomTitre || null, lang: document.documentElement.getAttribute('lang') || null,
    textesMesures, textesNonMesures: [...nonMesures].slice(0, 5), liens: liens.length, images: imgs.length, titres: titres.length,
    focusMesures: focusMesures, focusLuDansLeCss: focusLus,
  };
  const res = {
    page: location.href.replace(/[?#].*$/, ''),
    viewport: iw + 'x' + innerHeight,
    mesures,
    constats,
    note: 'Mesures automatiques seulement : le survol, le rendu réel des polices, la beauté, et ce que la sonde ne voit pas (fond en image) se jugent à l\'œil, voir references/grille.md.',
  };
  return JSON.stringify(res);
})();
