# Contrôle du croisement DPE et Enedis

Le programme examine un lot complet avant sa publication. Une ligne représente
un site cadastral pour une année. Si un site apparaît deux fois la même année,
il peut peser deux fois dans les statistiques de la collectivité.

## Démonstration sans serveur

Depuis la racine du dépôt, avec Python 3.10 ou plus récent :

```bash
python infrastructure/quality/check.py infrastructure/quality/examples/avant.csv
python infrastructure/quality/check.py infrastructure/quality/examples/apres.csv
```

Le premier fichier fictif est bloqué. S01 apparaît deux fois en 2025, S02
affiche une consommation négative et S03 annonce 80 % de couverture alors que
10 logements sur 25 donnent 40 %. Le second fichier contient les trois lignes
corrigées. Le programme ne modifie aucune donnée.

Le rapport JSON indique le nombre de lignes, le nombre de lignes en erreur,
le total par motif et les dix premiers exemples. La première ligne de données
porte le numéro 1. Une ligne peut enfreindre plusieurs règles.

| Code de sortie | Signification | Décision du pipeline |
| --- | --- | --- |
| 0 | Lot conforme aux contrôles | Continuer |
| 1 | Lot vide, schéma ou données invalides | Arrêter la publication |
| 2 | Fichier illisible, format non pris en charge ou dépendance absente | Corriger l'exécution |

## Branchement au pipeline

Dans le notebook 04 ou le script de chargement, avec la racine du dépôt
accessible à Python, placer le contrôle après les filtres et juste avant la
première écriture de publication. Exemple pour le DataFrame final :

```python
from infrastructure.quality.check import require_valid

require_valid(croise)
ecrire(croise, "croisement_site_annee")
```

Une exception interrompt cette cellule si le lot est invalide. Dans un traitement
automatique, laisser remonter l'exception et interrompre les étapes suivantes.
Pour vérifier le fichier local téléchargé depuis le stockage SeaweedFS avant le chargement SQL,
installer `pyarrow` et ajouter cette commande au script d'exécution :

```bash
python3 infrastructure/quality/check.py "$FICHIER_PARQUET" || exit $?
```

Le contrôle précède toute suppression ou modification en base. Il ne lance pas
l'import SQL. Le chargeur doit gérer sa propre transaction en cas d'échec
pendant l'écriture. Les fichiers CSV utilisent une virgule comme séparateur
et un point décimal. Les fichiers Parquet sont lus par lots.

## Règles du lot final

| Colonnes | Règle |
| --- | --- |
| `site`, `annee` | Site renseigné, année entière sur quatre chiffres, couple unique |
| `logements_enedis`, `logements_dpe` | Effectifs entiers, Enedis strictement positif et au moins cinq logements DPE |
| `couverture` | Rapport DPE / Enedis entre 0,25 et 1,20 inclus, cohérent à 0,000001 près |
| `kwh_mesure`, `kwh_elec_dpe` | Mesure strictement positive et estimation électrique positive ou nulle, valeurs finies |
| `part_chauffage_elec` | Fraction entre 0 et 1 inclus |
| `etiquette` | Une lettre de A à G |

Les seuils d'effectif DPE et de couverture viennent de la jointure du notebook
04. La tolérance jusqu'à 120 % est un choix de l'équipe pour le rapprochement
des sources. Un lot accepté peut encore contenir des erreurs d'appariement.
Un grand écart entre estimation et mesure reste dans le lot pour l'analyse.

## Tests

```bash
python -m unittest -v infrastructure.quality.test_check
```

Les tests CSV fonctionnent avec la bibliothèque standard. Installer
`pandas` et `pyarrow` pour activer les tests des deux formats du pipeline.
Le workflow GitHub Actions les installe dans son environnement de test.
