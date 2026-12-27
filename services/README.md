# Services API

Ce dossier accueillera les services de l'application, déployés sur la VM services derrière la gateway.

| Service | Rôle prévu | État |
|---|---|---|
| Audit | pour une adresse : consommation mesurée, estimation du DPE, écart | à faire |
| Territoires | indicateurs par commune et par quartier, liste des immeubles à cibler | à faire |
| Prédiction | consommation prédite d'un logement par le modèle | à faire |

Choix retenu : Python avec FastAPI, pour charger directement le modèle entraîné sur le datalab et documenter l'API automatiquement. Les services lisent les vues du schéma `api` de PostgreSQL avec le rôle `dpe_api` en lecture seule (voir [`../infrastructure/postgresql`](../infrastructure/postgresql)).
