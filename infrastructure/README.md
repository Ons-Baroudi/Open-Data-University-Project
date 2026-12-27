# Infrastructure

Le projet tourne sur quatre VM du cloud OpenStack de l'INSA, reliées par un réseau privé. Seule la gateway est joignable depuis l'extérieur.

| VM | Rôle | Dossier |
|---|---|---|
| gateway | bastion SSH, reverse proxy Nginx en HTTPS | à venir |
| datalab | notebooks, entraînement du modèle | [`../datalab`](../datalab) |
| stockage | stockage S3 des fichiers Parquet (SeaweedFS) | [`stockage/`](stockage) |
| services | PostgreSQL/PostGIS, API, front | [`postgresql/`](postgresql) |

Le dossier [`quality/`](quality) contient le contrôle du jeu final, lancé avant chaque publication. Les deux workflows de [`.github/workflows`](../.github/workflows) testent automatiquement PostgreSQL et le contrôle qualité à chaque modification.
