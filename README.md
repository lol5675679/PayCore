# PayCore – Lohnverrechnung Wien 2026

**Projektplanung und Systementwurf für A1 im Schuljahr 2026/27**

[GitHub-Repository PayCore](https://github.com/lol5675679/PayCore)

[Projektplan als PDF](doc/PayCore_Projektplan_A1.pdf) · [Bearbeitbare Word-Version](doc/PayCore_Projektplan_A1.docx) · [Projektplan direkt lesen](doc/Projektplan.md)

## Was in dieser Fassung vorliegt

Die Desktopvorlage für Wien 2026 läuft lokal. Die ergänzten Python-Tests und die SQL-Probe sind getrennt ausführbar. Für das Zielsystem gibt es einen Entwurf mit PostgreSQL, Python-API und React. Die Webanwendung und die produktive Verbindung der Komponenten folgen ab A2 und A3. Die Beispiele enthalten ausschließlich fiktive Daten.

| Fragen zum Stand | Ablage |
|---|---|
| Wer übernimmt welche Aufgabe? | [Plan S. 4–9](doc/PayCore_Projektplan_A1.pdf), [25 Arbeitspakete](doc/Arbeitspakete.csv), [Status](doc/STATUS.md) |
| Welche Funktionen sind abgedeckt? | [20 Stories mit Abnahmekriterien](doc/Abnahme.csv) und [Verträge der Schnittstellen](doc/SCHNITTSTELLEN.md) |
| Wie sehen Architektur, Rollen und Oberfläche aus? | [Abbildungen](doc/abbildungen/), [Plan S. 15–28](doc/Projektplan.md) |
| Was wurde geprüft? | [Testprotokoll](doc/TESTS.md), [Referenzwerte](doc/REFERENZEN.md), [zusätzliche Prüfungen](zusatztests/) |
| Was zeigen wir im Feedback? | [Ablauf und vier Kurzbeiträge](doc/FEEDBACK.md), [Änderungsnachweis](CHANGELOG.md) |

## Lokaler Start der Vorlage

Vorgesehen sind Python 3.11 oder 3.12 mit Tk. Die Prüfung dieses Standes erfolgte mit Python 3.12.16. Unter Windows laufen die folgenden Befehle in PowerShell im Projektverzeichnis. Eine grafische Sitzung ist für die Fenster notwendig.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r Code/requirements.txt coverage==7.18.0
.\.venv\Scripts\python.exe Code/seed_demo.py --db demo_wien.db
.\.venv\Scripts\python.exe Code/main.py --db demo_wien.db
```

Der Seed erzeugt einmalig sieben Personen. Beim nächsten Start nur den letzten Befehl ausführen. Für einen zweiten frischen Datenbestand einen neuen Dateinamen wählen. Unter Linux verweist der Interpreter einer virtuellen Umgebung auf `.venv/bin/python`. Weitere Hinweise stehen in [Code/README.txt](Code/README.txt).

**Bedienprobe.** In der Lohnverrechnung genau Mitarbeiter 1 markieren. Juni 2026, 38,5 Wochenstunden, 58 € Pendlerpauschale und 12 € Pendlereuro verwenden. Mit fünf DGA-Wochen erscheinen 1.928,97 € Auszahlung und 3.255,50 € Dienstgeberaufwand. Die Vorlage speichert den Beleg noch nicht.

## Tests aus der Projektwurzel

Für die nachfolgenden Befehle `python` aus der vorbereiteten Umgebung verwenden. Unter Windows kann dafür der vollständige Pfad `.\.venv\Scripts\python.exe` eingesetzt werden.

```bash
python zusatztests/lauf.py
python -m coverage run --source=Code/modules --branch zusatztests/lauf.py
python -m coverage report -m --precision=2
```

Der erste Aufruf umfasst 31 Tests. Der optionale Aufruf `python zusatztests/lauf.py --gui` führt zusätzlich die sechs ursprünglichen Fenstertests mit Desktop aus. Der getrennte Aufruf `python zusatztests/fehlernachweis.py` reproduziert auf der unveränderten Vorlage zwei bekannte Fehler mit Rückgabewert 1. Erst nach den Korrekturen müssen diese beiden Tests bestehen.

## Entwurf der PostgreSQL-Datenhaltung

In einer **neuen, leeren lokalen Testdatenbank** mit PostgreSQL 17 oder kompatibler Version und verfügbarer Erweiterung `btree_gist` ausführen. Der Datenbankbenutzer braucht die Rechte für Datenbank, Schema und Erweiterung.

```bash
createdb paycore_test
psql -X -v ON_ERROR_STOP=1 -d paycore_test -f db/schema.sql -f db/pruefdaten.sql
```

[Das Schema](db/schema.sql) wird einmal eingespielt. [Die Probe](db/pruefdaten.sql) kann dann separat wiederholt werden. Sie setzt ihre Testdaten mit ROLLBACK zurück. Für den SQL-Test sind die Beträge von Fall 1 fest vorgegeben. Die Python-Berechnung wird in diesem Schritt noch nicht aufgerufen. Der Tarifauszug der Probe gilt ausschließlich für diesen Fall.

## Zusammenarbeit und Abgabe

Das lokale [Git-Bundle zum Teststand](doc/Referenzstand.bundle) ermöglicht die Wiederholung der ursprünglichen Prüfungen mit `git clone --branch teststand doc/Referenzstand.bundle PayCore-Vergleich`. Darin hat der unveränderte Ausgangscode den Commit `a152976`, die Zusatztests und der SQL-Entwurf den Stand `39b3954`. Der Abgabe-Tag ist `a1-2026-12-21`. Vor der Einreichung muss der Tag genau auf die geprüfte Fassung mit Repo-Link zeigen. Jede Person prüft und erläutert die eigenen Änderungen, ergänzt ihren tatsächlichen Beitrag im Changelog und arbeitet unter der eigenen Git-Identität. Das Projekt-ZIP entsteht vom Abgabe-Tag. Die Lehrkräfte benötigen Leserechte für den bei Padlet hinterlegten Link.
