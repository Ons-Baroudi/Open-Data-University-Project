# PostgreSQL et PostGIS sur la VM services

Le pipeline charge les données dans le schéma `dpe`. FastAPI accède aux vues
Audit et Territoires publiées dans `api`. Les scripts ne créent aucune table
métier permanente. Les migrations du projet définissent ces tables et vues.

| Rôle | Connexion | Droits sur les objets du projet |
| --- | --- | --- |
| `dpe_owner` | Non | Propriétaire des deux schémas, utilisé pour les migrations |
| `dpe_pipeline` | Oui | Lecture, insertion, mise à jour et suppression dans `dpe`, utilisation des séquences |
| `dpe_api` | Oui | Lecture dans `api` uniquement |

Réserver le schéma `api` aux vues destinées à la publication. Toute table
créée dans ce schéma par `dpe_owner` sera également lisible par FastAPI.

## Installation initiale sur Ubuntu

Utiliser une instance PostgreSQL dédiée au projet. Les noms de rôles sont
communs à tout le cluster. Sur une installation existante, vérifier les rôles
et les droits avant de lancer les scripts. Le script réapplique les droits des
deux comptes applicatifs et de PUBLIC dans les schémas du projet. Il retire
aussi à PUBLIC le droit de créer des objets dans le schéma `public` de la base
`dpe`. Il ne configure ni le réseau ni les règles d’authentification.

Depuis la racine du dépôt, sur une VM neuve sous Ubuntu 24.04 avec PostgreSQL 16 :

```bash
sudo apt-get update
sudo apt-get install -y postgresql-16 postgresql-16-postgis-3
sudo systemctl enable --now postgresql
sudo -u postgres createdb dpe
```

Si la base dédiée existe déjà, passer directement à l’étape suivante.
Pour un cluster PostgreSQL spécifique, installer le paquet PostGIS correspondant
à sa version majeure.

## Initialisation et vérification

```bash
cd infrastructure/postgresql
sudo -u postgres psql -X -d dpe < bootstrap.sql
sudo -u postgres psql -X -d dpe < verify.sql
```

`bootstrap.sql` active PostGIS, crée les rôles et les schémas manquants,
puis applique les droits aux objets existants et futurs. Une nouvelle
exécution conserve les données et les mots de passe. Le script refuse une
autre base que `dpe` et annule la transaction en cas d’erreur.

`verify.sql` crée une table géographique et une vue de test dans une transaction.
Il exerce les droits avec les rôles du pipeline et de l’API, vérifie les refus
d’accès, puis annule la transaction. La dernière ligne doit commencer par `OK`.
Ce test local ne valide ni les mots de passe ni la liaison depuis la VM datalab.

## Connexions

Les nouveaux comptes sont créés sans mot de passe. Pour une authentification
par mot de passe, le définir séparément dans une session interactive sur services :

```bash
sudo -u postgres psql -X -d dpe
```

```text
\password dpe_pipeline
\password dpe_api
\q
```

Transmettre chaque secret séparément au service concerné et le conserver
hors du dépôt. Utiliser un compte par service. Après configuration du réseau
privé, tester depuis datalab avec le nom interne ou l’adresse privée de services
dans `PGHOST` :

```bash
psql -X -h "${PGHOST:?adresse privée de services requise}" -U dpe_pipeline -d dpe -W -c 'SELECT current_user, current_database()'
```

Depuis la VM services, tester le compte de l’API :

```bash
psql -X -h 127.0.0.1 -U dpe_api -d dpe -W -c 'SELECT current_user, current_database()'
```

## Convention pour les migrations

Exécuter les migrations via un compte administrateur autorisé à prendre
le rôle `dpe_owner`. Qualifier tous les noms de tables et de vues.
Les droits par défaut dépendent du rôle qui crée les objets.

```sql
BEGIN;
SET LOCAL ROLE dpe_owner;
-- CREATE TABLE dpe... et CREATE VIEW api... dans les migrations.
COMMIT;
```

Le pipeline écrit dans les tables existantes. Pour conserver leur propriétaire,
leurs contraintes et les vues dépendantes, éviter de supprimer puis recréer
les tables lors d’une publication mensuelle.

## Test automatisé

Le workflow [PostgreSQL and PostGIS](../../.github/workflows/postgis.yml)
lance PostgreSQL 16 et PostGIS 3.5 dans un conteneur temporaire sans port publié.
Il vérifie le refus d'une autre base, lance deux fois l’initialisation et deux
fois la vérification. Il n’utilise aucun identifiant de la VM.
