"""Zwei offene Korrekturfälle. Auf der unveränderten Vorlage sind beide rot."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Code'))
from modules.person import person
from modules.employee import mitarbeiter


class ValidierungBeimAnlegen(unittest.TestCase):
    def test_fp01_unmoegliches_datum(self):
        with self.assertRaises(ValueError):
            person('Mia', 'Muster', '31.02.1999', id=41)

    def test_fv01_negatives_gehalt(self):
        with self.assertRaises(ValueError):
            mitarbeiter('Mia', 'Muster', '15.02.1996', eintrittsdatum='01.01.2026',
                        gehalt=-1, persid=41, ma_id=81)


if __name__ == '__main__':
    unittest.main(verbosity=2)
