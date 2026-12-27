# Accéder aux données depuis datalab ou services

Les 8 fichiers du projet sont sur la VM stockage, dans le bucket `projet-dpe`. On les lit **depuis la VM datalab ou la VM services** : le stockage n'est pas joignable depuis vos ordinateurs.

## 1. Se connecter à une VM

```bash
ssh datalab        # ou : ssh services
```

## 2. Donner les clés au terminal (à chaque connexion)

Les valeurs sont dans le fichier `seaweedfs` du dossier Drive des clés.

```bash
export AWS_ACCESS_KEY_ID=<accessKey>
export AWS_SECRET_ACCESS_KEY=<secretKey>
export S3_ENDPOINT_URL=http://192.168.34.23:8333
```

## 3. Installer les outils (une seule fois par VM)

```bash
sudo apt install -y python3-venv rclone
python3 -m venv ~/venv && source ~/venv/bin/activate
pip install pandas pyarrow s3fs
```

## 4. Lister les fichiers

```bash
rclone ls :s3,provider=Other,env_auth=true,endpoint=$S3_ENDPOINT_URL:projet-dpe
```

## 5. Lire un fichier en Python

```python
import os
import pandas as pd

S3 = {"client_kwargs": {"endpoint_url": os.environ["S3_ENDPOINT_URL"]}}
df = pd.read_parquet("s3://projet-dpe/croisement_site_annee.parquet", storage_options=S3)
print(df.shape)   # (7150, 12)
```

## Si ça ne marche pas

| Message | Cause | Solution |
|---|---|---|
| `SignatureDoesNotMatch` | secret mal copié | le recopier, sans espace |
| `InvalidAccessKeyId` | clé mal copiée | la recopier |
| pas de réponse | vous n'êtes pas sur datalab ou services | se connecter d'abord à une VM |
| `NoCredentialsError` | étape 2 oubliée dans ce terminal | refaire les `export` |

Les données se lisent librement. Avant d'écrire ou de supprimer un fichier dans `projet-dpe`, prévenir l'équipe.
