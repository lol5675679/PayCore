# A1 · Referenztests am Ausgangscode

**Prüfstand vom 18.12.2026** · [Projektplan, S. 20–30](../doc/PayCore_Projektplan_A1.pdf)

Der Stand des Testpakets ist im [Changelog](../CHANGELOG.md) durch die Commit-ID des Test-Uploads gekennzeichnet.

Vor dem Refactoring bestanden alle 37 Referenztests. Zwei gesonderte Prüfungen zeigen Fehler bei der Anlage einer Person und eines Vertrags. Die Tests erfassen, was die unveränderte Unterrichtsvorlage heute leistet. Historisierung, PostgreSQL, Weboberfläche und PDF-Ausgabe sind im Projektplan als spätere Arbeit ausgewiesen.

## 1. Lauf wiederholen

Die Schülervorlage „Wien 2026“ vom 01.12.2026 **lokal** entpacken. Den vollständigen Ordner `Code/` neben `tests/` legen. Der Testlauf liest die Module aus `Code/modules/` und die vorgegebenen Testfälle aus `Code/tests/`. Alle 15 Dateien blieben beim Prüflauf bytegleich mit den Originalen.

SHA-256 der Unterrichts-ZIP  
`40bb0b51507a9db4f4abe0d4947ef8bc02890be4227e804cfc7d2d52518a79cb`

In einer Python-Umgebung mit Tk im Projektordner ausführen. Für die Vollprüfung ist ein grafischer Desktop erforderlich. Alle Personaldaten sind fiktiv. Die Vorlage verwendet SQLite im Speicher oder in einem temporären Verzeichnis.

```bash
python -m pip install -r Code/requirements.txt coverage==7.18.0
python tests/lauf.py
python tests/lauf.py --gui
```

| Prüfgruppe | Befehl ab Projektordner | Ergebnis am 18.12. |
|---|---|---|
| Nur Vorlage mit Fenstern | `python tests/lauf.py vorlage --gui` | 21 von 21 bestanden |
| Ergänzungen aus den vier Fachbereichen | `python tests/lauf.py zusatz` | 16 von 16 bestanden |
| Schnellprüfung ohne die sechs Fenstertests | `python tests/lauf.py` | 31 von 31 bestanden |
| Vollprüfung mit Fenstertests | `python tests/lauf.py --gui` | 37 von 37 bestanden |
| Offene Fehler bei der Anlage | `python tests/fehlernachweis.py` | 2 von 2 fehlgeschlagen, siehe Abschnitt 4 |

Die Vorlage umfasst elf Berechnungstests, vier Prüfungen zu Stammdaten und Demodaten sowie sechs Tk-Fenstertests. Die Schnellprüfung ist eine Teilmenge der Vollprüfung. Die sieben Unterrichtsbeispiele sind Unterfälle einer Testmethode. Die beiden Fehlernachweise zählen separat. Als Testumgebung dienten Linux, Python 3.12.16, SQLite 3.55.0, Tk 9.0, CustomTkinter 5.2.2 und ein virtueller Bildschirm mit X.Org.

## 2. Prüffälle nach Fachbereich

Die Kennung führt zur Methode in der verlinkten Datei. TP02 heißt zum Beispiel `test_tp02_adressaenderung`. Die Stories beschreiben den späteren Anwendungsfall. Die Messung bezieht sich jeweils auf die angegebene Teilfunktion.

### Vladan Ristic · Personal

[Tests Personal](test_personal.py) · PSP 3.2 und 4.1

| ID | Story | Eingabe und Prüfschritt | Soll | Ist |
|---|---|---|---|---|
| TP01 | P01 | Person 41 anlegen und zweite Person mit gleicher ID einfügen | SQLite meldet `IntegrityError`, alle ursprünglichen Felder bleiben erhalten | Erfüllt |
| TP02 | P02, P03 | Adresse 41 ändern, danach IDs 41, 42 und 43 laden | 41 enthält Ölgasse 4, 2/6 in 1010 Wien. 42 bleibt in Graz. 43 liefert eine leere Liste | Erfüllt |
| TP03 | P01 | Geburtsdatum über den Setter auf 29.02.2000, dann 29.02.2001 und 31.12.1949 setzen. Untergrenze der Vorlage prüfen | Schaltjahrwert bleibt nach beiden Fehlern bestehen. 01.01.1950 ist zulässig | Erfüllt |
| TP04 | P04 | 3.750,00 EUR mit je einem halben Familienbonus unter und ab 18 Jahren sowie ohne Bonus berechnen | LSt sinkt von 466,74 auf 354,23 EUR. Auszahlung steigt um 112,51 EUR. SV bleibt gleich | Erfüllt |

