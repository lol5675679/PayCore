"""T-A | Text und Auswahl der Vorschau, keine echten Fenster und keine PDF-Erzeugung."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from hilfe import faelle, rechne
from modules.gui import MyGUI


class AusgabeText(unittest.TestCase):
    def test_ta01_monat_und_auszahlung(self):
        text = rechne(als_dict=False, **faelle()[7])
        self.assertIn('Wien 11/2026', text)
        self.assertIn('SV Sonderzahlung: 810.83 EUR | LSt Sonderzahlung: 37.32 EUR', text)
        self.assertIn('AUSZAHLUNG inkl. Kostenersatz: 5541.57 EUR', text)

    def test_ta02_dg_detail_und_summe(self):
        text = rechne(als_dict=False, **faelle()[6])
        self.assertIn('DG-SV laufend/SZ: 796.13 / 768.00 EUR', text)
        self.assertIn('Wiener DGA: 10.00 EUR', text)
        self.assertIn('DG-Aufwand ohne Bewertung der Sachleistung: 9718.38 EUR', text)


class Vorschau(unittest.TestCase):
    def setUp(self):
        tabelle = Mock()
        tabelle.selection.return_value = ('zeile',)
        tabelle.item.return_value = {'values': [81]}
        self.fenster = SimpleNamespace(tree={'Lohnverrechnung': tabelle}, db_ms=Mock(),
                                       lv_textbox=Mock(), lv_fields={}, lv_flags={})

    @patch('modules.gui.employee.mitarbeiter.select_specific', return_value=[])
    def test_ta03_veraltete_auswahl(self, suche):
        MyGUI.starte_abrechnung(self.fenster)
        suche.assert_called_once_with(dbms=self.fenster.db_ms, id=81)
        box = self.fenster.lv_textbox
        box.delete.assert_called_once_with('0.0', 'end')
        self.assertIn('nicht mehr vorhanden', box.insert.call_args.args[1])
        self.assertNotIn('AUSZAHLUNG', box.insert.call_args.args[1])
        box.configure.assert_called_with(state='disabled')

    @patch('modules.gui.employee.mitarbeiter.select_specific')
    def test_ta04_vorschau_der_gewaehlten_person(self, suche):
        suche.return_value = [SimpleNamespace(salary=2500, empolyee_ID=81, surname='Muster', name='Mia')]
        for key, wert in dict(monat='6', jahr='2026', stundensatz='38,5',
                              pendlerpauschale='58', pendlereuro='12', dga_wochen='').items():
            feld = Mock()
            feld.get.return_value = wert
            self.fenster.lv_fields[key] = feld
        MyGUI.starte_abrechnung(self.fenster)
        suche.assert_called_once_with(dbms=self.fenster.db_ms, id=81)
        box = self.fenster.lv_textbox
        text = box.insert.call_args.args[1]
        self.assertTrue(text.startswith('81: Muster Mia'))
        self.assertIn('1928.97 EUR', text)
        self.assertIn('nicht gespeichert', text)
        box.configure.assert_called_with(state='disabled')
