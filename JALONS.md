# Jalons du projet JusteDPE

Ce document suit l'avancement du projet, jalon par jalon : ce qui a été fait, ce qui a été livré, et ce qui reste à faire. Les jalons à venir ont des champs vides, à compléter au fur et à mesure.

Retour au [README principal](README.md).

## Vue d'ensemble

| Jalon | Période | Thème | État |
|---|---|---|---|
| [J0](#j0--lancement-du-projet) | octobre 2026 | Lancement du projet | ✅ |
| [J1](#j1--exploration-des-données) | novembre 2026 | Exploration des données | ✅ |
| [J2](#j2--projection-des-compétences) | semaine 45 | Projection des compétences | ✅ |
| [J3](#j3--refonte-de-la-chaîne-de-traitement) | 14 décembre 2026 | Refonte de la chaîne de traitement | ✅ |
| [J4](#j4--base-de-données-et-contrôle-qualité) | 15 décembre 2026 | Base de données et contrôle qualité | ✅ |
| [J5](#j5--présentation-orale-davancement) | 15 décembre 2026 | Présentation orale d'avancement | ✅ |
| [J6](#j6--infrastructure-et-stockage) | 16 décembre 2026 | Infrastructure et stockage | ✅ |
| [J7](#j7--article-scientifique) | 17 décembre 2026 | Article scientifique | ✅ |
| [J8](#j8--consolidation-des-compétences) | semaine 51 | Consolidation des compétences | ✅ |
| [J9](#j9--organisation-du-dépôt) | 27 décembre 2026 | Organisation du dépôt et documentation | ✅ |
| [J10](#j10--chargement-dans-postgresqlpostgis) | | Chargement dans PostgreSQL/PostGIS | ⏳ |
| [J11](#j11--modèle-de-prédiction) | | Modèle de prédiction | ⏳ |
| [J12](#j12--services-api) | | Services API | ⏳ |
| [J13](#j13--front-branché-sur-les-données-réelles) | | Front branché sur les données réelles | ⏳ |
| [J14](#j14--déploiement) | | Déploiement | ⏳ |
| [J15](#j15--mise-à-jour-mensuelle-automatique) | | Mise à jour mensuelle automatique | ⏳ |
| [J16](#j16--bilan-individuel-et-soutenance-finale) | | Bilan individuel et soutenance finale | ⏳ |

---

## Jalons réalisés

### J0 · Lancement du projet
**Période :** octobre 2026

**Objectif :** choisir le sujet et poser le cadre du projet.

**Ce qui a été fait :**
- choix du défi DPE de l'Open Data University Challenge ;
- périmètre : la Haute-Garonne, les appartements et la part électrique de la consommation ;
- création du dépôt GitHub et de sa structure initiale.

**Livrables :** dépôt GitHub.

---

### J1 · Exploration des données
**Période :** novembre 2026

**Objectif :** comprendre chaque source avant de les relier.

**Ce qui a été fait :**
- un notebook d'exploration par source (DPE, Enedis, BAN, BDNB), puis un premier croisement DPE × Enedis ;
- choix des colonnes utiles : 21 colonnes du DPE sur 226 ;
- repérage des problèmes de qualité : plusieurs DPE pour un même logement, immeubles découpés en deux lignes chez Enedis, résidences à plusieurs entrées.

**Livrables :** [`datalab/data_exploration_notebooks`](datalab/data_exploration_notebooks) (historique, ce n'est plus la version utilisée).

**Ce qu'on en a retenu :** le croisement par adresse texte ne suffit pas. Il compte plusieurs fois le même logement, ignore l'année du DPE et perd les résidences à plusieurs entrées. C'est ce constat qui a lancé la refonte du jalon J3.

---

### J2 · Projection des compétences
**Période :** semaine 45

**Objectif :** décrire comment le projet mobilise les quatre compétences (imaginer, concevoir, mettre en œuvre, exploiter).

**Ce qui a été fait :**
- cahier des charges : calculer l'écart entre le DPE et la mesure Enedis, fournir des indicateurs par zone, prédire la consommation ;
- architecture visée : un plan données et un plan services, trois microservices derrière une gateway ;
- critères de vérification fixés à l'avance : volumes, taux de correspondance, test du modèle sur des données jamais vues.

**Livrables :** rendu individuel de projection (S45).

---

### J3 · Refonte de la chaîne de traitement
**Date :** 14 décembre 2026

**Objectif :** relier correctement le DPE et Enedis.

**Ce qui a été fait :**
- six notebooks qui forment une chaîne complète, de la collecte au jeu final ;
- **un DPE = un logement**, compté une seule fois par année avec son DPE le plus récent ;
- un **mois pivot** (juillet) pour rattacher chaque DPE à la bonne année Enedis ;
- la seule **part électrique** du DPE, ce que mesure le compteur ;
- le **cadastre** pour regrouper les entrées d'une même résidence en un immeuble (site) ;
- un **test de validation** indépendant de la jointure.

**Livrables :** [`datalab/notebooks`](datalab/notebooks) (00 à 05).

**Résultats :**
- 92,6 % des adresses Enedis retrouvées dans la BAN ;
- 7 150 lignes, soit 3 994 immeubles comparables ;
- le cadastre apporte 4 % de DPE qu'une jointure par adresse aurait perdus ;
- validation : les immeubles chauffés à l'électricité selon le DPE consomment 2,1 fois plus au compteur.

---

### J4 · Base de données et contrôle qualité
**Date :** 15 décembre 2026

**Objectif :** préparer la base de données et protéger la publication des données.

**Ce qui a été fait :**
- [PR #1](https://github.com/Ons-Baroudi/Open-Data-University-Project/pull/1) : initialisation de PostgreSQL/PostGIS, un rôle pour le pipeline (écriture) et un pour l'API (lecture seule) ;
- [PR #2](https://github.com/Ons-Baroudi/Open-Data-University-Project/pull/2) : contrôle du jeu final avant publication (doublons, valeurs impossibles, couverture) ;
- tests automatiques à chaque modification, dans GitHub Actions.

**Livrables :** [`infrastructure/postgresql`](infrastructure/postgresql), [`infrastructure/quality`](infrastructure/quality), [`.github/workflows`](.github/workflows).

---

### J5 · Présentation orale d'avancement
**Date :** 15 décembre 2026

**Objectif :** présenter à l'équipe enseignante les corrections apportées à la jointure.

**Ce qui a été fait :** présentation des corrections, notebook par notebook : un logement compté une fois, la bonne année, l'électricité seule, les immeubles découpés par Enedis, le cadastre, puis la jointure et le test de validation.

---

### J6 · Infrastructure et stockage
**Date :** 16 décembre 2026

**Objectif :** passer du Datalab d'Onyxia à notre propre infrastructure.

**Ce qui a été fait :**
- quatre VM sur le cloud OpenStack de l'INSA : gateway, datalab, stockage, services ;
- [PR #3](https://github.com/Ons-Baroudi/Open-Data-University-Project/pull/3) : les notebooks rangés dans `datalab/` ;
- **stockage S3 avec SeaweedFS** sur la VM stockage, à la place de MinIO (dont la version communautaire n'est plus distribuée depuis fin 2025) ;
- les 8 fichiers Parquet du pipeline déposés dans le bucket `projet-dpe`, accessibles depuis datalab et services uniquement ;
- tutoriel d'accès aux données pour l'équipe.

**Livrables :** [`infrastructure/stockage`](infrastructure/stockage), [`docs/acces_donnees.md`](docs/acces_donnees.md).

**Pourquoi ce changement :** nos données avaient été perdues lors de la suppression d'un service Onyxia. Séparer le calcul (datalab) du stockage permet de reconstruire une machine sans perdre les données.

---

### J7 · Article scientifique
**Date :** 17 décembre 2026

**Objectif :** expliquer la démarche dans un article.

**Ce qui a été fait :** article en anglais sur le problème de fiabilité du DPE, la méthode de jointure, l'architecture et l'application JusteDPE, illustré par les graphiques des notebooks et les captures du front.

**Livrables :** [`docs/article`](docs/article) (PDF et source LaTeX).

---

### J8 · Consolidation des compétences
**Période :** semaine 51

**Objectif :** faire le point à mi-parcours par rapport à la projection (J2).

**Ce qui a été fait :** rendu individuel : ce qui a été réalisé, les écarts avec la projection (jointure redéfinie, stockage sur OpenStack, microservices et modèle pas encore faits) et ce qu'ils nous ont appris.

**Livrables :** rendu individuel de consolidation (S51).

---

### J9 · Organisation du dépôt
**Date :** 27 décembre 2026

**Objectif :** rendre le dépôt lisible et les notebooks compréhensibles par toute l'équipe.

**Ce qui a été fait :**
- README principal, README par dossier et ce document des jalons ;
- notebooks documentés : tableau Entrées / Sorties, étapes, commentaires, conclusion « Ce qu'on retient » ;
- deux corrections : `02_enedis` fusionne les immeubles découpés avant le filtre et l'enregistrement, `03_ban_cadastre` retire les parcelles vides ;
- notebooks compatibles avec le stockage SeaweedFS (variables d'environnement) ;
- article et tutoriel rangés dans `docs/`.

**À faire juste après :** relancer les notebooks 02 → 03 → 04 → 05 sur le datalab pour régénérer les résultats avec les corrections.

---

## Jalons à venir

### J10 · Chargement dans PostgreSQL/PostGIS
**Objectif :** charger `croisement_site_annee` depuis le stockage SeaweedFS dans la base de la VM services, et publier les vues de l'API.

**Responsable :**

**Date prévue :**

**Ce qui a été fait :**

**Livrables :**

**Résultats :**

---

### J11 · Modèle de prédiction
**Objectif :** prédire la consommation électrique d'un logement. Cible : `kwh_mesure`. Séparation entraînement / test par immeuble.

**Responsable :**

**Date prévue :**

**Ce qui a été fait :**

**Livrables :**

**Résultats :**

---

### J12 · Services API
**Objectif :** services Audit (une adresse), Territoires (indicateurs par zone) et Prédiction, en Python avec FastAPI.

**Responsable :**

**Date prévue :**

**Ce qui a été fait :**

**Livrables :**

**Résultats :**

---

### J13 · Front branché sur les données réelles
**Objectif :** connecter les pages « Mon logement » et « Mon territoire » à l'API.

**Responsable :**

**Date prévue :**

**Ce qui a été fait :**

**Livrables :**

**Résultats :**

---

### J14 · Déploiement
**Objectif :** conteneurs Docker sur la VM services, gateway Nginx en HTTPS.

**Responsable :**

**Date prévue :**

**Ce qui a été fait :**

**Livrables :**

**Résultats :**

---

### J15 · Mise à jour mensuelle automatique
**Objectif :** relancer la chaîne une fois par mois, avec le contrôle qualité avant chaque publication.

**Responsable :**

**Date prévue :**

**Ce qui a été fait :**

**Livrables :**

**Résultats :**

---

### J16 · Bilan individuel et soutenance finale
**Objectif :** bilan des compétences acquises et présentation finale du projet.

**Date prévue :**

**Ce qui a été fait :**

**Livrables :**

**Résultats :**
