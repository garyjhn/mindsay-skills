# Le brief : l'entrée du générateur

> **Quand lire** : à l'étape 5, pour écrire ou corriger un brief à la main, ou comprendre ce que `make_brief.py` fabrique.

`make_brief.py` le fabrique (modèle de secteur + sonde + contenu) ; `build_document.py` le lit. On peut aussi l'écrire à la main. Exemple complet : `examples/maison-lumen/`.

```jsonc
{
  "name": "Aide Transport",            // nom du centre (équipe seulement)
  "mode": "hosted",                    // hosted | embedded
  "css_preset": "clean",               // clean | editorial | soft  (scripts/css/)
  "titleCase": "none",                 // none | uppercase
  "brand": {
    "primary": "#D50057", "accent": "#D50057", "bg": "#FFFFFF", "text": "#212529",
    "textSecondary": "#475569", "textMuted": "#6B7280", "border": "#E2E8F0",
    "heroBg": "#0E384D", "heroText": "#FFFFFF", "radius": 10, "cardStyle": "card",   // card | floating
    "fonts": { "heading": {"stem": "gotham-bold", "name": "Gotham Rounded"},          // fichier WOFF2 déclaré dans assets
               "body":    {"family": "Inter"} },                                       // ou un nom de la liste
    "extraFonts": []                                                                    // 4 fichiers au plus en tout
  },
  "assets": [ {"stem": "logo", "path": "assets/logo.png", "kind": "image", "name": "Logo"},
              {"stem": "gotham-bold", "path": "assets/gotham-bold.woff2", "kind": "font", "name": "Gotham"} ],
  "hero": { "title": "Comment pouvons-nous vous aider ?", "subtitle": "…", "align": "left", "minHeight": 240,
            "textSize": "LG", "bg": "color",                 // color | image (+ "image": "<stem>") | none
            "search": { "placeholder": "…", "examples": ["…"], "radius": 12 } },        // "search": false = sans recherche
  "home": [ { "kind": "message", "name": "Info trafic", "level": "urgent", "text": "…" },
            { "kind": "links", "name": "Je cherche", "display": "tiles", "columns": 4,
              "items": [ {"title": "Modifier mon billet", "article": "Titre exact de l'article"},
                         {"title": "Retards", "section": "Nom exact de la section"},
                         {"title": "Réserver", "url": "https://…"}, {"title": "Accueil", "page": "home"} ] },
            { "kind": "articles", "name": "FAQ", "title": "Questions fréquentes", "mode": "manual", "style": "faq", "pins": ["Titre exact", "…"] },
            { "kind": "articles", "name": "Plus lus", "mode": "auto", "sort": "popular", "count": 6, "style": "list" },
            { "kind": "sections", "name": "Rubriques", "style": "classic", "columns": 3, "media": "icons", "sections": ["Nom exact", "…"] },
            { "kind": "contact", "name": "Contact", "style": "buttons", "channels": [ {"label": "…", "icon": "mail|phone|chat|form", "href": "https://… | e-mail | numéro", "hours": "…"} ] } ],
  "pages":  [ { "name": "Pros", "slug": "pros", "hero": {…}, "blocks": [ … ] } ],       // facultatif
  "inner":  { "article": {"toc": true}, "section": {"sideMenu": "ACCORDION"}, "below": ["Avis", "Contact"], "top": [] },   // facultatif (below/top = noms de composants)
  "chrome": { "header": {"logo": "logo", "title": "Aide", "links": [{"label": "…", "url": "https://…"}], "cta": {"label": "…", "url": "…"}},
              "footer": {"copyright": "© …", "columns": [{"title": "…", "links": [{"label": "…", "url": "…"}]}], "social": [{"label": "linkedin", "url": "https://…"}]}},   // hébergé seulement
  "css_extra": "",                     // CSS ajouté après le préset (noms publics, préfixe « R » = .mindsay-centre[data-card][data-mode])
  "css_vars": {}                       // variables {{NOM}} supplémentaires du CSS
}
```

## Règles que le générateur applique
- Les titres d'articles et noms de sections sont des **références par le texte exact** : `apply_centre.py` les résout dans la base ; une référence introuvable est **retirée avec un avertissement** (`--strict` : il s'arrête).
- Au plus : 12 liens par composant, 50 épinglés, 4 canaux de contact, 5 liens d'en-tête, 4 colonnes de pied, 4 polices, 50 pages.
- Un lien de contact doit être `https://`, un e-mail (→ `mailto:`) ou un numéro (→ `tel:`).
- Un slug de page réservé (`s`, `section`, `article`, `search`, `md`, `share-card`, `home`, `sitemaps`, `llms.txt`) est refusé.
- Un bloc du modèle sans contenu (message sans texte, contact sans canal) est supprimé par `make_brief.py`.
