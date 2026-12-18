"""Aufruf im Projektordner mit python tests/lauf.py [vorlage|zusatz|alle] [--gui]."""
import argparse
from pathlib import Path
import sys
import unittest

TESTS = Path(__file__).resolve().parent
CODE = TESTS.parent / 'Code'


def main():
    parser = argparse.ArgumentParser(description='PayCore | A1-Referenztests')
    parser.add_argument('gruppe', nargs='?', choices=['vorlage', 'zusatz', 'alle'], default='alle')
    parser.add_argument('--gui', action='store_true', help='Sechs Desktop-Tests der Vorlage einschließen')
    args = parser.parse_args()
    if args.gruppe == 'zusatz' and args.gui:
        parser.error('Die Fenstertests gehören zur Vorlage. Bitte vorlage oder alle wählen.')
    if not (CODE / 'tests' / 'referenzfaelle_2026.json').is_file():
        parser.error('Bitte den Ordner Code/ der Schülervorlage Wien 2026 neben tests/ entpacken.')

    sys.path.insert(0, str(CODE))
    suite = unittest.TestSuite()
    if args.gruppe != 'zusatz':
        dateien = ['test_abrechnung.py', 'test_stammdaten.py']
        if args.gui:
            dateien.append('test_gui.py')
        else:
            print('Schnellprüfung ohne Fenstertests. Für alle sechs Fensterprüfungen --gui angeben.')
        for name in dateien:
            suite.addTests(unittest.TestLoader().discover(str(CODE / 'tests'), pattern=name))
    if args.gruppe != 'vorlage':
        suite.addTests(unittest.TestLoader().discover(str(TESTS), pattern='test_*.py'))

    resultat = unittest.TextTestRunner(verbosity=2).run(suite)
    if resultat.skipped:
        print('Mindestens ein Test wurde ausgelassen. Bitte Abhängigkeiten prüfen.', file=sys.stderr)
    return 0 if resultat.wasSuccessful() and not resultat.skipped and resultat.testsRun > 0 else 1


if __name__ == '__main__':
    sys.exit(main())