TP01 und TP02 sichern die Feldzuordnung bei CS-P1. TP03 trennt eine gültige Änderung vom Fehler FP01 bei der Anlage. TP04 prüft die tatsächliche Wirkung der Kinderanteile auf die Auszahlung. Für CS-P2 bleibt die Unterscheidung zwischen fehlendem Datensatz und beschädigter Zeile beim Lesen offen.

### Vitorovic · Verträge

[Tests Verträge](test_vertrag.py) · PSP 3.3 und 4.2

| ID | Story | Eingabe und Prüfschritt | Soll | Ist |
|---|---|---|---|---|
| TV01 | V01 | Mitarbeiter 81 mit Person 41, Eintritt 01.01.2026 und Gehalt „2500,15“ speichern und laden | Verknüpfung 81 zu 41, Vorname Mia und 2.500,15 EUR bleiben erhalten | Erfüllt |
| TV02 | V01 | Auf fehlende Person 42 verweisen und anschließend gültigen Datensatz zu 41 speichern | Fremdschlüsselfehler, zunächst null Vertragszeilen, danach genau eine gültige Zeile | Erfüllt |
| TV03 | V02 | Gehalt über den Setter auf 3.075 EUR, dann auf −1 EUR ändern | `ValueError` beim zweiten Versuch. Der letzte gültige Betrag bleibt erhalten | Erfüllt |
| TV04 | V01, V04 | 10 und 10,01 Wochenstunden mit fünf Wochen prüfen | Wiener Dienstgeberabgabe wechselt im Lehrmodell von 0 auf 10 EUR | Erfüllt |

TV01 und TV02 sichern Identität, Zuordnung und Centbeträge beim Umbau von CS-V1. TV03 prüft den Setter getrennt vom Fehler FV01 im Konstruktor. Für CS-V2 folgt ein Zeitraumtest mit einem Wechsel zwischen Juni und Juli.

### Ivan Strainovic · Lohnverrechnung

[Tests Lohnverrechnung](test_lohn.py) · PSP 3.4 und 4.3

| ID | Story | Eingabe und Prüfschritt | Soll | Ist |
|---|---|---|---|---|
| TL01 | L01–L04 | Alle sieben Datensätze laden, je acht DG-Felder gegen feste Beträge prüfen. Zusätzlich 3.750 EUR mit 100 EUR Sachbezug rechnen | 56 Feldwerte stimmen. Bei kleinem Sachbezug keine Übernahme, laufende DG-SV 817,36 EUR | Erfüllt |
| TL02 | L04 | Sonderzahlungen von 2.225,00, 2.427,00 und 2.630,00 EUR jeweils an der Grenze und einen Cent darüber vergleichen | DN-SV 314,17 → 336,42, 366,96 → 391,23 und 423,96 → 448,94 EUR. DG-SV mit einheitlich 20,48 % separat geprüft | Erfüllt |
| TL03 | L01, V04 | 551,10 und 551,11 EUR prüfen. Für Jänner zusätzlich 1.800 und 100.000 EUR testen | Untergrenze abgewiesen, darüber 466,40 EUR Auszahlung. Jänner-LSt 35,49 und 48.731,08 EUR, DGA jeweils 8 EUR | Erfüllt |
| TL04 | L04 | Bei 8.750 EUR bisherigen Sonderzahlungen die frühere begünstigte Grundlage auf −0,01 oder 8.750,01 EUR setzen | Beide Eingaben ergeben einen `ValueError` zur Grundlage | Erfüllt |

TL01 schützt die Einzelergebnisse beim Aufteilen der langen Berechnung in CS-L1. TL02 und TL03 prüfen die Zweige der Stufenwahl in CS-L2. TL04 muss bei unplausiblen Vorbezügen auch nach dem Umbau abbrechen.

### Rajkovic · Ausgabe

[Tests Ausgabe](test_ausgabe.py) · PSP 3.5 und 4.4

