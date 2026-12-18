"""Nur fiktive Daten. Die Legacy-Datenbank entsteht je Test neu im Speicher."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Code'))
from modules.Abrechnung import calc_brutto2netto
from modules.dbms import dbms
from modules.person import person
from modules.employee import mitarbeiter


def rechne(**werte):
    standard = dict(monat=6, jahr=2026, stundensatz='38.5', brutto='2500', als_dict=True)
    return calc_brutto2netto(**(standard | werte))


def faelle():
    quelle = Path(__file__).resolve().parents[1] / 'Code' / 'tests' / 'referenzfaelle_2026.json'
    return {f['id']: f['eingaben'] for f in json.loads(quelle.read_text(encoding='utf-8'))}


class TestMitDatenbank(unittest.TestCase):
    def setUp(self):
        self.enterContext(redirect_stdout(io.StringIO()))
        self.db = dbms(':memory:')
        self.addCleanup(self.db.conn.close)
        person.initialize_db_table(self.db)
        mitarbeiter.initialize_db_table(self.db)
        self.p = person('Mia', 'Muster', '15.02.1996', id=41)
        self.p.insert(self.db)
