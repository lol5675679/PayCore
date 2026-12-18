"""T-P | Identität, Geburtsdatum und Berechnungsmerkmale."""
from decimal import Decimal as D
import sqlite3
import unittest

from hilfe import TestMitDatenbank, rechne
from modules.person import person


class PersonalDaten(TestMitDatenbank):
    def test_tp01_doppelte_id(self):
        with self.assertRaises(sqlite3.IntegrityError):
            person('Max', 'Beispiel', '20.02.2002', id=41).insert(self.db)
        self.assertEqual([x.value() for x in person.select_all(self.db)], [self.p.value()])

    def test_tp02_adressaenderung(self):
        person('Jan', 'Probe', '18.02.2000', id=42, ort='Graz').insert(self.db)
        neu = (41, 'Muster', 'Mia', '15.02.1996', 'Ölgasse', 4, '2/6', 1010, 'Wien')
        self.p.update(self.db, neu)
        self.assertEqual(person.select_specific(self.db, 41)[0].value(), neu)
        self.assertEqual(person.select_specific(self.db, 42)[0].place, 'Graz')
        self.assertEqual(person.select_specific(self.db, 43), [])


class PersonalMerkmale(unittest.TestCase):
    def test_tp03_geburtsdatum_setter(self):
        p = person('Mia', 'Muster', '15.02.1996', id=41)
        p.birthdate = '29.02.2000'
        for falsch in ['29.02.2001', '31.12.1949']:
            with self.subTest(datum=falsch):
                with self.assertRaises(ValueError):
                    p.birthdate = falsch
                self.assertEqual(p.birthdate, '29.02.2000')
        p.birthdate = '01.01.1950'
        self.assertEqual(p.birthdate, '01.01.1950')

    def test_tp04_halbe_boni(self):
        ohne = rechne(brutto='3750')
        mit = rechne(brutto='3750', anspruch_fabo=True, kinder_u18_halb=1, kinder_ue18_halb=1)
        self.assertEqual(ohne['lst'], D('466.74'))
        self.assertEqual(mit['lst'], D('354.23'))
        self.assertEqual(mit['auszahlung'] - ohne['auszahlung'], D('83.34') + D('29.17'))
        self.assertEqual(mit['sv'], ohne['sv'])
