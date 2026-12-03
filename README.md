# Actualités de l'UMR SOLAE

Ce site web (GitHub Pages) a trois rubriques : **projets en montage**, **publications scientifiques** et **nouveaux arrivants**.

- **Contribuer ne demande aucun compte.** Les boutons « + » du site ouvrent des formulaires **Grist** (grist.numerique.gouv.fr, la plateforme de La Suite numérique).
- **Toutes les heures**, une automatisation GitHub lit les réponses dans Grist. Elle met à jour le site et **`data/SOLAE_actualites.xlsx`**, qui contient un onglet par rubrique et se télécharge depuis le site.
- **Grist est la source unique.** Une ligne corrigée ou supprimée dans Grist l'est aussi sur le site à la synchronisation suivante.

```
Formulaire Grist ──► Document Grist (privé) ──(toutes les heures)──► data/*.csv + Excel ──► site
```

## Brancher Grist (une seule fois, environ 20 minutes)

### 1. Créer le document Grist
1. Connecte-toi sur https://grist.numerique.gouv.fr avec ton compte agent (ProConnect).
2. Crée un document vide, par exemple « SOLAE actualités ».
3. Importe les trois fichiers du dossier `grist/` de ce dépôt avec **Ajouter → Importer depuis un fichier** :
   `Projets.csv`, `Publications.csv` et `Arrivants.csv`.
   Les tables doivent s'appeler exactement **Projets**, **Publications** et **Arrivants**. Renomme-les si besoin.
4. Supprime la ligne « [Exemple] » de chaque table. Elle sert seulement à créer les colonnes.

### 2. Régler les colonnes (recommandé)
Pour chaque colonne ci-dessous, ouvre le panneau de droite, choisis **Type de colonne** et ajoute les options listées.

| Table | Colonne | Type | Options |
|---|---|---|---|
| Projets | Financeur | Choix | ANR · Europe (Horizon Europe, LIFE...) · PEPR / France 2030 · Région · Ministère / Agence (OFB, ADEME...) · Fondation / Privé · Interne INRAE · Autre |
| Projets | Statut | Choix | En montage · Déposé · Accepté · Refusé |
| Projets | Date limite de dépôt | Date | |
| Publications | Type | Choix | Article · Preprint · Chapitre d'ouvrage · Ouvrage · Rapport / Expertise · Data paper / Jeu de données · Article de vulgarisation · Autre |
| Arrivants | Statut | Choix | Chercheur·se / Enseignant·e-chercheur·se · Ingénieur·e / Technicien·ne · Post-doctorant·e · Doctorant·e · CDD · Stagiaire · Chercheur·se invité·e · Autre |
| Arrivants | Date d'arrivée, Date de fin | Date | |

Tu peux raccourcir les libellés des colonnes, par exemple enlever « (AAAA-MM-JJ) ». La synchronisation retrouve les colonnes par leur libellé, sans tenir compte des parenthèses, des accents ni de la casse.

### 3. Créer et publier les trois formulaires
Pour chaque table :
1. **Ajouter une vue → Formulaire**, en choisissant la table.
2. Range les champs dans l'ordre voulu et coche **Obligatoire** pour les champs importants (titre, porteur, contact…).
3. Clique sur **Publier**, puis **Copier le lien**.

Colle ensuite les trois liens dans `assets/config.js`, rubrique `formulaires`, puis enregistre le fichier (« Commit changes »).

### 4. Relier GitHub à Grist
1. Dans Grist, ouvre **ton profil → Paramètres du profil → Clé API → Créer** et copie la clé.
2. Dans Grist, ouvre **Paramètres du document** et copie l'**ID du document**.
3. Dans GitHub, va dans **Settings → Secrets and variables → Actions → New repository secret** et crée :
   - `GRIST_API_KEY` avec la clé API,
   - `GRIST_DOC_ID` avec l'ID du document.
   - Si tu as créé **un document par table**, crée plutôt trois secrets : `GRIST_DOC_ID_PROJETS`, `GRIST_DOC_ID_PUBLICATIONS` et `GRIST_DOC_ID_ARRIVANTS`, chacun avec l'ID du document correspondant.
4. Va dans **Actions → Synchroniser avec Grist → Run workflow** pour faire un premier test. Le journal indique combien de lignes ont été récupérées dans chaque table.

> La clé API donne accès à tes documents Grist. Ne la colle **que** dans les secrets GitHub, jamais dans un fichier du dépôt.

## Au quotidien

| Besoin | Où le faire |
|---|---|
| Contribuer | Bouton « + » sur le site → formulaire Grist, sans compte |
| Corriger ou supprimer une entrée | Directement dans le document Grist. La modification apparaît sur le site dans l'heure. |
| Mettre à jour tout de suite | GitHub → Actions → Synchroniser avec Grist → Run workflow |
| Récupérer toutes les données | Bouton « Excel » du site, ou export depuis Grist |

Les contributions sont **publiées sans relecture**. Si une réponse indésirable arrive, supprime-la dans Grist.

## Bon à savoir

- GitHub met en pause les automatisations programmées d'un dépôt public sans activité depuis 60 jours, et prévient par email. Pour les relancer, il suffit d'ouvrir **Actions → Synchroniser avec Grist → Enable workflow**.
- Le site et l'Excel sont **publics**. Le document Grist reste privé : seuls les formulaires sont ouverts. Ne demande donc dans les formulaires que des informations que les personnes acceptent de rendre publiques.
- Pour un autre serveur Grist que grist.numerique.gouv.fr, crée une variable de dépôt `GRIST_SERVER` (Settings → Secrets and variables → Actions → Variables).

## Structure

```
index.html, projets.html, publications.html, arrivants.html   pages du site
assets/          style.css, app.js (affichage, recherche, filtres), config.js (liens des formulaires)
data/            CSV générés depuis Grist + Excel
grist/           modèles à importer dans Grist (création des tables)
scripts/         schema.py (champs), grist_sync.py (synchronisation), build_excel.py
.github/workflows/synchroniser.yml   synchronisation horaire
```
