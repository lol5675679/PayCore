"""T-V | Der Ausgangscode kennt genau einen aktuellen Stand je Mitarbeiter-ID."""
from decimal import Decimal as D
import sqlite3
import unittest

from hilfe import TestMitDatenbank, rechne
from modules.employee import mitarbeiter


def datensatz(**werte):
    standard = dict(vorname='Mia', nachname='Muster', geburtsdatum='15.02.1996',
                    eintrittsdatum='01.01.2026', gehalt='2500,15', persid=41, ma_id=81)
    return mitarbeiter(**(standard | werte))


class Vertragsdaten(TestMitDatenbank):
    def test_tv01_zuordnung_und_cent(self):
        datensatz().insert(self.db)
        m = mitarbeiter.select_all(self.db)[0]
        self.assertEqual(m.value()[:3], (81, 41, '01.01.2026'))
        self.assertEqual(D(str(m.salary)), D('2500.15'))
        self.assertEqual(m.name, 'Mia')

    def test_tv02_fehlende_person(self):
        with self.assertRaises(sqlite3.IntegrityError):
            datensatz(persid=42).insert(self.db)
        self.assertEqual(self.db.conn.execute('SELECT COUNT(*) FROM MITARBEITER').fetchone()[0], 0)
        datensatz().insert(self.db)
        self.assertEqual(len(mitarbeiter.select_specific(self.db, 81)), 1)


class Vertragsgrenzen(unittest.TestCase):
    def test_tv03_gehaltswechsel_setter(self):
        m = datensatz()
        m.salary = 3075
        with self.assertRaises(ValueError):
            m.salary = -1
        self.assertEqual(m.salary, 3075)

    def test_tv04_wochenstunden_und_dga(self):
        for stunden, erwartung in [('10', '0.00'), ('10.01', '10.00')]:
            with self.subTest(stunden=stunden):
                self.assertEqual(rechne(stundensatz=stunden, dga_wochen=5)['dga'], D(erwartung))
