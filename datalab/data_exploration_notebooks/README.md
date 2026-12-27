# 🗂️ Historique : notebooks du début du projet

> **Ce n'est pas la bonne version.** Ces notebooks sont ceux de la première phase du projet (novembre 2026). On les garde comme **historique** de notre démarche, mais il ne faut plus les utiliser.
>
> ➡️ **La bonne version est dans [`../notebooks`](../notebooks).**

## Ce qu'ils contiennent

| Notebook | Source explorée |
|---|---|
| `eda_simple_01_dpe` | DPE (ADEME) |
| `eda_simple_02_enedis` | Enedis |
| `eda_simple_03_ban` | Base Adresse Nationale |
| `eda_simple_04_bdnb` | BDNB (CSTB) |
| `eda_simple_05_croisement` | premier croisement DPE × Enedis |

Ils travaillent sur des fichiers CSV téléchargés à la main dans un dossier `data/` (non versionné).

## Pourquoi ils ont été remplacés

Le premier croisement reliait Enedis et le DPE par adresse texte. Il comptait plusieurs fois le même logement, ne tenait pas compte de l'année du DPE et perdait les résidences à plusieurs entrées. La chaîne de [`../notebooks`](../notebooks) corrige ces trois problèmes : un DPE par logement et par année, un mois pivot, et une jointure par immeuble grâce au cadastre.
