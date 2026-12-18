# PayCore · Referenzfälle Wien 2026

**A1 · Rechenprotokoll der Ausgangsversion vom 01.12.2026**

Die sieben Fälle stimmen bei allen **39 vorgegebenen Sollfeldern** mit der JSON-Datei überein. Alle sieben Auszahlungen entsprechen den Lösungsfolien. Die ergänzenden Dienstgeberwerte sind eigene Kontrollrechnungen mit den Annahmen der Schulvorlage. Jede Summe lässt sich aus den Einzelposten unten bilden.

Die Prüfung gilt für die lokale Python-Funktion. Die Abnahme von React, API, PostgreSQL, Berechtigungen und PDF-Ausgabe folgt bei der Integration. Alle Beträge stehen in Euro.

## 1. Referenzdaten

Die Fallnummer ist zugleich die Demo-ID in `Code/seed_demo.py`. Der Ausgangstest verwendet 38,5 Wochenstunden, den KV-Teiler 143 sowie Juni 2026, ausgenommen November bei Fall 7. Die Folien legen für die Fälle 1 bis 5 keinen Monat fest. Die Demo speichert das Grundgehalt. Alle weiteren Eingaben stehen in `Code/tests/referenzfaelle_2026.json` oder sind Standardwerte der Rechenfunktion.

| ID | Monat | Grundgehalt | Zusätzliche Eingaben aus dem Unterricht | Folien |
|:--|:--|--:|:--|:--|
| 1 | 06/2026 | 2.500,00 | Kleines Pendlerpauschale für 24 km, voller Anspruch. Monatlich 58,00 Pauschale und 12,00 Pendlereuro. | 20–21 |
| 2 | 06/2026 | 3.750,00 | AVAB für ein Kind, 12 Jahre, voller Familienbonus. Freibetrag laut Bescheid 119,00. | 22–23 |
| 3 | 06/2026 | 3.750,00 | AVAB für ein Kind, 19 Jahre mit Familienbeihilfe, voller Familienbonus. Freibetrag 119,00. Sachbezug 974,53 für Pkw und Parkplatz. | 26–30 |
| 4 | 06/2026 | 2.900,00 | 15 Überstunden mit 50 % Zuschlag. | 35–38 |
| 5 | 06/2026 | 2.350,00 | Acht Überstunden mit 50 % und eine bestätigte Sonntagsüberstunde mit 100 % Zuschlag. | 35–36, 39–40 |
| 6 | 06/2026 | 3.750,00 | AEAB für ein Kind, 8 Jahre, voller Familienbonus und Freibetrag 119,00. Urlaubsbeihilfe 3.750,00. Jahressechstel 7.500,00. Keine früheren Sonderzahlungen. | 45–50 |
| 7 | 11/2026 | 4.750,00 | Weihnachtsgeld 4.750,00. Jahressechstel 9.500,00. Bisherige Sonderzahlungen 8.750,00, bisherige begünstigte Grundlage 7.256,37. E-Card bestätigt. | 51–53, 59 |

**Begriffe.** DN und DG bezeichnen Dienstnehmer und Dienstgeber. SV steht für Sozialversicherung, LSt für Lohnsteuer, BMG für Bemessungsgrundlage, SZ für Sonderzahlung und J/6 für Jahressechstel. AVAB ist der Alleinverdienerabsetzbetrag und AEAB der Alleinerzieherabsetzbetrag. Die Vorlage erfasst beide gemeinsam über `anzahl_Kinder_AVAB`. In Fall 6 bleibt das fachliche Merkmal AEAB erhalten.

## 2. Laufender Bezug und Auszahlung

Der laufende Geldbezug enthält die Überstunden. Der Sachbezug erhöht die SV-BMG in Fall 3. Bei der Auszahlung zählt nur der Geldbezug. In Fall 7 fließt der steuerpflichtige Teil der SZ in die laufende LSt ein.

