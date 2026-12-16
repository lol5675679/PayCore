# Änderungen und Beiträge

## A1, Planstand vom 16.12.2026

| Stand | Gegenstand | Nachweis |
|---|---|---|
| a152976 | Schülervorlage Wien 2026 übernommen, 15 Dateien unverändert | [Ausgangscode](Code/) |
| 39b3954 | 16 Referenztests und zwei getrennte Fehlernachweise ergänzt, Entwurf der sieben Tabellen und SQL-Prüfung | [Tests](zusatztests/), [Datenbank](db/) |
| A1-Entwurf | Projektplan, PSP, Termine, 20 Stories, Architektur, GoF-Muster, UI, UML, Verträge und Testnachweise zusammengeführt | [Projektplan](doc/Projektplan.md), [Testprotokoll](doc/TESTS.md) |

## Zuständigkeiten der Vierergruppe

Die Namen bezeichnen die vereinbarten Fachbereiche und die geplante persönliche Überprüfung. Der vorbereitete Stand wurde mit ChatGPT erstellt. Die Vorbereitung erzeugt keine individuellen Leistungsnachweise für die Teammitglieder. Die Kürzel a152976 und 39b3954 verweisen auf die lokale Vergleichshistorie in [Referenzstand.bundle](doc/Referenzstand.bundle).

| Zuständig | Stories | Persönliche Prüfung und spätere Beiträge | Ausgangspunkt |
|---|---|---|---|
| Ristic | P01–P05 | Stammdaten, Anspruchsprüfung und Kontoanlage, Datum bei Neuanlage korrigieren | [TP01–04](zusatztests/test_personal.py), FP01 |
| Vitorovic | V01–V05 | Vertragswechsel und Tarifauswahl, negative Gehälter zurückweisen | [TV01–04](zusatztests/test_vertrag.py), FV01, [SQL-Probe](db/pruefdaten.sql) |
| Strainovic | L01–L05 | Berechnung, Rundung, DG-Nachweise und persistenter Abschluss | [TL01–04](zusatztests/test_lohn.py), [Referenzdaten](doc/REFERENZEN.md) |
| Rajkovic | A01–A05 | Zugang, eigene Belege, PDF-Erzeugung und Auswertungen | [TA01–04](zusatztests/test_ausgabe.py), [Rollen und Ansichten](doc/Projektplan.md) |

## Weiterführung

Jeder tatsächliche Arbeitsschritt erhält Datum, Name, Story-ID, konkrete Änderung, Datei, Testresultat und Git-Commit. Bei gemeinsamen Änderungen die einzelnen Beiträge getrennt aufführen. Bei einem Refactoring beide Git-Stände verlinken und die zugrunde liegenden Tests nennen. Die fachlichen Korrekturen FP01 und FV01 unter eigenen Einträgen führen.

## KI-Dokumentation

ChatGPT unterstützte die Strukturierung der Abgabe, die Auswertung der Vorlage, die Planung, die Formulierung von Stories, die Diagramme, den Datenbankentwurf und die Zusatztests. Die zentrale Entwurfsentscheidung verbindet versionierte Daten mit einem unveränderlichen Snapshot. Die technischen Prüfungen sind in [TESTS.md](doc/TESTS.md) dokumentiert. Persönliche Sichtung, fachliche Nachrechnung der Beispiele 1 und 6 und die Besprechung der Muster mit den OOP-Lehrenden stehen aus. Neue Übernahmen werden mit Zweck, Entscheidung und eigener Prüfung ergänzt.
