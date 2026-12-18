"""T-L | Fixe Vergleichswerte aus den Unterrichtsdaten, Geld jeweils in EUR."""
from decimal import Decimal as D
import unittest

from hilfe import faelle, rechne


class MengenUndAbgaben(unittest.TestCase):
    def test_tl01_dg_alle_sieben(self):
        # 5 DGA-Wochen bei den Monatsvorgaben (Juni bzw. November 2026).
        # F3 enthält 56,48 EUR übernommene DN-SV bereits in der laufenden DG-SV.
        keys = ('dienstg_sv', 'dienstg_svsonder', 'bv', 'db', 'dz', 'kommst', 'dga', 'dg_gesamt')
        soll = {
            1: '530.75 0.00 38.25 92.50 9.00 75.00 10.00 3255.50',
            2: '796.13 0.00 57.38 138.75 13.50 112.50 10.00 4878.26',
            3: '1059.50 0.00 72.29 174.81 17.01 141.74 10.00 5225.35',
            4: '712.54 0.00 51.35 124.18 12.08 100.69 10.00 4367.14',
            5: '547.74 0.00 39.47 95.46 9.29 77.40 10.00 3359.38',
            6: '796.13 768.00 114.75 277.50 27.00 225.00 10.00 9718.38',
            7: '1008.43 972.80 145.35 351.50 34.20 285.00 10.00 12307.28',
        }
        daten = faelle()
        self.assertEqual(set(daten), set(soll))
        for nr, eingabe in daten.items():
            with self.subTest(fall=nr):
                ist = rechne(**eingabe)
                for key, betrag in zip(keys, soll[nr].split(), strict=True):
                    self.assertEqual(ist[key], D(betrag), key)

        # Ein kleinerer Sachbezug bleibt unter der Übernahmegrenze.
        klein = rechne(brutto='3750', sachbezug='100')
        self.assertEqual(klein['dg_uebernahme'], D('0.00'))
        self.assertEqual(klein['dienstg_sv'], D('817.36'))

    def test_tl02_sz_stufen(self):
        for sz, dn, dg in [
            ('2225.00', '314.17', '455.68'), ('2225.01', '336.42', '455.68'),
            ('2427.00', '366.96', '497.05'), ('2427.01', '391.23', '497.05'),
            ('2630.00', '423.96', '538.62'), ('2630.01', '448.94', '538.63'),
        ]:
            with self.subTest(sonderzahlung=sz):
                ist = rechne(sonderzahlungen=sz, jahressechstel='5000')
                self.assertEqual(ist['svsonder'], D(dn))
                self.assertEqual(ist['dienstg_svsonder'], D(dg))

    def test_tl03_grenze_und_tarifstufen(self):
        with self.assertRaises(ValueError):
            rechne(brutto='551.10')
        ist = rechne(brutto='551.11')
        self.assertEqual((ist['sv'], ist['auszahlung']), (D('84.71'), D('466.40')))

        for brutto, lst_bmg, lst in [('1800', '1523.34', '35.49'), ('100000', '98730.42', '48731.08')]:
            with self.subTest(brutto=brutto):
                tarif = rechne(monat=1, brutto=brutto)
                self.assertEqual(tarif['lst_bmg'], D(lst_bmg))
                self.assertEqual(tarif['lst'], D(lst))
                self.assertEqual(tarif['dga'], D('8.00'))

    def test_tl04_vorbezuege_unplausibel(self):
        for falsch in ('-0.01', '8750.01'):
            with self.subTest(bisherige_sz_lst_bmg=falsch), self.assertRaisesRegex(ValueError, 'Grundlage'):
                rechne(**(faelle()[7] | dict(bisherige_sz_lst_bmg=falsch)))
