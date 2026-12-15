import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from infrastructure.quality.check import REQUIRED, check_file, require_valid, validate

BASE = Path(__file__).parent
EXAMPLES = BASE / "examples"
ROW = dict(site="S01", annee=2025, logements_enedis=20, logements_dpe=10,
           couverture=0.5, kwh_mesure=3100, kwh_elec_dpe=2900,
           part_chauffage_elec=0.8, etiquette="C")


class QualityTests(unittest.TestCase):
    def test_examples(self):
        before = check_file(EXAMPLES / "avant.csv")
        self.assertEqual((before.rows, before.rejected, len(before.errors)), (4, 3, 3))
        self.assertEqual([x["ligne"] for x in before.examples], [2, 3, 4])
        after = check_file(EXAMPLES / "apres.csv")
        self.assertTrue(after.ok)
        self.assertEqual(after.rows, 3)

    def test_distinct_years(self):
        self.assertTrue(validate([ROW, dict(ROW, annee=2024)], REQUIRED).ok)

    def test_duplicate_key_even_if_values_differ(self):
        changed = dict(ROW, site=" S01 ", annee="2025.0", kwh_mesure=1800)
        report = validate([ROW, changed], REQUIRED)
        self.assertEqual(report.errors, {"Doublon site et année": 1})

    def test_coverage_boundaries(self):
        for count in (5, 24):
            row = dict(ROW, logements_dpe=count, couverture=count / 20)
            self.assertTrue(validate([row], REQUIRED).ok)
        for count in (4, 25):
            row = dict(ROW, logements_dpe=count, couverture=count / 20)
            self.assertFalse(validate([row], REQUIRED).ok)

    def test_minimum_diagnoses_independent_of_ratio(self):
        row = dict(ROW, logements_enedis=10, logements_dpe=4, couverture=0.4)
        self.assertFalse(validate([row], REQUIRED).ok)

    def test_invalid_values(self):
        for column, value in [
            ("site", " "), ("annee", "2024.5"), ("logements_enedis", 0),
            ("logements_dpe", 8.5), ("couverture", 50), ("couverture", "NaN"),
            ("kwh_mesure", 0), ("kwh_mesure", "inf"), ("kwh_elec_dpe", -1),
            ("part_chauffage_elec", 1.01), ("etiquette", "H"), ("etiquette", "AB"),
        ]:
            with self.subTest(column=column, value=value):
                row = {**ROW, column: value}
                self.assertFalse(validate([row], REQUIRED).ok)

    def test_missing_values(self):
        for column in REQUIRED:
            with self.subTest(column=column):
                self.assertFalse(validate([{**ROW, column: None}], REQUIRED).ok)

    def test_big_gap_is_not_a_data_error(self):
        self.assertTrue(validate([dict(ROW, kwh_elec_dpe=0, kwh_mesure=4500)], REQUIRED).ok)

    def test_empty_or_invalid_schema(self):
        self.assertFalse(validate([], REQUIRED).ok)
        self.assertFalse(validate([ROW], REQUIRED[:-1]).ok)
        self.assertFalse(validate([ROW], (*REQUIRED, "site")).ok)
        self.assertTrue(validate([dict(ROW, extra=5)], (*REQUIRED, "extra")).ok)

    def test_bounded_examples_and_full_counts(self):
        report = validate([ROW] * 51, REQUIRED)
        self.assertEqual(report.rejected, 50)
        self.assertEqual(len(report.examples), 10)

    def test_dataframe_stops_publication(self):
        frame = Mock(columns=list(REQUIRED))
        frame.to_dict.return_value = [ROW, ROW]
        publish = Mock()
        with self.assertRaisesRegex(ValueError, "Doublon"):
            require_valid(frame)
            publish(frame)
        publish.assert_not_called()
        frame.to_dict.return_value = [ROW]
        self.assertTrue(require_valid(frame).ok)
        frame.to_dict.assert_called_with(orient="records")

    def test_exit_codes(self):
        for name, code in [("avant.csv", 1), ("apres.csv", 0), ("absent.csv", 2)]:
            proc = subprocess.run([sys.executable, "-X", "utf8", str(BASE / "check.py"),
                                   str(EXAMPLES / name)], capture_output=True)
            self.assertEqual(proc.returncode, code, proc.stderr)
            if code != 2:
                self.assertIn("statut", json.loads(proc.stdout))

    @unittest.skipUnless(importlib.util.find_spec("pyarrow"), "pyarrow facultatif en local")
    def test_parquet(self):
        import pyarrow as pa
        import pyarrow.parquet as pq

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sites.parquet"
            for rows, ok in [([ROW], True), ([ROW, ROW], False)]:
                pq.write_table(pa.Table.from_pylist(rows), path, row_group_size=1)
                self.assertEqual(check_file(path).ok, ok)

    @unittest.skipUnless(importlib.util.find_spec("pandas"), "pandas facultatif en local")
    def test_pandas(self):
        import pandas as pd

        self.assertTrue(require_valid(pd.read_csv(EXAMPLES / "apres.csv")).ok)
        with self.assertRaises(ValueError):
            require_valid(pd.read_csv(EXAMPLES / "avant.csv"))


if __name__ == "__main__":
    unittest.main()