| ID | Story | Eingabe und Prüfschritt | Soll | Ist |
|---|---|---|---|---|
| TA01 | A01, A02 | Vorschautext für Fall 7 abrufen | 11/2026, SZ-SV 810,83 EUR, SZ-LSt 37,32 EUR und Auszahlung 5.541,57 EUR erscheinen gemeinsam | Erfüllt |
| TA02 | A04 | DG-Zeilen für Fall 6 lesen | Laufende DG-SV 796,13 EUR, DG-SV der SZ 768,00 EUR, DGA 10,00 EUR und Aufwand 9.718,38 EUR | Erfüllt |
| TA03 | A01 | Ausgewählte ID 81 wird beim Laden nicht mehr gefunden | Alte Vorschau gelöscht, verständlicher Hinweis, keine Auszahlung und schreibgeschütztes Textfeld | Erfüllt |
| TA04 | A01, P05 | Mitarbeiter 81 mit Eingaben aus Fall 1 auswählen | Richtiger Name, 1.928,97 EUR und Hinweis auf die ungespeicherte Vorschau. Feld anschließend gesperrt | Erfüllt |

TA01 und TA02 prüfen die fachlichen Beträge im Vorschautext, TA03 und TA04 den Umgang mit der ausgewählten Person. Für die Analyse von CS-A1 und CS-A2 dienen nachgebildete Bedienelemente. TA04 verwendet die echte Berechnung. Rollenrechte und Belegabruf sind später mit getrennten Konten zu prüfen.

## 3. Sieben gemeinsame Vergleichsfälle

Die Originalmethode `test_sieben_folienbeispiele` liest aus `Code/tests/referenzfaelle_2026.json` die Eingaben und prüft 39 Sollfelder. TL01 ergänzt pro Fall acht feste Dienstgeberwerte, insgesamt 56 Felder. Diese Werte wurden aus den Annahmen der Unterrichtsvorlage abgeleitet. Die Tests rechnen mit 38,5 Wochenstunden und KV-Teiler 143. Geldbeträge stehen in Euro. Juni und November 2026 haben im Modell jeweils fünf Wochen für die Wiener Dienstgeberabgabe.

| Fall · Story | Monat | Grundgehalt und Besonderheit | Auszahlung Soll | Auszahlung Ist | DG-Aufwand Soll | DG-Aufwand Ist |
|---|---|---|---:|---:|---:|---:|
| 1 · P05, L01 | 06/2026 | 2.500,00 · Pendlerpauschale 58, Pendlereuro 12 | 1.928,97 | 1.928,97 | 3.255,50 | 3.255,50 |
| 2 · P04, L01 | 06/2026 | 3.750,00 · Kind unter 18, voller Bonus, Freibetrag 119 | 2.851,03 | 2.851,03 | 4.878,26 | 4.878,26 |
| 3 · P04, L03 | 06/2026 | 3.750,00 · Sachbezug 974,53, Kind ab 18, Freibetrag 119 | 2.290,15 | 2.290,15 | 5.225,35 | 5.225,35 |
| 4 · L02 | 06/2026 | 2.900,00 · 15 Überstunden zu 50 % | 2.418,18 | 2.418,18 | 4.367,14 | 4.367,14 |
| 5 · L02 | 06/2026 | 2.350,00 · acht Stunden zu 50 %, eine bestätigte Sonntagsstunde zu 100 % | 1.970,50 | 1.970,50 | 3.359,38 | 3.359,38 |
| 6 · L04, A04 | 06/2026 | 3.750,00 · Urlaubsbeihilfe 3.750, Jahressechstel 7.500, ein Kind | 5.811,51 | 5.811,51 | 9.718,38 | 9.718,38 |
| 7 · L04, A02 | 11/2026 | 4.750,00 · Weihnachtsgeld 4.750, bisherige Sonderzahlungen 8.750, E-Card | 5.541,57 | 5.541,57 | 12.307,28 | 12.307,28 |

Das [Rechenprotokoll](REFERENZEN.md) enthält alle Zwischenschritte, die Rundungsregeln, die Dienstgeberabgaben je Fall und die Foliennummern. Bei Fall 6 ergeben fünf Wochen 9.718,38 Euro DG-Aufwand. Der getrennte Test der Unterrichtsvorlage setzt vier Wochen an. Dadurch sinkt der Aufwand um 2,00 auf 9.716,38 Euro. Ein Cent Differenz zum jeweils erwarteten Betrag löst einen Fehler aus.

## 4. Zwei offene Fehler der Vorlage

Die [Fehlernachweise](fehlernachweis.py) prüfen den Konstruktor direkt. Beide erwarten die Ausnahme `ValueError`. Die Vorlage lässt beide Eingaben durch. Der getrennte Aufruf liefert daher zweimal `ValueError not raised` und Rückgabewert 1.

