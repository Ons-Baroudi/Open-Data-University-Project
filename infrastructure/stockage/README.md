# Stockage S3 avec SeaweedFS (VM stockage)

La VM stockage garde tous les fichiers Parquet du projet. Elle sert de **stockage objet compatible S3** : les notebooks lisent les données avec le même code qu'avec le S3 d'Onyxia, seule l'adresse change.

## Pourquoi SeaweedFS

Le plan initial prévoyait MinIO. Sa version communautaire n'est plus distribuée depuis octobre 2025 et n'est plus maintenue. SeaweedFS est open source (Apache 2.0), parle le protocole S3, et n'utilise qu'environ 30 Mo de mémoire : il tient sur la VM stockage, qui n'a que 1 Go.

## Ce qui tourne sur la VM

```
VM stockage (192.168.34.23)
└── service systemd « seaweedfs »
    ├── master  (port 9333)  décide où ranger chaque fichier
    ├── volume  (port 8080)  écrit les données dans /data/seaweedfs
    ├── filer   (port 8888)  annuaire : nom de fichier → emplacement
    └── S3      (port 8333)  la porte d'entrée utilisée par les notebooks
```

Seul le port **8333** sert aux autres VM. Il n'est joignable que depuis le réseau privé.

## Installation

Toutes les commandes se lancent sur la VM stockage, dans un terminal SSH (pas VS Code Remote-SSH : il prend à lui seul environ 650 Mo de la mémoire de la VM).

**1. Un peu de mémoire de secours (swap)**, créée dans le disque existant de la VM :
```bash
sudo fallocate -l 1G /swapfile && sudo chmod 600 /swapfile
sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

**2. Le programme SeaweedFS :**
```bash
cd /tmp
wget https://github.com/seaweedfs/seaweedfs/releases/latest/download/linux_amd64.tar.gz
tar -xzf linux_amd64.tar.gz && sudo mv weed /usr/local/bin/
sudo mkdir -p /data/seaweedfs /etc/seaweedfs
```

**3. La clé d'accès S3**, dans `/etc/seaweedfs/s3.json` (lisible par root seulement : `sudo chmod 600`) :
```json
{
  "identities": [
    {
      "name": "equipe-dpe",
      "credentials": [{ "accessKey": "<clé>", "secretKey": "<secret>" }],
      "actions": ["Admin", "Read", "Write", "List", "Tagging"]
    }
  ]
}
```
Générer les valeurs avec `openssl rand -hex 8` et `openssl rand -hex 24`. Elles sont rangées dans le Drive de l'équipe, **jamais dans ce dépôt**.

**4. Le service**, dans `/etc/systemd/system/seaweedfs.service` :
```ini
[Unit]
Description=SeaweedFS (stockage S3 du projet DPE)
After=network-online.target

[Service]
ExecStart=/usr/local/bin/weed server -dir=/data/seaweedfs -master.volumeSizeLimitMB=1024 -filer -s3 -s3.config=/etc/seaweedfs/s3.json
Restart=always

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now seaweedfs
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:8333   # 403 = le service répond et demande une clé
```

**5. Le bucket et les données**, avec `rclone` configuré sur `http://localhost:8333` :
```bash
rclone mkdir dpe:projet-dpe
rclone copy ~/projet_dpe dpe:projet-dpe --progress
rclone ls dpe:projet-dpe
```

## Contenu actuel du bucket `projet-dpe`

| Fichier | Produit par |
|---|---|
| `dpe_brut`, `enedis_brut`, `ban_brut` | 00_chargement |
| `dpe_logement_annee` | 01_dpe |
| `enedis_adresse_annee` | 02_enedis |
| `enedis_vers_ban`, `adresse_vers_site` | 03_ban_cadastre |
| `croisement_site_annee` | 04_jointure |

38 Mo au total, en Parquet compressé.

## Bonnes pratiques

- Ne jamais modifier à la main le dossier `/data/seaweedfs` : SeaweedFS y range les fichiers dans ses propres volumes (`projet-dpe_5.dat`…). Passer toujours par S3.
- Si une clé a été affichée ou partagée par erreur, la changer : nouveau secret dans `s3.json`, puis `sudo systemctl restart seaweedfs`.
