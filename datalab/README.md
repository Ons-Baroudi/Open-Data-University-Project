# Datalab : la chaîne de traitement des données

Ce dossier contient tout le travail sur les données, de la collecte au jeu final.

| Dossier | Contenu |
|---|---|
| [`notebooks/`](notebooks) | ✅ **la bonne version** : la chaîne de traitement à utiliser, dans l'ordre 00 → 05 |
| [`data_exploration_notebooks/`](data_exploration_notebooks) | 🗂️ **historique** : les notebooks du début du projet (novembre 2026). Ce n'est pas la bonne version, on les garde comme trace de notre démarche |

## Les notebooks de la chaîne

Chaque notebook commence par un tableau **Entrées / Sorties** et la liste de ses étapes, et se termine par **Ce qu'on retient**. Il lit les fichiers du notebook précédent et écrit les siens, toujours en Parquet dans le stockage S3.

| Ordre | Notebook | Lit | Écrit |
|---|---|---|---|
| 0 | `00_chargement` | API ADEME, API Enedis, fichier BAN | `dpe_brut`, `enedis_brut`, `ban_brut` |
| 1 | `01_dpe` | `dpe_brut` | `dpe_logement_annee` |
| 2 | `02_enedis` | `enedis_brut` | `enedis_adresse_annee` |
| 3 | `03_ban_cadastre` | `ban_brut`, `enedis_adresse_annee`, `dpe_logement_annee` | `enedis_vers_ban`, `adresse_vers_site` |
| 4 | `04_jointure` | les quatre fichiers ci-dessus | `croisement_site_annee` |
| 5 | `05_analyse` | `croisement_site_annee` | graphiques |

`00_chargement` ne se lance qu'une fois : il appelle les API et prend plusieurs minutes. Les suivants se relancent en quelques secondes.

## Où sont lus et écrits les fichiers

Le dossier de travail est donné par des variables d'environnement, lues par la première cellule de chaque notebook :

| Variable | Rôle | Valeur sur la VM datalab |
|---|---|---|
| `DOSSIER_DONNEES` | bucket S3 (ou dossier local) | `s3://projet-dpe` |
| `S3_ENDPOINT_URL` | adresse du serveur S3 | `http://192.168.34.23:8333` |
| `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` | clé d'accès | dans le Drive de l'équipe |

Sans ces variables, les notebooks utilisent le bucket SSP Cloud d'Onyxia (`s3://ons7/diffusion/projet_dpe`).

## Note sur les sorties enregistrées

Deux corrections ont été apportées après le dernier lancement complet :
- `02_enedis` fusionne maintenant les immeubles découpés en deux lignes **avant** le filtre de vraisemblance et avant l'enregistrement ;
- `03_ban_cadastre` retire les parcelles vides, qui reliaient à tort des adresses sans rapport.

Les sorties de ces cellules ont été vidées. Relancer `02` → `03` → `04` → `05` sur le datalab pour régénérer tous les résultats. Les chiffres du notebook 04 peuvent légèrement changer.
