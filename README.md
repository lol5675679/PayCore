# PayCore · A1 Projektplanung und Entwurf

**18. Dezember 2026** · Lohnverrechnung Wien 2026 · Betriebsinformatik 2026/27

[**Projektplan öffnen (PDF, 30 Seiten)**](doc/PayCore_Projektplan_A1.pdf) · [Word-Fassung](doc/PayCore_Projektplan_A1.docx) · [Referenztests und Messwerte](tests/REFERENZTESTS.md) · [Änderungsnachweis](CHANGELOG.md)

Wie bleibt ein Juni-Beleg korrekt, wenn sich im Juli Adresse und Bezug ändern? Der Projektplan verfolgt diese Frage von der Personenverwaltung über die Vertragsauswahl und die Abrechnung bis zum archivierten Beleg. Die vier Bereiche arbeiten am selben Beispiel mit fiktiven Daten.

## Stand der ersten Abgabe

| Fach | Nachweis | Stelle im Projektplan |
|---|---|---|
| SWP | Auftrag und Abgrenzung, Zuständigkeiten, Zusammenarbeit, 25 Arbeitspakete, Gantt, Meilensteine, Reserve und Risiken | S. 3–11 |
| SWP und OOP | Architektur, ER-Diagramm, PostgreSQL, Verbindungspool, Monatssichten und Schnittstellenverträge | S. 12–16 |
| WEB | Drei Rollen mit erlaubten und gesperrten Aktionen, verbindlicher Styleguide und vier Maskenentwürfe | S. 17–19 |
| OOP je Person | Je zwei Code Smells mit Fundstellen und UML, je zwei begründete GoF-Muster, Klassen-, Sequenz- und Aktivitätsdiagramm sowie fünf User Stories mit Akzeptanzkriterien | S. 20–27 |
| OOP im Team | Gemeinsames Datenbankproblem, Testauswahl, Coverage und sieben Wiener Referenzfälle | S. 28–30 |

Zum Plan gehören der [Wochenplan je Person](doc/Wochenplan.csv), die [80 Einzelaufgaben der vier Masken](doc/Maskenschritte.csv), das [Relationenschema mit Prüfregeln](doc/RELATIONEN.md) und die [20 REST- und fünf internen Schnittstellen mit Beispielen](doc/SCHNITTSTELLEN.md).

## Vier Beiträge zum Feedback am 21. Dezember

Für die Vorstellung sind je zwei Minuten und zwei Minuten für Rückfragen vorgesehen. Die Namen bezeichnen die fachliche Zuständigkeit. Pro Person verbindet ein Beispiel die Planung mit einer Prüfung am Ausgangscode.

| Bereich | Seiten | Frage für die Vorstellung | Referenztest |
|---|---|---|---|
| Vladan Ristic · Personal | 20–21 | Wie bleibt die Juni-Adresse erhalten? Was unterscheidet eine fehlende von einer leeren Kinderliste? | [TP02 und TP04](tests/test_personal.py) |
| Vitorovic · Verträge | 22–23 | Welcher Vertrag gilt am 1. Juli? Was passiert bei zwei gleichzeitigen Wechseln? | [TV01 und TV03](tests/test_vertrag.py) |
| Ivan Strainovic · Lohn | 24–25 | Wie erkennt die geplante Monatssicht eine Lücke? Wann ändert ein Cent den SV-Satz? | [TL01 und TL02](tests/test_lohn.py) |
| Rajkovic · Ausgabe | 26–27 | Wann muss eine Vorschau verschwinden? Wer darf den Juni-Beleg herunterladen? | [TA01 und TA04](tests/test_ausgabe.py) |

## Was bereits geprüft ist

Die unveränderte Schülervorlage „Wien 2026“ ist die gemeinsame Testgrundlage. **37 von 37 Referenztests** bestanden einschließlich sechs Fenstertests. Die kombinierte Abdeckung der Anweisungen und Zweige steigt mit den 16 Ergänzungen von 71,04 % auf 73,79 %. Die separaten Fehlerfälle FP01 und FV01 zeigen, dass die Konstruktoren ein ungültiges Geburtsdatum und ein negatives Gehalt zulassen. Die späteren Korrekturen müssen diese Eingaben abweisen.

Für eine Wiederholung den Ordner `Code/` aus der bereitgestellten Schulvorlage lokal neben `tests/` entpacken. Er wird separat benötigt und vom Git-Upload ausgenommen. Mit Python 3.12 und Tk im Projektordner ausführen.

```bash
python -m pip install -r Code/requirements.txt coverage==7.18.0
python tests/lauf.py --gui
```

Ohne grafische Sitzung führt `python tests/lauf.py` die 31 Tests ohne Fenster aus. Die Tests legen fiktive Daten selbst an. [Prüfprotokoll und Vorher-Nachher-Vergleich](tests/REFERENZTESTS.md) · [Sollwerte aller sieben Fälle](tests/REFERENZEN.md)

## Was noch offen ist

Alle 20 User Stories sind geplant. Die vier Masken, die PostgreSQL-Datenbank und die API liegen als Entwürfe vor. Für A1 sind 44 von 48 Personen-UE verplant. Tatsächliche Teamzeiten sind noch offen. Die Termine am 18.12. für den Plan und am 21.12. für Padlet und Feedback sind getrennt berücksichtigt. Als Nächstes prüft jede Person ihre Entwurfsentscheidungen mit dem Team und bespricht die Muster im OOP-Feedback. Der bedienbare React-Entwurf folgt für den Pitch am 14.01.2027, der erste durchgängige Monatslauf für A3.
