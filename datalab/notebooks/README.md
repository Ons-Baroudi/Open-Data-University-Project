# ✅ La bonne version : chaîne de traitement à utiliser

> C'est **ce dossier** qu'on utilise. Les notebooks de [`../data_exploration_notebooks`](../data_exploration_notebooks) sont l'historique du début du projet, à ne plus utiliser.

Lancer les notebooks **dans l'ordre** : chacun lit les fichiers du précédent.

| Ordre | Notebook | Ce qu'il fait | Fichier produit |
|---|---|---|---|
| 0 | `00_chargement` | télécharge les trois sources (une seule fois) | `dpe_brut`, `enedis_brut`, `ban_brut` |
| 1 | `01_dpe` | un logement, un DPE, une année Enedis | `dpe_logement_annee` |
| 2 | `02_enedis` | une adresse, une année ; fusion des immeubles découpés | `enedis_adresse_annee` |
| 3 | `03_ban_cadastre` | adresse Enedis → identifiant BAN → site (immeuble) | `enedis_vers_ban`, `adresse_vers_site` |
| 4 | `04_jointure` | jointure DPE × Enedis sur `(site, annee)` et validation | `croisement_site_annee` |
| 5 | `05_analyse` | le DPE prédit-il la consommation mesurée ? | graphiques |

Pour configurer l'accès au stockage, voir [`../README.md`](../README.md).
