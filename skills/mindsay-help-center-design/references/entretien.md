# Phase 1 : l'entretien

**Quand lire** : au tout début, avant de toucher à quoi que ce soit. Donne les questions à poser, la matrice hébergé / intégré et le modèle de résumé avant « Lancer ».

Objectif : comprendre **qui est l'entreprise, ce qu'elle veut montrer et où le centre vivra**, avant de toucher à quoi que ce soit. Deux tours avec `AskUserQuestion` (4 questions au plus par appel, la recommandation en premier). Rien n'est écrit chez Mindsay avant que la personne ait répondu « Lancer » à un résumé.

Si la personne a déjà répondu à une question (dans son message, dans un brief), ne la repose pas : reformule-la dans le résumé.

## Tour A : cadrage
| Question | Pourquoi | Options typiques |
|---|---|---|
| **Intégré ou hébergé ?** | Définitif à la création, change tout (voir matrice) | Hébergé : site d'aide complet à `app.mindsay.io/<langue>/<adresse>` / Intégré : une zone dans une page du site de l'entreprise |
| **Quel site pour l'ADN ?** | La marque se lit sur le site | URL ; si le site bloque les robots, le dire et demander un guide de marque |
| **Quelle organisation et quel environnement ?** | Les écritures sont réelles | Profil `mindsay-api` ; dire « Écrit en PRODUCTION » si la passerelle est `app.mindsay.io` |
| **Quelle base de contenu ?** | Le centre montre la base | La base existe (laquelle ?) / à créer : seulement sur une organisation de démonstration (voir `seed_base.py` du skill `/mindsay-help-center-setup`) ; un centre ne peut être publié sans base |
| **Où sera-t-il joignable ?** | Un centre sans adresse est invisible | Hébergé : l'adresse souhaitée (sous-domaine, 3 à 63 caractères). Intégré : l'adresse de la page du site qui le portera et les sites autorisés (origines `https://…`) |
| **Quelles langues ?** | Le Studio ne sert qu'un nombre limité de langues aux visiteurs (voir `studio.md` §11) ; **un centre ne montre que ce que la base a traduit** (base en français seulement : en `/en/…` les blocs d'articles et de rubriques disparaissent et les pages de rubrique répondent 500) | Lire d'abord les langues de la base (`servedLocale` des articles, `GET /core/bases/{id}/languages`) ; ne proposer que celles qui ont du contenu ; traduire les textes du centre dans chacune |
| **Quel nom dans Google ?** | Sinon : le nom de l'organisation, pas celui du produit | Le nom du centre (≤ 60 caractères, par langue) et une phrase de description factuelle |
| **Quels canaux de contact réels ?** | Jamais inventés | Chaque canal avec ses horaires exacts, ou aucun |

### Matrice intégré / hébergé ([documentation](https://app.mindsay.io/fr/docs/4255-creer-votre-centre-d-aide-heberge-ou-integre))
| | Hébergé | Intégré |
|---|---|---|
| En-tête, pied de page, choix de langue | Réglés dans le Studio (`chrome`) | **Absents** : ceux du site de l'entreprise |
| Accueil (bandeau, composants) | Oui | Oui (c'est la page que le moteur dessine) |
| Pages intérieures (article, rubrique) | Oui, pleine page | Dessinées dans la zone (feuille `aide-pages.css`), mise en page imposée par le site hôte ; à tester en réel |
| Pages personnalisées (parcours) | Oui, `/<langue>/<adresse>/<slug>` | À vérifier en réel avant de promettre |
| CSS personnalisé | Oui | Oui, dans un shadow root ; `position: sticky` se mesure sur la page hôte (éviter) |
| Largeur et fond | Libres | Réglage « Mise en page dans votre site » (`embed.width` : `narrow`, `standard`, `full`) |
| Un composant seul dans une page | Non | Oui (`data-mindsay-bloc`) |
| Profil du visiteur (« Pour qui ») | Ne cible rien (le profil vient du site) | Oui, si votre site transmet le profil (attribut ou `mindsay.regler({ profil })`) : [documentation](https://app.mindsay.io/fr/docs/4642-cibler-vos-composants-selon-le-visiteur-profils-et-pour-qui) ; à tester en réel |

Conséquence : en intégré, concevoir **l'accueil et les composants** ; ne pas compter sur un en-tête collant ni sur un pied sombre.

## Tour B : direction artistique (après avoir lu le site)
Lire d'abord le site (phase 3). Ensuite proposer **trois directions**, chacune en une phrase avec ses couleurs, pour que la personne choisisse sur du concret, pas sur des mots :
- **Nuit** : bandeau très sombre teinté de la couleur de marque, lumière douce, texte blanc. Marques tech, sérieuses, premium.
- **Clair éditorial** : bandeau clair, grande typographie, peu de couleur, une teinte d'accent. Marques calmes (santé, finance, public).
- **Couleur franche** : bandeau dans la couleur de marque saturée, formes simples. Marques vives (sport, commerce, voyage).

Questions du tour B :
1. **Direction** (les trois ci-dessus, avec la tienne en premier et pourquoi).
2. **Niveau de waouh** : sobre (réglages + CSS léger) / signature (3 gestes) / signature + parcours (pages intermédiaires).
3. **Gestes à activer** (multi) : bandeau animé, tuiles à icônes, rubriques illustrées, nouveautés en frise, pages intérieures soignées, pages de parcours, pied de page de marque.
4. **Deux sites que l'entreprise admire** (facultatif) : à ouvrir et résumer en 5 lignes chacun.

## Le résumé avant « Lancer »
Présente en 8 lignes : mode, org et environnement, site source, base, langues, direction, gestes, ce qui sera écrit (centre en brouillon, fichiers téléversés, pages créées) et ce qui ne le sera pas (aucune publication). Demande « Lancer ? ». Si la réponse est vague, pose une question de plus plutôt que de deviner.
