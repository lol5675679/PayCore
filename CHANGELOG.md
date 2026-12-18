# Änderungsnachweis · A1

[Projektplan](doc/PayCore_Projektplan_A1.pdf) · [Testprotokoll](tests/REFERENZTESTS.md)

## 18.12.2026 · Projektplanung und Referenztests

Die Abgabefassung bündelt die gemeinsam zu prüfenden Planunterlagen. Die Zuordnung beschreibt, wer welchen Entwurf fachlich verantwortet und im Gespräch erläutert. Der gemeinsame Upload dokumentiert keine getrennten persönlichen Implementierungen.

| Zuständigkeit | Im Plan dokumentiert | Story und Nachweis |
|---|---|---|
| Vladan Ristic | Zeitplanung und Profilwechsel mit Adresshistorie, Kinderanteil und Unterscheidung von Such- und Lesefehler | P01–P05 · S. 6–10 und 20–21 · [TP01–04](tests/test_personal.py) |
| Vitorovic | Verknüpfung von Profil, Vertrag und Tarif, Monatsgrenzen und konkurrierende Wechsel | V01–V05 · S. 13 und 22–23 · [TV01–04](tests/test_vertrag.py) |
| Ivan Strainovic | Monatssicht für die PV, Beitragsstrategien, Rechenweg und Korrekturlauf | L01–L05 · S. 14 und 24–25 · [TL01–04](tests/test_lohn.py) |
| Rajkovic | Rollen, Archivzugriff, Freigabe des PDF-Belegs sowie Jahres- und Betriebssummen | A01–A05 · S. 17–19 und 26–27 · [TA01–04](tests/test_ausgabe.py) |

**Gemeinsamer Stand.** Das Team plant eine einheitliche Auswahl der historischen Daten und eine gemeinsame Transaktionsgrenze je Änderung. API, Datenbank und Benutzeroberfläche bleiben in der Entwurfsphase. Das fachliche Review, die persönlichen Zeitnachweise und die Abstimmung der GoF-Muster mit den Lehrenden sind offen.

- Der [Teststand 6cfa633](https://github.com/lol5675679/PayCore/commit/6cfa633cf4491cd430b4b7807970af692629ef7c) hält die zusätzlichen Tests und die Messwerte fest. Die Prüfsumme der externen Originalvorlage steht im Testprotokoll.
- Der [Planstand 219a2dd](https://github.com/lol5675679/PayCore/commit/219a2ddb2eb0e77783f4b93afbcd284493caab6c) enthält den Projektplan mit allen Plananlagen und dem Teststand. Die Version der gesamten Abgabe wird über die Commit-ID zum Padlet-Link festgehalten.

**KI-Einsatz und fachliche Prüfung.** ChatGPT unterstützte die Strukturierung des Plans, die Ausarbeitung der Diagramme und die Vorbereitung der Referenztests. Der Entwurf trennt beispielsweise eine fehlende Person von einem Lesefehler und vergleicht bei einem Profilwechsel zwei Monate. Die automatisierten Prüfergebnisse beziehen sich ausschließlich auf die Schulvorlage. Jede Person prüft noch die zugehörigen Grenzfälle, die UML-Beziehungen und die fachlichen Sollwerte und hält anschließend eigene Änderungen mit Datum, Story und Commit fest.
