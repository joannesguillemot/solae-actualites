# Actualités de l'UMR SOLAE

Site web (GitHub Pages) avec trois rubriques : **projets en montage**, **publications scientifiques** et **nouveaux arrivants**.
Les membres proposent leurs contributions avec un formulaire, puis un·e modérateur·ice les valide.
Chaque contribution validée apparaît sur le site et dans **`data/SOLAE_actualites.xlsx`** (un onglet par rubrique).
Un bouton du site permet de télécharger ce fichier.

## Mise en ligne (15 minutes, une seule fois)

1. **Créer le dépôt** sur GitHub, par exemple `solae-actualites`. Il doit être public pour GitHub Pages gratuit. Avec un compte d'organisation ou un compte Pro, il peut être privé. Déposez-y tout le contenu de ce dossier, y compris les dossiers cachés `.github/` et `.nojekyll`.
   - Dans l'interface web : *Add file → Upload files*, puis glissez le contenu du dossier.
   - En ligne de commande : `git init && git add . && git commit -m "Site SOLAE" && git remote add origin https://github.com/COMPTE/solae-actualites.git && git push -u origin main`
2. **Activer le site** : *Settings → Pages → Build and deployment → Source : Deploy from a branch*, choisir la branche `main` et le dossier `/ (root)`.
   Le site sera en ligne à l'adresse `https://COMPTE.github.io/solae-actualites/`.
3. **Autoriser les automatisations** : *Settings → Actions → General → Workflow permissions*, cocher **Read and write permissions**.
4. **Créer les labels** : *Actions → Installer les labels → Run workflow*.
5. **Désigner les modérateur·ices** : *Settings → Collaborators*. Donnez-leur au moins le rôle **Triage**, qui leur permet d'ajouter des labels.
6. **Supprimer les lignes `[Exemple]`** des trois fichiers `data/*.csv`. L'Excel sera reconstruit automatiquement.
7. (Facultatif) Dans `assets/config.js`, indiquez une adresse email de modération pour les personnes qui n'ont pas de compte GitHub.

## Fonctionnement au quotidien

| Qui | Quoi |
|---|---|
| Un membre de l'unité | Clique sur « + Signaler un projet », « + Signaler une publication » ou « + Présenter un·e arrivant·e », puis remplit le formulaire. Un compte GitHub gratuit suffit. |
| Le ou la modérateur·ice | Ouvre l'onglet **Issues**, relit la contribution (et la corrige si besoin avec *Edit*), puis ajoute le label **`validé`**. |
| L'automatisation | Ajoute la contribution au CSV, reconstruit l'Excel, met le site à jour (environ 1 minute) et ferme l'issue avec un message de remerciement. |

**Corriger ou supprimer une entrée** : modifiez directement le fichier `data/projets.csv`, `data/publications.csv` ou `data/arrivants.csv` sur GitHub (icône crayon). L'Excel sera reconstruit automatiquement.

**Ajouter des données en masse** : collez les lignes dans les CSV en respectant l'ordre des colonnes.

## Où sont les données ?

| Fichier | Contenu |
|---|---|
| `data/SOLAE_actualites.xlsx` | Tout le contenu du site, avec un onglet par rubrique, des filtres et des liens DOI cliquables |
| `data/projets.csv`, `data/publications.csv`, `data/arrivants.csv` | Les données sources, qu'on peut aussi ouvrir dans Excel |

L'Excel est téléchargeable à l'adresse `https://COMPTE.github.io/solae-actualites/data/SOLAE_actualites.xlsx`.

## Modifier les champs

Tous les champs sont définis dans `scripts/schema.py` (libellés, listes déroulantes, champs obligatoires). Pour en ajouter un :

1. Ajoutez-le dans `scripts/schema.py`.
2. Ajoutez la colonne correspondante en en-tête du CSV.
3. Lancez `python scripts/generate_templates.py` pour régénérer les formulaires.
4. Si vous voulez l'afficher sur le site, ajoutez-le dans la fonction `carte` correspondante de `assets/app.js`.

## Structure

```
index.html, projets.html, publications.html, arrivants.html   pages du site
assets/          style.css, app.js (affichage, recherche, filtres), config.js
data/            CSV sources + Excel généré
scripts/         schema.py, build_excel.py, issue_to_csv.py, generate_templates.py
.github/ISSUE_TEMPLATE/   formulaires de contribution
.github/workflows/        publier.yml (validation → CSV + Excel), excel.yml, installer.yml
```

## Confidentialité

Sur un dépôt public, tout ce qui est publié est visible par tout le monde : le site, les CSV, l'Excel et les issues.
Ne collectez que des informations que les personnes acceptent de rendre publiques. Pour les nouveaux arrivants, le bureau et l'email sont facultatifs.
Les projets en montage peuvent être sensibles vis-à-vis des concurrents. Pour un usage interne, utilisez un dépôt privé avec GitHub Pages en accès restreint, ce qui nécessite une organisation GitHub Enterprise. Une autre option est de limiter le contenu public à l'acronyme, au financeur et au statut.
