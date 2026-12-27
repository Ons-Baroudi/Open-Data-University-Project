# JusteDPE : le DPE face à la consommation électrique réelle

**Open Data University Challenge, défi DPE · INSA Toulouse, 5SDBD · 2026-2027**

Le DPE (diagnostic de performance énergétique) donne à chaque logement une étiquette de A à G et une consommation **estimée**. Depuis la loi Climat et Résilience, cette étiquette décide si un logement peut être loué. Pourtant, elle reste une estimation, et la consommation réelle des ménages raconte souvent une autre histoire.

Ce projet relie, immeuble par immeuble, les DPE publiés par l'ADEME à l'électricité **mesurée** par Enedis, en Haute-Garonne. Le but : qu'un particulier puisse taper une adresse et voir ce qu'un immeuble consomme vraiment avant d'acheter ou de louer, et qu'une collectivité repère les immeubles à rénover en priorité.

## Sommaire

1. [Où en est le projet](#où-en-est-le-projet)
2. [Jalons réalisés](#jalons-réalisés)
3. [Jalons à venir](#jalons-à-venir)
4. [Organisation du dépôt](#organisation-du-dépôt)
5. [Les données](#les-données)
6. [La chaîne de traitement](#la-chaîne-de-traitement)
7. [Architecture](#architecture)
8. [Lancer le pipeline](#lancer-le-pipeline)
9. [Premiers résultats](#premiers-résultats)
10. [Limites](#limites)
11. [Équipe et méthode de travail](#équipe-et-méthode-de-travail)

## Où en est le projet

| Brique | État |
|---|---|
| Collecte, nettoyage et jointure DPE × Enedis | ✅ Terminé et validé |
| Infrastructure OpenStack (4 VM, réseau privé, gateway) | ✅ En place |
| Stockage S3 (SeaweedFS) sur la VM stockage | ✅ En place, 8 fichiers déposés |
| Base PostgreSQL/PostGIS : rôles et droits | ✅ Scripts et tests automatiques |
| Contrôle qualité du jeu final | ✅ Script et tests automatiques |
| Maquette du front (« Mon logement », « Mon territoire ») | ✅ Sur données fictives |
| Chargement des données dans PostgreSQL | ⏳ À faire |
| Modèle de prédiction | ⏳ À faire |
| Services API (Audit, Territoires, Prédiction) | ⏳ À faire |
| Front branché sur les vraies données, déploiement | ⏳ À faire |

## Jalons réalisés

### J0 · Lancement du projet (octobre 2026)
Création du dépôt et de la structure initiale. Choix du défi DPE de l'Open Data University et du périmètre : la Haute-Garonne, les appartements, la part électrique de la consommation.

### J1 · Exploration des données (novembre 2026)
Cinq notebooks d'exploration, un par source puis un premier croisement : [`datalab/data_exploration_notebooks`](datalab/data_exploration_notebooks). Ce ne sont pas la bonne version de la chaîne : on les garde comme historique. Ils ont servi à comprendre chaque source (DPE, Enedis, BAN, BDNB), à repérer les colonnes utiles et les problèmes de qualité. Le premier croisement par adresse texte a montré ses limites et a lancé la refonte du jalon J3.

### J2 · Projection des compétences (semaine 45)
Cahier des charges, architecture visée (plan données et plan services, trois microservices derrière une gateway) et critères de vérification fixés à l'avance.

### J3 · Refonte de la chaîne de traitement (14 décembre 2026)
Six notebooks qui forment une chaîne complète, de la collecte au jeu final : [`datalab/notebooks`](datalab/notebooks). Les décisions clés :
- **un DPE = un logement**, compté une seule fois par année avec son DPE le plus récent ;
- un **mois pivot** (juillet) pour rattacher chaque DPE à la bonne année Enedis ;
- la seule **part électrique** du DPE, ce que mesure le compteur ;
- le **cadastre** pour regrouper les entrées d'une même résidence en un seul immeuble (site).

Résultat : 7 150 lignes, 3 994 immeubles comparables, jointure validée par un test indépendant.

### J4 · Base de données et contrôle qualité (15 décembre 2026)
- [PR #1](https://github.com/Ons-Baroudi/Open-Data-University-Project/pull/1) : initialisation de PostGIS, rôles séparés pour le pipeline (écriture) et l'API (lecture seule), test automatique : [`infrastructure/postgresql`](infrastructure/postgresql).
- [PR #2](https://github.com/Ons-Baroudi/Open-Data-University-Project/pull/2) : contrôle du jeu final avant publication (doublons, valeurs impossibles, couverture), tests automatiques : [`infrastructure/quality`](infrastructure/quality).

### J5 · Présentation orale d'avancement (15 décembre 2026)
Présentation à l'équipe enseignante des corrections apportées à la jointure.

### J6 · Infrastructure et stockage (16 décembre 2026)
- [PR #3](https://github.com/Ons-Baroudi/Open-Data-University-Project/pull/3) : les notebooks rangés dans `datalab/`.
- Quatre VM sur OpenStack : gateway, datalab, stockage, services.
- **Stockage S3 avec SeaweedFS** sur la VM stockage, à la place de MinIO, dont la version communautaire n'est plus distribuée depuis fin 2025. Les 8 fichiers Parquet y sont déposés : [`infrastructure/stockage`](infrastructure/stockage) et [`docs/acces_donnees.md`](docs/acces_donnees.md).

### J7 · Article scientifique (17 décembre 2026)
Article en anglais qui explique la méthode, l'architecture et l'application : [`docs/article`](docs/article).

### J8 · Consolidation des compétences (semaine 51)
Point d'étape individuel : ce qui a été réalisé, les écarts avec la projection et ce qu'ils nous ont appris.

### Maquette du front JusteDPE
Deux pages sur données fictives : « Mon logement » compare l'estimation du DPE, la mesure Enedis et la prédiction ; « Mon territoire » montre une carte de l'écart entre DPE et mesure.

| Mon logement | Mon territoire |
|---|---|
| ![Page Mon logement](docs/article/figures/front_logement.png) | ![Page Mon territoire](docs/article/figures/front_territoire.png) |

## Jalons à venir

### J9 · Chargement des données dans PostgreSQL/PostGIS
**Responsable :**
**Date prévue :**
**Livrables :**
**Résultat :**

### J10 · Modèle de prédiction
**Responsable :**
**Date prévue :**
**Livrables :**
**Résultat :**

### J11 · Services API (Audit, Territoires, Prédiction)
**Responsable :**
**Date prévue :**
**Livrables :**
**Résultat :**

### J12 · Front branché sur les données réelles
**Responsable :**
**Date prévue :**
**Livrables :**
**Résultat :**

### J13 · Déploiement (Docker, gateway Nginx en HTTPS)
**Responsable :**
**Date prévue :**
**Livrables :**
**Résultat :**

### J14 · Mise à jour mensuelle automatique du pipeline
**Responsable :**
**Date prévue :**
**Livrables :**
**Résultat :**

### J15 · Bilan individuel et soutenance finale
**Date prévue :**
**Livrables :**
**Résultat :**

## Organisation du dépôt

```
.
├── datalab/
│   ├── notebooks/                  ✅ la bonne version : chaîne de traitement 00 → 05, à utiliser
│   └── data_exploration_notebooks/ 🗂️ historique : notebooks du début du projet, à ne plus utiliser
├── infrastructure/
│   ├── postgresql/         initialisation de PostgreSQL/PostGIS et vérification des droits
│   ├── quality/            contrôle du jeu final avant publication, avec tests
│   └── stockage/           installation du stockage S3 SeaweedFS sur la VM stockage
├── services/               futurs services API (Audit, Territoires, Prédiction)
├── docs/
│   ├── acces_donnees.md    tutoriel : lire les données depuis datalab ou services
│   └── article/            article scientifique (PDF, source LaTeX et figures)
├── .github/workflows/      tests automatiques (PostGIS, contrôle qualité)
└── requirements.txt        bibliothèques Python des notebooks
```

## Les données

Trois sources ouvertes, filtrées sur la Haute-Garonne (département 31) :

| Source | Une ligne = | Volume | Ce qu'on en garde |
|---|---|---|---|
| [DPE logements existants](https://data.ademe.fr/datasets/dpe03existant) (ADEME) | un diagnostic d'un logement, depuis juillet 2021 | 260 317 DPE d'appartements | 21 colonnes sur 226 : adresse BAN, étage, surface, date, étiquette, énergies et consommations |
| [Consommation résidentielle par adresse](https://www.data.gouv.fr/fr/datasets/consommation-annuelle-residentielle-par-adresse) (Enedis) | une adresse pour une année (2018 à 2025) | 85 436 lignes | adresse, nombre de logements, électricité consommée |
| [Base Adresse Nationale](https://adresse.data.gouv.fr) (BAN) | une adresse | 458 432 adresses | identifiant officiel et parcelles cadastrales (`cad_parcelles`) |

Enedis ne publie que les adresses d'au moins 10 logements : le projet porte donc sur les **immeubles collectifs**.

## La chaîne de traitement

Enedis et le DPE n'ont **aucune colonne commune**. La chaîne en construit une, l'immeuble (`site`), et aligne les deux côtés sur la même année.

```mermaid
flowchart LR
    A[dpe_brut] -->|01 · un id par logement<br/>mois pivot, DPE le plus récent<br/>électricité seule| B[dpe_logement_annee]
    C[enedis_brut] -->|02 · kWh par logement<br/>fusion des doublons| D[enedis_adresse_annee]
    E[ban_brut] -->|03 · même clé d'adresse| F[enedis_vers_ban]
    D --> F
    E -->|03 · parcelles partagées → sites| G[adresse_vers_site]
    B --> H[croisement_site_annee]
    D --> H
    F --> H
    G --> H
    H -->|05| I[analyse]
```

| Notebook | Rôle | Fichier produit |
|---|---|---|
| [00_chargement](datalab/notebooks/00_chargement.ipynb) | télécharge les trois sources | `dpe_brut`, `enedis_brut`, `ban_brut` |
| [01_dpe](datalab/notebooks/01_dpe.ipynb) | un logement, un DPE, une année Enedis | `dpe_logement_annee` |
| [02_enedis](datalab/notebooks/02_enedis.ipynb) | une adresse, une année ; fusion des immeubles découpés | `enedis_adresse_annee` |
| [03_ban_cadastre](datalab/notebooks/03_ban_cadastre.ipynb) | adresse Enedis → identifiant BAN → site | `enedis_vers_ban`, `adresse_vers_site` |
| [04_jointure](datalab/notebooks/04_jointure.ipynb) | jointure sur `(site, annee)` et validation | `croisement_site_annee` |
| [05_analyse](datalab/notebooks/05_analyse.ipynb) | le DPE prédit-il la consommation mesurée ? | graphiques |

**La jointure, étape par étape :**
1. `enedis_adresse_annee` ⋈ `ban_brut` sur la clé d'adresse (commune, numéro, voie) → `enedis_vers_ban` : 92,6 % des adresses Enedis retrouvées.
2. Les adresses de la BAN qui partagent une parcelle cadastrale sont regroupées en un `site` → `adresse_vers_site`.
3. Côté Enedis : `cle_adresse` → `id_ban` → `site`, puis **somme** de la consommation et des logements du site → `kwh_mesure`.
4. Côté DPE : `identifiant_ban` → `site`, puis **moyenne** des appartements diagnostiqués → `kwh_elec_dpe`, étiquette médiane, part de chauffage électrique.
5. Jointure sur `(site, annee)`, en gardant les immeubles avec au moins 5 DPE couvrant au moins 25 % des logements → `croisement_site_annee`.

Le détail de chaque choix est expliqué dans les notebooks et dans l'[article](docs/article/article_DPE_Enedis.pdf).

## Architecture

Quatre VM sur le cloud OpenStack de l'INSA, sur un réseau privé. Chacune a un seul rôle.

```mermaid
flowchart LR
    U[Utilisateurs] -->|HTTPS| GW[gateway<br/>Nginx, bastion SSH]
    GW --> SV[services<br/>PostgreSQL/PostGIS<br/>API, front]
    OD[Données ouvertes<br/>ADEME, Enedis, BAN] -->|une fois par mois| DL[datalab<br/>notebooks, modèle]
    DL -->|Parquet| ST[stockage<br/>SeaweedFS S3]
    ST -->|chargement| SV
```

| VM | Taille | Rôle |
|---|---|---|
| gateway | 1 CPU, 1 Go | seul point d'entrée : bastion SSH pour l'équipe, reverse proxy HTTPS pour les utilisateurs |
| datalab | 8 CPU, 8 Go | collecte, notebooks, entraînement du modèle |
| stockage | 2 CPU, 1 Go | tous les fichiers Parquet, dans SeaweedFS (compatible S3) |
| services | 8 CPU, 8 Go | base PostgreSQL/PostGIS, API et front |

Séparer le calcul du stockage permet de reconstruire le datalab sans perdre les données. Garder la base à côté de l'API évite un aller-retour réseau à chaque requête.

## Lancer le pipeline

Sur la VM datalab (ou sur Onyxia) :

```bash
pip install -r requirements.txt

# Lire et écrire dans le stockage SeaweedFS de la VM stockage
export DOSSIER_DONNEES=s3://projet-dpe
export S3_ENDPOINT_URL=http://192.168.34.23:8333
export AWS_ACCESS_KEY_ID=...        # dans le Drive de l'équipe, jamais dans le dépôt
export AWS_SECRET_ACCESS_KEY=...

jupyter lab
```

Lancer ensuite les notebooks dans l'ordre : `00` (une seule fois), puis `01` → `02` → `03` → `04` → `05`. Sans ces variables, les notebooks utilisent le bucket SSP Cloud d'Onyxia. Pour un test hors ligne, `DOSSIER_DONNEES` peut aussi être un dossier local.

Pour seulement **lire** les données depuis une autre VM, voir [`docs/acces_donnees.md`](docs/acces_donnees.md).

## Premiers résultats

**Le jeu final :** 7 150 lignes, soit 3 994 immeubles comparables.

| Année | 2022 | 2023 | 2024 | 2025 |
|---|---|---|---|---|
| Immeubles | 111 | 812 | 2 320 | 3 907 |

**La jointure est validée.** Le DPE et le compteur sont indépendants. En 2025, les immeubles chauffés à l'électricité selon le DPE consomment **2,1 fois plus** au compteur que les autres (3 182 contre 1 536 kWh par logement) : les deux sources parlent bien des mêmes immeubles.

**Le DPE n'explique qu'une partie de la consommation réelle.** La corrélation entre estimé et mesuré est de 0,48 pour le chauffage électrique et de 0,41 pour les autres. Pour les immeubles chauffés à l'électricité, l'estimation monte de A vers G, mais la mesure ne suit pas : les logements les moins bien classés consomment moins que ce que prévoit le DPE.

## Limites

- Seuls les immeubles d'au moins 10 logements sont couverts : pas de maisons individuelles.
- Enedis donne une moyenne par immeuble, pas la consommation de chaque logement.
- Dans un immeuble type, environ 40 % des logements ont un DPE.
- Les DPE faits après juin 2025 servent pour 2026, qu'Enedis n'a pas encore publié.
- Un écart entre DPE et mesure ne prouve pas qu'un DPE est faux : il peut venir des habitudes des occupants. L'application présente des indicateurs à examiner, jamais un jugement sur un logement.

## Équipe et méthode de travail

Ons Baroudi, Melwan Koutaine, Lélia Keizer, Abdelkader El Akoum, Léo Dalquier, Ilef Boubakri.

Travail en sprints, avec une fiche de mission par sprint. Une branche par tâche, fusionnée par pull request. Les secrets (clés S3, mots de passe PostgreSQL) ne sont jamais dans le dépôt : ils sont partagés dans le Drive de l'équipe.
