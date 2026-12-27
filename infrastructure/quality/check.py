"""Contrôle du résultat croisement_site_annee avant publication dans PostgreSQL."""

import argparse
import csv
import json
import math
import sys
from collections import Counter
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED = (
    "site", "annee", "logements_enedis", "logements_dpe", "couverture",
    "kwh_mesure", "kwh_elec_dpe", "part_chauffage_elec", "etiquette",
)
MAX_EXAMPLES = 10


@dataclass
class Report:
    rows: int = 0
    rejected: int = 0
    errors: Counter = field(default_factory=Counter)
    examples: list = field(default_factory=list)

    @property
    def ok(self):
        return not self.errors

    def summary(self):
        return {
            "statut": "ACCEPTÉ" if self.ok else "BLOQUÉ",
            "lignes": self.rows,
            "lignes_en_erreur": self.rejected,
            "erreurs": dict(self.errors),
            "exemples": self.examples,
        }


def integer(value):
    """Accepte aussi les entiers écrits comme 2025.0 par certains exports CSV."""
    try:
        n = Decimal(str(value))
        if n.is_finite() and abs(n) <= 2**63 - 1 and n == n.to_integral_value():
            return int(n)
    except InvalidOperation:
        pass
    return None


def number(value):
    try:
        n = float(value)
        if math.isfinite(n) and not isinstance(value, bool):
            return n
    except (ValueError, TypeError, OverflowError):
        pass
    return None


def validate(rows, columns):
    """Examine tout le lot sans le modifier. Les lignes sont numérotées à partir de 1."""
    report = Report()
    columns = list(columns)
    missing = sorted(set(REQUIRED) - set(columns))
    if missing:
        report.errors["Colonnes absentes : " + ", ".join(missing)] += 1
    if len(set(columns)) != len(columns):
        report.errors["Noms de colonnes en double"] += 1
    if report.errors:
        return report

    seen = set()
    for i, row in enumerate(rows, start=1):
        report.rows += 1
        issues = []
        if None in row:
            issues.append("Champs CSV en trop")
        site = str(row.get("site")).strip()
        year = integer(row.get("annee"))
        if site.lower() in {"", "none", "null", "nan", "<na>"}:
            issues.append("Site manquant")
        elif year is not None:
            key = (site, year)
            if key in seen:
                issues.append("Doublon site et année")
            seen.add(key)
        if year is None or not 1000 <= year <= 9999:
            issues.append("Année invalide")
        if str(row.get("etiquette")) not in tuple("ABCDEFG"):
            issues.append("Étiquette hors A à G")

        enedis = integer(row.get("logements_enedis"))
        dpe = integer(row.get("logements_dpe"))
        coverage = number(row.get("couverture"))
        if enedis is None or enedis <= 0:
            issues.append("Nombre de logements Enedis invalide")
        if dpe is None or dpe < 5:
            issues.append("Moins de 5 logements DPE ou nombre invalide")
        # Seuils du notebook 04, appliqués au ratio réel même si la colonne est arrondie.
        if enedis is not None and enedis > 0 and dpe is not None:
            ratio = dpe / enedis
            if not 0.25 <= ratio <= 1.20:
                issues.append("Couverture hors de 25 à 120 %")
            if coverage is None or not math.isclose(coverage, ratio, abs_tol=1e-6):
                issues.append("Couverture incohérente avec les effectifs")

        measured = number(row.get("kwh_mesure"))
        predicted = number(row.get("kwh_elec_dpe"))
        heating = number(row.get("part_chauffage_elec"))
        if measured is None or measured <= 0:
            issues.append("Consommation mesurée absente ou non positive")
        if predicted is None or predicted < 0:
            issues.append("Estimation électrique absente ou négative")
        if heating is None or not 0 <= heating <= 1:
            issues.append("Part de chauffage électrique hors de 0 à 1")

        if issues:
            report.rejected += 1
            report.errors.update(issues)
            if len(report.examples) < MAX_EXAMPLES:
                report.examples.append({"ligne": i, "motifs": issues})
    if report.rows == 0:
        report.errors["Lot vide"] += 1
    return report


def require_valid(frame):
    """Appeler juste avant l'écriture du DataFrame pandas dans le stockage S3 (SeaweedFS) ou PostgreSQL."""
    report = validate(frame.to_dict(orient="records"), frame.columns)
    if not report.ok:
        raise ValueError(json.dumps(report.summary(), ensure_ascii=False))
    return report


def check_file(path):
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream, strict=True)
            return validate(rows, rows.fieldnames or [])
    if path.suffix.lower() == ".parquet":
        import pyarrow.parquet as pq

        with pq.ParquetFile(path) as source:
            rows = (row for batch in source.iter_batches(columns=list(REQUIRED))
                    for row in batch.to_pylist())
            return validate(rows, source.schema_arrow.names)
    raise ValueError("Format attendu : .csv ou .parquet")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fichier", type=Path)
    args = parser.parse_args()
    try:
        report = check_file(args.fichier)
    except (OSError, ValueError, csv.Error, ImportError) as exc:
        print(f"Lecture impossible : {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report.summary(), ensure_ascii=False, indent=2))
    return 0 if report.ok else 1


if __name__ == "__main__":
    sys.exit(main())
