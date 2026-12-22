# Le contrat de l'API Mindsay (extrait)

Ces fichiers disent ce que l'API et l'éditeur de Mindsay acceptent. Les skills s'y réfèrent avant d'écrire ; ouvrez-les quand un appel est refusé ou qu'un champ n'est pas décrit ailleurs.

| Fichier | Ce que vous y trouvez |
| --- | --- |
| `core.yaml` | Les routes et les champs : bases, sections, articles, centres d'aide, sources externes (format OpenAPI) |
| `article-schema.json` | Les blocs qu'un article accepte, leurs réglages et ce qu'ils contiennent |
| `public-names.ts` | Les noms CSS que le code personnalisé d'un centre d'aide peut utiliser |
| `install-code.ts` | Le code à poser sur un site pour un centre d'aide intégré |

`core.yaml` compte plusieurs milliers de lignes. Cherchez-y une route ou un schéma au lieu de le lire en entier :

```bash
grep -n "^  /articles" core.yaml          # les routes des articles
grep -n -A40 "^    CreateArticleDTO:" core.yaml
```

Cet extrait date de décembre 2026. Si l'API répond autrement, la réponse de l'API fait foi. Pour utiliser une version plus récente, placez ces quatre fichiers dans un dossier et indiquez-le : `export MINDSAY_CONTRACT_DIR=<dossier>`.