| ID · Story | Prüfschritt und Fundstelle in `Code/modules/` | Soll | Ist am 18.12. | Nach der Korrektur |
|---|---|---|---|---|
| FP01 · P01 | Person 41 mit 31.02.1999 anlegen. `person.py`, Z. 103, 114–119 | Unmögliches Datum zurückweisen | Objekt übernimmt 31.02.1999 | Anlage und Änderung müssen dieselbe Datumsprüfung verwenden. TP03 muss weiterhin bestehen. |
| FV01 · V01 | Vertrag für Mitarbeiter 81 mit −1 Euro anlegen. `employee.py`, Z. 103–106, 112–117 | Negatives Gehalt zurückweisen | Objekt übernimmt −1 | Anlage und Änderung müssen dieselbe Gehaltsprüfung verwenden. TV03 muss weiterhin bestehen. |

Der Befund betrifft die aufgerufenen Konstruktoren. Für jeden Eingabeweg der Oberfläche ist eine eigene Prüfung erforderlich.

## 5. Abdeckung und späterer Vergleich

Für beide Messungen wurden nur die sechs Python-Dateien aus `Code/modules/` berücksichtigt. Die Fenstertests laufen in beiden Gruppen. Die kombinierte Quote setzt die Summe der erreichten Anweisungen und Verzweigungen ins Verhältnis zur Zahl aller Anweisungen und Verzweigungen.

```bash
python -m coverage run --source=Code/modules --branch tests/lauf.py vorlage --gui
python -m coverage report -m --precision=2
python -m coverage run --source=Code/modules --branch tests/lauf.py alle --gui
python -m coverage report -m --precision=2
```

| Modul | 21 Tests | 37 Tests | Anweisungen bei 37 Tests | Zweige bei 37 Tests |
|---|---:|---:|---:|---:|
| `person.py` | 75,00 % | 80,43 % | 64/78 | 10/14 |
| `employee.py` | 81,48 % | 87,65 % | 60/67 | 11/14 |
| `Abrechnung.py` | 93,68 % | 98,14 % | 189/193 | 75/76 |
| `gui.py` | 61,91 % | 62,34 % | 237/356 | 56/114 |
| `dbms.py` | 53,93 % | 57,30 % | 90/164 | 12/14 |
| `__init__.py` | 100,00 % | 100,00 % | 1/1 | 0/0 |
| **Gesamt** | **71,04 %** | **73,79 %** | **641/859** | **164/232** |

Die 16 zusätzlichen Methoden erreichten 18 weitere Anweisungen und 12 weitere Zweige. Das entspricht einem Zuwachs von 2,75 Prozentpunkten. In `gui.py` bleiben 58 von 114 Zweigen offen. Besonders wichtig sind dort weitere Fehlerfälle bei der Auswahl und beim Speichern. Bei CS-DB ist ein abgebrochener Schreibvorgang mit anschließender Prüfung des unveränderten Datenstands ein eigenes Integrationsziel.

**Regeln für den Vorher-Nachher-Vergleich**

1. Ausgangsstand und neuen Commit mit Datum und Story im Prüflauf festhalten. Jeweils dieselben sieben Eingaben verwenden. Bei einer geänderten Signatur ausschließlich den Testaufruf anpassen.
2. Alle 39 vorgegebenen und 56 ergänzten Felder vergleichen. Bei Abweichungen Test-ID, erstes abweichendes Feld, Soll, Ist und Differenz festhalten. Ein reines Refactoring muss die Werte unverändert lassen.
3. FP01 und FV01 nach einer fachlichen Korrektur separat erneut prüfen. Erst nach bestandener Prüfung in den regulären Lauf aufnehmen. Eine höhere Testabdeckung allein genügt für die Abnahme nicht.
4. Bei der späteren Integration die gültigen Monatsstände, den Abruf des alten Belegs und den Schutz fremder Konten prüfen. Für jeden Durchlauf Voraussetzungen, Schritte, Testperson, Commit sowie Soll und Ist protokollieren.

Grundlage sind die Projektbeschreibung 2026/27, S. 5–9, die Unterrichtsfolien „Lohnverrechnung Wien 2026“, Fälle 1–7, sowie die Eingaben und Rechenannahmen der Schülervorlage in `Code/README.txt` und `Code/tests/referenzfaelle_2026.json`.