| ID | Geldbrutto lfd. | SV-BMG lfd. | SV-DN lfd. | LSt-BMG lfd. | LSt lfd. | E-Card | Netto lfd. |
|:--|--:|--:|--:|--:|--:|--:|--:|
| 1 | 2.500,00 | 2.500,00 | 434,25 | 2.007,75 | 136,78 | 0,00 | 1.928,97 |
| 2 | 3.750,00 | 3.750,00 | 687,00 | 2.944,00 | 211,97 | 0,00 | 2.851,03 |
| 3 | 3.750,00 | 4.724,53 | 809,06 | 3.796,47 | 650,79 | 0,00 | 2.290,15 |
| 4 | 3.356,30 | 3.356,30 | 614,87 | 2.589,33 | 323,25 | 0,00 | 2.418,18 |
| 5 | 2.580,02 | 2.580,02 | 448,15 | 2.049,72 | 161,37 | 0,00 | 1.970,50 |
| 6 | 3.750,00 | 3.750,00 | 687,00 | 2.944,00 | 211,97 | 0,00 | 2.851,03 |
| 7 | 4.750,00 | 4.750,00 | 870,20 | 7.170,15 | 2.213,23 | 26,85 | 1.639,72 |

In diesen Fällen bestehen keine zusätzlichen Kostenersätze. Die Auszahlung ergibt sich aus laufendem Netto plus SZ-Netto. Die Differenz ist das Ergebnis der Python-Vorlage abzüglich der Auszahlung laut Folie.

| ID | SZ brutto | SV-DN auf SZ | LSt auf SZ | SZ netto | Auszahlung Soll | Auszahlung Ist | Differenz |
|:--|--:|--:|--:|--:|--:|--:|--:|
| 1 | 0,00 | 0,00 | 0,00 | 0,00 | **1.928,97** | 1.928,97 | 0,00 |
| 2 | 0,00 | 0,00 | 0,00 | 0,00 | **2.851,03** | 2.851,03 | 0,00 |
| 3 | 0,00 | 0,00 | 0,00 | 0,00 | **2.290,15** | 2.290,15 | 0,00 |
| 4 | 0,00 | 0,00 | 0,00 | 0,00 | **2.418,18** | 2.418,18 | 0,00 |
| 5 | 0,00 | 0,00 | 0,00 | 0,00 | **1.970,50** | 1.970,50 | 0,00 |
| 6 | 3.750,00 | 640,13 | 149,39 | 2.960,48 | **5.811,51** | 5.811,51 | 0,00 |
| 7 | 4.750,00 | 810,83 | 37,32 | 3.901,85 | **5.541,57** | 5.541,57 | 0,00 |

## 3. Fachliche Kontrollpunkte

1. **Pendeln.** 2.500,00 × 17,37 % ergibt 434,25 SV. 2.500,00 − 434,25 − 58,00 ergibt 2.007,75 LSt-BMG. Nach 30 % Tarif und Abzug von 453,55 bleiben gerundet 148,78. Der Pendlereuro von 24 × 6 / 12 reduziert die Steuer auf 136,78.
2. **Kind und Freibetrag.** 3.750,00 − 687,00 − 119,00 ergibt 2.944,00 LSt-BMG. Von der Tarifsteuer 429,65 gehen 51,00 AVAB und 166,68 Familienbonus ab. Das ergibt 211,97.
3. **Sachbezug.** Der Pkw kostet 50.000,00. Bei 2 % und Deckel 960,00 ergeben sich mit 14,53 für den Parkplatz 974,53. Die Vorlage erwartet diesen bereits bewerteten Betrag. Hauptbeiträge von 806,48 übersteigen 20 % des Geldbezugs um 56,48. Der DG übernimmt die Differenz. Der DN trägt 750,00 plus 59,06 Nebenbeiträge. Für die LSt gelten 51,00 AVAB und 58,34 Familienbonus.
4. **Überstunden.** 2.900,00 / 143 ergibt gerundet 20,28 pro Stunde. 15 Stunden ergeben 304,20 Grundlohn plus 152,10 Zuschlag. Der Zuschlag bleibt laut Beispiel steuerfrei und zählt zur SV-BMG.
5. **Sonntag.** 2.350,00 / 143 ergibt gerundet 16,43. Neun Stunden Grundlohn ergeben 147,87. 65,72 plus 16,43 Zuschläge ergeben 82,15 steuerfrei. Ohne Bestätigung der Sonntagsstunde verwirft die Vorlage den 100-%-Fall.
6. **Urlaubsbeihilfe.** 22.500,00 / 6 × 2 ergibt 7.500,00 J/6. Für die SZ verbleiben nach 640,13 SV und dem jährlichen Freibetrag von 620,00 noch 2.489,87. Davon ergeben 6 % gerundet 149,39 LSt. Das laufende Netto entspricht Fall 2.
7. **Weihnachtsgeld.** Nach 8.750,00 früheren SZ bleiben 5.110,00 an SV-Höchstgrundlage und 750,00 im J/6. Von 810,83 SZ-SV entfallen 128,03 auf das J/6 und 682,80 auf den Überhang. Der jährliche Freibetrag ist verbraucht. Die zusätzliche laufende BMG beträgt 4.000,00 − 682,80 = 3.317,20. Damit ergeben 4.750,00 − 870,20 − 26,85 + 3.317,20 genau 7.170,15. Die frühere begünstigte Grundlage von 7.256,37 steht nach SV und vor Abzug des Freibetrags in der JSON-Datei.

## 4. Dienstgeberkosten

Die sieben Unterrichtslösungen enthalten keine vollständigen DG-Summen. Für den Regressionstest gelten folgende abgeleitete Vergleichswerte. Die SV des DG beträgt im Modell laufend 21,23 % und auf die SZ 20,48 %. Fall 3 enthält bereits die Übernahme von 56,48 in der laufenden DG-SV.

Die Grundlage für betriebliche Vorsorge (BV, 1,53 %), Dienstgeberbeitrag (DB, 3,70 %), Zuschlag zum DB (DZ, 0,36 %) und Kommunalsteuer (KommSt, 3 %) umfasst laufendes Geldbrutto, Sachbezug und SZ. Die Vorlage verwendet für diese vier Abgaben die ungekürzte Grundlage. Die BV-Pflicht ist bestätigt.

| ID | Grundlage | SV-DG lfd. | SV-DG SZ | BV | DB | DZ | KommSt |
|:--|--:|--:|--:|--:|--:|--:|--:|
| 1 | 2.500,00 | 530,75 | 0,00 | 38,25 | 92,50 | 9,00 | 75,00 |
| 2 | 3.750,00 | 796,13 | 0,00 | 57,38 | 138,75 | 13,50 | 112,50 |
| 3 | 4.724,53 | 1.059,50 | 0,00 | 72,29 | 174,81 | 17,01 | 141,74 |
| 4 | 3.356,30 | 712,54 | 0,00 | 51,35 | 124,18 | 12,08 | 100,69 |
| 5 | 2.580,02 | 547,74 | 0,00 | 39,47 | 95,46 | 9,29 | 77,40 |
| 6 | 7.500,00 | 796,13 | 768,00 | 114,75 | 277,50 | 27,00 | 225,00 |
| 7 | 9.500,00 | 1.008,43 | 972,80 | 145,35 | 351,50 | 34,20 | 285,00 |

Die Wiener Dienstgeberabgabe (DGA) wird in diesen Testfällen mit fünf Wochen zu je 2,00 angesetzt. Die Vorlage zählt im Juni und November 2026 jeweils fünf Montage. Das ist eine Lehrannahme für die durchgehende Beschäftigung. Bei Ein- oder Austritt ist eine eigene Zuordnung erforderlich.

| ID | Geldbrutto inkl. SZ | DGA | Nebenkosten inkl. DGA | DG gesamt |
|:--|--:|--:|--:|--:|
| 1 | 2.500,00 | 10,00 | 755,50 | **3.255,50** |
| 2 | 3.750,00 | 10,00 | 1.128,26 | **4.878,26** |
| 3 | 3.750,00 | 10,00 | 1.475,35 | **5.225,35** |
| 4 | 3.356,30 | 10,00 | 1.010,84 | **4.367,14** |
| 5 | 2.580,02 | 10,00 | 779,36 | **3.359,38** |
| 6 | 7.500,00 | 10,00 | 2.218,38 | **9.718,38** |
| 7 | 9.500,00 | 10,00 | 2.807,28 | **12.307,28** |

**Zwei Vergleichsfallen.** Beim DG-Gesamtaufwand von Fall 3 bleibt der Sachwert selbst außen vor. Seine Abgaben sind enthalten. Der separate Test `test_dg_abgaben_mit_sonderzahlung` setzt bei den Bruttowerten von Fall 6 explizit vier Wochen an. Mit 8,00 DGA sinkt der DG-Aufwand daher um 2,00 auf 9.716,38.

## 5. Rundung und Wiederholung

- Die Vorlage verwendet `Decimal` und `ROUND_HALF_UP` auf zwei Nachkommastellen. Bei Fall 6 werden aus 640,125 daher 640,13. Ein Cent Abweichung führt zu einem fehlgeschlagenen Vergleich.
- Zuerst wird der Stundengrundlohn gerundet, danach jede Grundlohn- und Zuschlagssumme. Bei der Sachbezugsgrenze werden Haupt- und Nebenbeiträge getrennt gerundet.
- Bei der SZ wird die gerundete SV anteilig auf das J/6 und den Überhang verteilt. Der Restcent verbleibt beim Tarifteil. Die SZ-Steuer ist die Differenz der gerundeten kumulierten Steuerbeträge vor und nach der Zahlung.
- Jede DG-Abgabe wird vor der Summenbildung auf Cent gerundet. Die SV-Grenzen von 6.930,00 laufend pro Monat und 13.860,00 für SZ pro Jahr werden getrennt geführt.

Im Ordner `Code` führt folgender Befehl die Berechnungstests der Vorlage einschließlich aller sieben Unterfälle aus.

```bash
python -m unittest discover -s tests -p "test_abrechnung.py" -v
```

Für den Vorher-Nachher-Vergleich bleiben Eingaben und Sollwerte unverändert. Nach dem Umbau werden mit demselben Datenstand zusätzlich die gespeicherte Abrechnung, die React-Anzeige und die für die jeweilige Rolle sichtbaren PDF-Positionen verglichen. Das Protokoll erfasst Fall, Version, Eingaben, Soll, Ist und Differenz. Bei einer fachlich bestätigten Korrektur werden alter Befund, Begründung und neuer Sollwert getrennt dokumentiert.

## 6. Fundstellen

- **LV_Projektbeschreibung_2026_2027.pdf**, S. 3, 5 und 8. Verbindlicher Umfang, Trennung von Refactoring und Korrekturen, Testverfahren.
- **Lohnverrechnung_Wien_2026.pdf**, Folien 8–10, 15–21, 22–23, 26–30, 35–40, 45–53 und 56–59. Eingaben, Lösungen und Beitragssätze.
- **Personalverrechnung für die Praxis – Aktuelles 2026**, S. 2, Wiener Tabelle. SV-Grenzen und Beitragssätze, Absetzbeträge sowie Effektivtarif.
- **Abrechnungsformular.pdf**, S. 1. Gliederung für die händische Kontrolle von laufenden Bezügen, SV, SZ, J/6 und Auszahlung.
- **Schülervorlage Wien 2026**, `Code/README.txt`, `Code/tests/referenzfaelle_2026.json`, `Code/tests/test_abrechnung.py` und `Code/modules/Abrechnung.py`, Z. 139–170, 172–206 und 208–261. Standardwerte, Rechenreihenfolge und Grenzen der Unterrichtsvorlage.
