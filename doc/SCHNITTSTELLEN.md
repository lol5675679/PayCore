# PayCore · Schnittstellenverträge

**A1 · Entwurf vom 18.12.2026 · AP 1.3 · Basis `/api/v1`**

Die folgenden **20 REST-Aufrufe und fünf internen Operationen** beschreiben die geplante Zusammenarbeit zwischen React, Python und PostgreSQL. Alle Anfragen, Antworten und Fehler sind Beispiele mit fiktiven Daten. Die Referenztests in A1 prüfen die unveränderte Unterrichtsvorlage. Die erste durchgängige API-Prüfung ist für A3 vorgesehen.

[Projektplan, S. 15–19](PayCore_Projektplan_A1.pdf) · [Datenmodell und Monatssichten](RELATIONEN.md)

| Bereich | Anbieter und Verantwortung | Nutzende Komponente | Integration |
|:--|:--|:--|:--|
| X1, X3 | Rajkovic · Sitzung und Rollenprüfung | React-Anmeldung und Abmeldung aller Rollen | AP 3.1 |
| X2 | Ristic · Kontenanlage | Admin-Ansicht | AP 3.1 |
| P1–P4, I1 | Vladan Ristic · Personalstamm und Profilstände | PV-Personenmaske, Vertrags- und Laufdienst | AP 3.2, 4.1 |
| V1–V5, I2 | Vitorovic · Vertrag, Tarif und zeitliche Auswahl | PV-Vertragsansicht, Laufdienst | AP 3.3, 4.2 |
| L1–L4, I3, I5 | Ivan Strainovic · Monatsstatus, Rechnung, Abschluss und Revision | PV-Abrechnungsmaske, Berichte | AP 3.4, 4.3 |
| A1–A4, I4 | Rajkovic · Zugriff, PDF und Summen | Mitarbeiterportal und PV-Berichte | AP 3.5, 4.4 |

**Leseschlüssel.** P3 bezeichnet einen Aufruf, P03 die zugehörige User Story und 4.1 das Arbeitspaket. A1 bezeichnet hier den Aufruf für das Monatsdetail. Im Terminplan steht A1 für die erste Abgabe. Die Rollen heißen Administration (ADMIN), Personalverrechnung (PV) und Mitarbeiter (MA). DN und DG bezeichnen Dienstnehmer und Dienstgeber, SV die Sozialversicherung, LSt die Lohnsteuer und SZ die Sonderzahlungen. Der Begriff „Snapshot“ meint die im Lauf gespeicherte Kopie aller abrechnungsrelevanten Daten.

## 1. Gemeinsame Regeln

- Jeder Pfad ergänzt `/api/v1`. Beispielsweise ruft React `GET /api/v1/laeufe/61` auf. JSON-Anfragen und JSON-Antworten verwenden UTF-8 und `application/json`. GET und DELETE übertragen keine Nutzdaten im Anfragekörper. Ein PDF-Erfolg liefert `application/pdf`. HTTP 204 hat keinen Inhalt. Die Beispiele verwenden relative Pfade. `GET`-Anfragen liefern die Eingaben direkt im Pfad und in den Abfrageparametern.
- Alle gezeigten Eingabefelder sind Pflicht, sofern sie nicht ausdrücklich als optional beschrieben werden. Zusätzliche unbekannte Felder führen zu HTTP 422. IDs, Revision und Wochenanzahl sind ganze Zahlen. IDs und Revisionen sind positiv. Boolesche Werte werden als `true` oder `false` übertragen.
- Geldbeträge werden als Dezimalstrings in EUR mit genau zwei Nachkommastellen und Dezimalpunkt übertragen. Stunden, KV-Teiler und Anteile verwenden ebenfalls zwei Stellen. Tarifsätze sind dimensionslose Dezimalstrings, etwa `"0.1737"` für 17,37 %. Python rechnet mit `Decimal`. Die UI zeigt bei `"1928.97"` den Betrag 1.928,97 €.
- `monat` hat das Format `YYYY-MM`, ein Datum `YYYY-MM-DD`. Das Abrechnungsjahr ist 2026. Eine Version gilt ab dem Datum im Feld `ab`. Das Datum in `bis` gehört bereits zum Folgezeitraum. Ein offenes Ende erscheint als `null`. Beide Grenzen liegen auf einem Monatsersten. PostgreSQL speichert den Monat als ersten Kalendertag und Zeitspannen als `daterange` in der Form `[ab,bis)`.
- Nur der Aufruf X1 ist ohne Anmeldung verfügbar. Alle weiteren Routen benötigen die Sitzung aus dem HttpOnly-Cookie. Für Änderungen prüft der Server die Herkunft der Anfrage. Die API bezieht Rolle und Identität der angemeldeten Person ausschließlich aus der Sitzung. Die Kontodaten im Body von X2 beschreiben das neue Konto. `ADMIN` verwaltet Konten, `PV` bearbeitet Fachdaten und `MA` liest ausschließlich eigene Abrechnungen.
- Ungültige Sitzung ergibt 401, fehlende Berechtigung 403, fehlender Datensatz 404, fachlicher Konflikt 409 und Eingabefehler 422. Fehler enthalten ausschließlich `code` und `feld`. React ordnet den Code einer verständlichen Meldung zu. Die Datenbank rollt fehlgeschlagene Schreibvorgänge vollständig zurück. Fehlermeldungen enthalten weder fremde Personendaten noch Passwörter.
- Im Pfad und in der Abfrage stehen IDs als Ziffernfolge. Jeder Abfrageparameter kommt höchstens einmal vor. Schalter haben die Werte `true` oder `false`. Geldbeträge und Stunden dürfen bei der Eingabe nicht negativ sein. Mehr als zwei Nachkommastellen führen vor einer möglichen Rundung zu 422. Für den Vertrag gilt die strengere Regel aus V1.
- Die Beispiele sind getrennte Testfälle. Beim Anlegen ist die jeweilige Zeile zuvor frei. Beim Konflikt existiert sie bereits. Die IDs dienen als feste Vergleichswerte. In der späteren Anwendung vergibt PostgreSQL sie. Konto 41 gehört zu Person 1, Konto 42 zu Person 2.

**Durchgängiger Beispielfall.** Person 1 mit der Personalnummer P0001 erhält im Juni 2026 das Profil 11, den Vertrag 21 und den Wiener Tarif 31. Lauf 61 enthält Revision 1. Die ersten Antworten in A1–A4 zeigen den Stand vor der Korrektur L2. Danach verweisen aktuelle Übersichten für denselben Monat ausschließlich auf Lauf 62. Das Archiv behält Lauf 61.

| Ansicht und Abnahme | Datenquelle und Zeitpunkt | Erwartete Anzeige |
|---|---|---|
| Personal · S. 18 · P02, P03 | P2 findet mit „Must“ die Person 1. P4 liefert nach dem Umzug für Juni weiterhin Profil 11. | P0001, Fall 1 Muster, Testgasse 1, 1200 Wien. Monatlich 58,00 € Pauschale und 12,00 € Pendlereuro. |
| Verträge · S. 18 · V02, V03 | V5 nach dem Wechsel auf Vertrag 22 und vor V4. Ein weiterer V1-Versuch scheitert am 15.07. | Ab 01.07. gelten 2.700,00 €. Der abgelehnte Entwurf über 2.800,00 € bleibt im Formular. |
| Abrechnung · S. 19 · L01, L05 | L4 meldet den offenen Juni. L3 liefert die Vorschau vor L1. Die PV bestätigt fünf DGA-Wochen ohne Überstunden. | „Bereit“, 2.500,00 € brutto, 434,25 € SV, 136,78 € LSt, 1.928,97 € Auszahlung und 3.255,50 € DG-Aufwand. |
| Eigene Bezüge · S. 19 · A01–A03 | A3 für Konto 41 nach L1 und vor L2. A1 und A2 verwenden die Lauf-ID aus der Liste. | Juni, Revision 1, Lauf 61. Ein Monat von zwölf liegt vor. Die Auszahlung beträgt 1.928,97 €. |

**Fehler bei mehreren Ursachen.** Bei geschützten Routen prüft der Server zuerst die Sitzung und die zulässige Rolle. Ein fehlendes oder abgelaufenes Cookie führt zu **401** `{"code":"SITZUNG","feld":"sitzung"}`. Fehlt der Rolle das Recht für die Route, gilt **403** `{"code":"VERBOTEN","feld":"rolle"}`. Danach prüft der Dienst die Eingaben, die Existenz der benötigten Datensätze und den fachlichen Stand. Für eine unbekannte Lauf-ID in L2, A1, A2 oder I4 gilt **404** `{"code":"LAUF","feld":"id"}`. I4 prüft bei jedem vorhandenen Lauf die Zugehörigkeit vor der Ausgabe.

Die persönlichen Abschnitte im Projektplan auf S. 20–27 verbinden die Aufrufe mit den 20 User Stories. Für S6 legt der Admin über X2 ein MA-Konto an. Die Person meldet sich über X1 an und über X3 wieder ab. Das Beispielkennwort ist ausschließlich für diesen fiktiven Ablauf vorgesehen.

## 2. Konten und Sitzungen

### X1 · Anmelden

`POST /sitzungen`

Die Anmeldemaske übergibt zwei nicht leere Zeichenketten. Der Dienst legt eine serverseitige Sitzung an und setzt ein HttpOnly-Cookie mit SameSite-Schutz. Die Antwort legt das Rollenmenü fest. Für PV oder Admin ist `person_id` gleich `null`.

**Anfrage** `{"login":"ma1","passwort":"Testwert-Fall1!2026"}`

**200** `{"rolle":"MA","person_id":1}`

**Fehlerfall.** Mit `{"login":"ma1","passwort":"FalscherTestwert"}` oder deaktiviertem Konto entsteht keine Sitzung. Ergebnis **401** `{"code":"LOGIN","feld":"login"}`.

### X2 · Konto anlegen

`POST /konten`

Nur ADMIN. `login` und `passwort` sind nicht leere Strings. Der Login ist eindeutig. Der Dienst speichert nur den Hash des Passworts. `rolle` hat den Wert ADMIN, PV oder MA. Das Pflichtfeld `person_id` enthält für MA die ID einer vorhandenen Person, andernfalls `null`. Je Person ist nur ein Konto zulässig. Die Antwort enthält die vergebene Konto-ID und die Zuordnung.

**Anfrage** `{"login":"ma1","passwort":"Testwert-Fall1!2026","rolle":"MA","person_id":1}`

**201** `{"id":41,"login":"ma1","rolle":"MA","person_id":1}`

**Fehlerfall.** Der Login `ma1` ist bereits vergeben. Ein erneuter Versuch mit denselben Daten scheitert bei der Loginprüfung. Ergebnis **409** `{"code":"LOGIN_BELEGT","feld":"login"}`.

### X3 · Abmelden

`DELETE /sitzungen/aktuell`

Alle angemeldeten Rollen. Ohne weitere Parameter beendet der Dienst die aktuelle Sitzung. React leert die lokal angezeigten Personendaten.

**204 No Content**. Der Server verwirft die Sitzung und setzt das Sitzungscookie mit `Max-Age=0` zurück.

**Fehlerfall.** Bei erneutem Aufruf mit der alten Sitzungskennung findet der Dienst keine aktive Sitzung. Ergebnis **401** `{"code":"SITZUNG","feld":"sitzung"}`.

## 3. Personal und persönliche Merkmale

Für P1–P4 ist PV erforderlich. `pnr`, `vorname`, `nachname` und `adresse` sind nicht leere Texte. `geburt` ist das Geburtsdatum. `pp`, `pe` und `frei` stehen für Pendlerpauschale, Pendlereuro und Freibetrag pro Monat. Negative Beträge werden abgewiesen.

Optionale Merkmale für P1 und P3 sind `frei`, `abzug` (KEIN, AVAB oder AEAB), `fabo` (bestätigter Familienbonus) und `kinder` (Liste). Beim Anlegen gelten die Vorgaben `"0.00"`, `"KEIN"`, `false` und `[]`. Pro Kind sind Geburtsdatum, Anteil und bestätigter Anspruch erforderlich, beispielsweise `{"geburt":"2014-03-15","anteil":"1.00","anspruch":true}`. Der Anteil kann `"0.00"`, `"0.50"` oder `"1.00"` betragen. Der Dienst prüft die Angaben zur Anspruchsberechtigung. Bei angegebenem Kinderbestand ersetzt die vollständige Liste die bisherige Liste nur in der neuen Version.

### P1 · Person und Erstprofil anlegen

`POST /personen`

Der Dienst schreibt Stammsatz und erstes Profil in einer Transaktion. `id` bezeichnet die Person, `profil_id` den ersten Stand. Das Konto kann anschließend über X2 angelegt werden.

**Anfrage**

```json
{
  "pnr": "P0001",
  "geburt": "1990-01-01",
  "ab": "2026-01-01",
  "vorname": "Fall 1",
  "nachname": "Muster",
  "adresse": "Testgasse 1, 1200 Wien",
  "pp": "58.00",
  "pe": "12.00"
}
```

**201** `{"id":1,"pnr":"P0001","profil_id":11}`

**Fehlerfall.** Ein zweites Anlegen mit derselben Personalnummer wird zurückgewiesen. Ergebnis **409** `{"code":"PNR_BELEGT","feld":"pnr"}`.

**Datumsprüfung aus P01.** Mit `"geburt":"1999-02-31"` und sonst unveränderten Feldern liefert der Dienst vor dem Schreiben **422** `{"code":"DATUM","feld":"geburt"}`. Der Dienst legt weder Person noch Profil an.

### P2 · Person suchen

`GET /personen?q=Must&aktiv=true&monat=2026-06`

Der Monat bestimmt den Profilstand. Der optionale Suchtext `q` filtert Personalnummer oder Namen ohne Beachtung der Großschreibung. Das optionale `aktiv` filtert den aktuellen Personenstatus. Ohne `aktiv` umfasst die Suche beide Statuswerte. Ein fehlender oder leerer Suchtext schränkt die Treffer nicht ein. In die Liste gelangen nur Personen mit gültigem Profil im ausgewählten Monat. Ohne Treffer kommt die leere Liste `[]`. Jeder Treffer liefert Person, Personalnummer, Anzeigenamen und Profilversion.

**200** `[{"id":1,"pnr":"P0001","name":"Fall 1 Muster","profil_id":11}]`

**Fehlerfall.** Die Abfrage `GET /personen?q=Must&aktiv=true&monat=2026-13` enthält einen ungültigen Monat. Ergebnis **422** `{"code":"MONAT","feld":"monat"}`.

### P3 · Profil wechseln

`POST /personen/1/profile`

Die Pfad-ID bezeichnet die Person. Benötigt werden `ab` und mindestens ein geändertes Feld aus `vorname`, `nachname`, `adresse`, `pp`, `pe`, `frei`, `abzug`, `fabo` oder `kinder`. Nicht angegebene Werte übernimmt der Dienst aus dem Vorgänger. Er beendet Stand 11 vor Juli und legt Stand 12 ab Juli an. Die Antwort nennt den neuen Schlüssel und den Beginn.

**Anfrage** `{"ab":"2026-07-01","adresse":"Ring 8, 1010 Wien"}`

**201** `{"profil_id":12,"ab":"2026-07-01"}`

**Fehlerfall.** Der Body `{"ab":"2026-07-01","adresse":"Ring 8, 1010 Wien","fabo":true,"kinder":[{"geburt":"2014-03-15","anteil":"0.75","anspruch":true}]}` enthält einen ungültigen Anteil. Ergebnis **422** `{"code":"ANTEIL","feld":"anteil"}`.

**Sonderfall mit bestehendem Kind.** Bei einem bestätigten halben Anteil und aktivem Bonus im Vorgänger übernimmt ein reiner Adresswechsel beide Werte. Mit `"kinder":[]` allein bliebe der Bonus aktiv. Der Entwurf antwortet deshalb mit 422 und `{"code":"BONUS","feld":"fabo"}`. Mit `"kinder":[]` und `"fabo":false` endet der Anspruch nur im neuen Stand. Im späteren Abnahmetest sind Übernahme, unzulässiges Leeren und zulässiges Beenden getrennt zu prüfen. Die fachliche Regel ist vor der Umsetzung zu bestätigen.

### P4 · Detailansicht zum Monat laden

`GET /personen/1?monat=2026-06`

Die Personen-ID und der Monat sind erforderlich. Nach dem Wechsel in P3 liefert Juni weiterhin die frühere Adresse. Die Antwort verbindet den Stammsatz mit dem zeitlich passenden Profil und seinen Kindern.

**200**

```json
{
  "id": 1,
  "aktiv": true,
  "profil_id": 11,
  "pnr": "P0001",
  "geburt": "1990-01-01",
  "ab": "2026-01-01",
  "vorname": "Fall 1",
  "nachname": "Muster",
  "adresse": "Testgasse 1, 1200 Wien",
  "pp": "58.00",
  "pe": "12.00",
  "bis": "2026-07-01",
  "frei": "0.00",
  "abzug": "KEIN",
  "fabo": false,
  "kinder": []
}
```

**Fehlerfall.** Die Anfrage `GET /personen/99?monat=2026-06` betrifft eine unbekannte Person. Ergebnis **404** `{"code":"PERSON","feld":"id"}`.

**Abgrenzung zum Lesefehler (CS-P2).** Fehlt im gelieferten Datensatz eine notwendige Spalte, bricht der Adapter ab. Der Dienst liefert **500** `{"code":"LESEFEHLER","feld":"profil"}`. Die Maske bietet einen erneuten Abruf an und sperrt die Neuanlage. Eine echte 404-Antwort und eine beschädigte Zeile bleiben so unterscheidbar.

## 4. Vertrag und zeitliche Auswahl

Für V1–V5 ist PV erforderlich. Neue Zeitstände werden innerhalb einer Transaktion gegen Überschneidungen geprüft. Eine Lücke sperrt die betroffene Abrechnung. Bereits abgeschlossene Läufe behalten ihren gespeicherten Stand.

### V1 · Vertrag anlegen oder wechseln

`POST /vertraege`

`person_id` ist die Person, `brutto` der Monatsbezug in EUR, `stunden` die Wochenarbeitszeit und `teiler` der KV-Teiler für Überstunden. Alle drei Dezimalwerte müssen positiv sein. `kv` ist optionaler Text. `vorgaenger` ist die bisherige Vertrags-ID und nur beim Wechsel erforderlich. Der Dienst schließt 21 zum 01.07. und speichert 22. Die Antwort bestätigt den neuen Vertragsstand.

**Anfrage**

```json
{
  "person_id": 1,
  "ab": "2026-07-01",
  "brutto": "2700.00",
  "stunden": "38.50",
  "teiler": "143.00",
  "vorgaenger": 21
}
```

**201** `{"id":22,"ab":"2026-07-01"}`

**Fehlerfall.** Dieselbe Eingabe ohne `vorgaenger` würde den offenen Vertrag 21 überschneiden. Ergebnis **409** `{"code":"UEBERLAPPUNG","feld":"ab"}`.

**Fehler im Vertragsentwurf auf S. 18.** Nach V1 versucht die PV einen weiteren Wechsel mit `{"person_id":1,"ab":"2026-07-15","brutto":"2800.00","stunden":"38.50","teiler":"143.00","vorgaenger":22}`. Der Dienst antwortet mit **422** `{"code":"MONATSGRENZE","feld":"ab"}`. Vertrag 22 bleibt offen. Die Schaltfläche „Zeitraum prüfen“ prüft den Entwurf lokal. Erst „Wechsel speichern“ löst den schreibenden Aufruf aus.

### V2 · Abrechnungsbasis anzeigen

`GET /basis?person_id=1&monat=2026-06`

Pflicht sind Personen-ID und Monat. Die PV-Vorschau erhält die drei ausgewählten Versions-IDs und das Vertragsbrutto. Der interne Dienst I2 liefert die vollständigen Daten. Vor dem Abschluss prüft der Server die Auswahl erneut.

**200** `{"profil_id":11,"vertrag_id":21,"tarif_id":31,"brutto":"2500.00"}`

**Fehlerfall.** Für denselben Aufruf fehlt im Fehlerdatensatz ein Wiener Tarif im Juni. Ergebnis **409** `{"code":"LUECKE","feld":"tarif"}`.

### V3 · Wiener Tarifstand erfassen

`POST /tarife`

`region` ist im Pflichtkern Wien. `ab` und `bis` begrenzen den Zeitraum. `werte` ist ein JSON-Objekt. Das folgende Beispiel beschreibt den Referenzfall 1. Es enthält die zwei SV-Sätze, LSt-Satz und Tarifabzug, Kommunalsteuer, DB, DZ, BV und DGA je Woche. Bei einem Tarifwechsel gibt `vorgaenger` die bisherige Tarif-ID an. Bei einer Erstanlage entfällt das Feld. Die Antwort bestätigt Version, Region und Gültigkeit.

**Anfrage**

```json
{
  "region": "Wien",
  "ab": "2026-01-01",
  "bis": "2027-01-01",
  "werte": {
    "sv_dn": "0.1737",
    "sv_dg": "0.2123",
    "lst_satz": "0.30",
    "lst_abzug": "453.55",
    "kommst": "0.03",
    "db": "0.037",
    "dz": "0.0036",
    "bv": "0.0153",
    "dga_woche": "2.00"
  }
}
```

**201** `{"id":31,"region":"Wien","ab":"2026-01-01","bis":"2027-01-01"}`

**Fehlerfall.** Ein weiterer Tarif für dieselbe Region und Zeit ohne Vorgänger führt zu einem Konflikt. Ergebnis **409** `{"code":"UEBERLAPPUNG","feld":"ab"}`.

**Wechsel für V04 und den geplanten Prüffall DB08.** Ein zweiter Aufruf schließt den Vorgänger 31 unmittelbar vor Juli und legt 32 an. Alle neun Schlüssel in `werte` sind für diesen Fall Pflicht. `lst_abzug` ist ein monatlicher Abzug in EUR und `dga_woche` ein Betrag in EUR pro Woche. Die übrigen sieben Werte sind Sätze. Die Sätze bleiben im Kontrollfall gleich, damit die Prüfung die gewählte ID erkennt.

**Anfrage**

```json
{
  "region": "Wien", "ab": "2026-07-01", "bis": "2027-01-01", "vorgaenger": 31,
  "werte": {
    "sv_dn": "0.1737", "sv_dg": "0.2123", "lst_satz": "0.30",
    "lst_abzug": "453.55", "kommst": "0.03", "db": "0.037",
    "dz": "0.0036", "bv": "0.0153", "dga_woche": "2.00"
  }
}
```

**201** `{"id":32,"region":"Wien","ab":"2026-07-01","bis":"2027-01-01"}`

**Abgrenzung des Testdatensatzes.** Das Objekt in V3 enthält nur die für Fall 1 benötigten Werte. Es ist kein allgemeiner Wiener Jahrestarif. Für die übrigen Fälle benötigt der Rechendienst vor der Freigabe weitere dokumentierte Parameter, etwa SV-Grenzen, Tarifstufen, Sonderzahlungen und Absetzbeträge. Fehlen notwendige Parameter, sperrt der Dienst den Abschluss mit HTTP 409 und `{"code":"LUECKE","feld":"tarif"}`. Der Projektplan zeigt auf S. 30 die Vergleichswerte für alle sieben Fälle. Die Einzelschritte enthält das [Rechenprotokoll](../tests/REFERENZEN.md).

### V4 · Vertrag beenden

`PATCH /vertraege/22`

Pfad-ID und exklusives Enddatum sind erforderlich. Das Ende muss nach dem Beginn liegen. Das Beispiel lässt den Vertrag bis einschließlich September gelten. Die Antwort zeigt die gespeicherte Grenze.

**Anfrage** `{"bis":"2026-10-01"}`

**200** `{"id":22,"bis":"2026-10-01"}`

**Fehlerfall.** Die Eingabe `{"bis":"2026-09-15"}` würde einen Teilmonat erzeugen. Ergebnis **422** `{"code":"MONATSGRENZE","feld":"bis"}`.

### V5 · Vertragsverlauf lesen

`GET /vertraege?person_id=1`

Die PV-Vertragsmaske benötigt die Personen-ID als Filter. Die Liste zeigt alle Vertragsstände nach Beginn aufsteigend, hier nach V1 und vor V4. `bis:null` bedeutet offenes Ende und `kv:null` eine fehlende KV-Bezeichnung. Eine vorhandene Person ohne Vertrag liefert `[]`.

**200**

```json
[
  {
    "id": 21,
    "person_id": 1,
    "ab": "2026-01-01",
    "bis": "2026-07-01",
    "brutto": "2500.00",
    "stunden": "38.50",
    "teiler": "143.00",
    "kv": null
  },
  {
    "id": 22,
    "person_id": 1,
    "ab": "2026-07-01",
    "bis": null,
    "brutto": "2700.00",
    "stunden": "38.50",
    "teiler": "143.00",
    "kv": null
  }
]
```

**Fehlerfall.** Die Anfrage `GET /vertraege?person_id=99` betrifft eine unbekannte Person. Ergebnis **404** `{"code":"PERSON","feld":"person_id"}`.

## 5. Abrechnung und Revision

L1 bis L4 werden nur von PV ausgelöst. Die API nimmt keine vorberechneten Ergebnisse entgegen. Bei L1 bis L3 gilt für eine fehlende Basis der Konflikt aus I2. Für den Oktober nach V4 ergibt sich **409** `{"code":"LUECKE","feld":"vertrag"}`. Bei positiven Vorbezügen und fehlendem `sz_bmg_bisher` meldet die API **422** `{"code":"PFLICHT","feld":"sz_bmg_bisher"}`. Der Laufdienst lädt die zeitlich passenden Stände und berechnet die Beträge serverseitig. Für L1 bis L3 ist `extras` ein Pflichtobjekt mit den folgenden Eingaben für die sieben Fälle.

| Feld in `extras` | Typ und Einheit | Regel |
|:--|:--|:--|
| `dga_wochen` | Ganzzahl, 0 bis 6 | Bestätigte Anzahl der DGA-Wochen. In der Testreihe fünf. |
| `dga_befreit`, `bv_pflichtig` | Boolesche Werte | Optional. Vorgabe für die Testreihe ist `false` bzw. `true`. |
| `sachbezug` | Geld, EUR im Monat | Optional. Bereits bewerteter Sachbezug. Vorgabe `"0.00"`. |
| `ue50`, `ue100` | Dezimalstrings, Stunden im Monat | Optional. Jeweils mindestens null, Vorgabe `"0.00"`. |
| `sonntag` | Boolescher Wert | Bei positiven `ue100` ist die Bestätigung `true` erforderlich. Sonst optional mit Vorgabe `false`. |
| `sz`, `j6`, `sz_bisher`, `sz_bmg_bisher` | Geld, EUR | Aktuelle SZ, Jahressechstel, bisherige Brutto-SZ und bisherige begünstigte Grundlage nach SV vor 620-Euro-Freibetrag. Ohne SZ optional mit Vorgabe `"0.00"`. Bei SZ ist `j6` erforderlich, bei Vorbezügen auch die bisherigen Werte. |
| `ecard` | Boolescher Wert | Optional. Vorgabe `false`. Nur im November darf `true` übergeben werden. |

Damit übergibt die PV-Maske für Fall 5 beispielsweise `{"dga_wochen":5,"ue50":"8.00","ue100":"1.00","sonntag":true}`. Der Python-Adapter ordnet `ue50`, `ue100` und `sonntag` den Eingaben `überstunden50`, `überstunden100` und `sonntagsstunden_bestaetigt` zu. Bei Fall 7 sind `sz`, `j6`, `sz_bisher` und `sz_bmg_bisher` mit `"4750.00"`, `"9500.00"`, `"8750.00"` und `"7256.37"` belegt. `ecard` ist dort `true`.

### L1 · Monat abschließen

`POST /laeufe`

Personen-ID, Monat und Zusatzdaten sind erforderlich. Die Antwort zeigt die Lauf-ID, die erste Revision, den Auszahlungsbetrag an den DN und den gesamten DG-Aufwand. Der Dienst speichert Versions-IDs, Eingaben und Ergebnisse in einem Schritt. Für dieses Beispiel hat die PV vorher die Vorschau L3 mit denselben Werten bestätigt. Fehlt diese Vorschau oder ist sie überholt, verlangt L1 mit 409 VERALTET eine neue Prüfung. Einen bereits abgeschlossenen Monat erkennt L1 vor diesem Vergleich.

**Anfrage** `{"person_id":1,"monat":"2026-06","extras":{"dga_wochen":5}}`

**201** `{"id":61,"revision":1,"auszahlung":"1928.97","dg_gesamt":"3255.50"}`

**Fehlerfall.** Ein erneuter Erstabschluss für Person 1 und Juni 2026 wird zurückgewiesen. Die UI bietet eine Korrektur an. Ergebnis **409** `{"code":"BEREITS_ABGERECHNET","feld":"monat"}`.

### L2 · Korrekturlauf anlegen

`POST /laeufe/61/korrekturen`

Die Pfad-ID muss zur jüngsten Revision gehören. `grund` ist ein nicht leerer Text. `extras` enthält den vollständigen neuen Satz an Zusatzdaten. Die Person und der Monat stammen aus Lauf 61. Der Dienst lädt die gültigen Stände für diesen Monat neu und schreibt eine weitere Zeile mit Grund und Bezug auf den Vorgänger in `eingabe`. Der Kontrolllauf prüft bei unveränderten Beträgen, ob das System doppelt zählt. Bei einer Korrektur bezieht sich die Prüfung auf den angegebenen Vorgänger. Nur der Erstabschluss setzt die Vorschau L3 voraus.

**Anfrage** `{"grund":"Kontrolllauf","extras":{"dga_wochen":5}}`

**201** `{"id":62,"revision":2,"auszahlung":"1928.97","dg_gesamt":"3255.50"}`

**Fehlerfall.** Nach der Korrektur verweist eine weitere Anfrage an dieselbe URL auf eine überholte Revision. Ergebnis **409** `{"code":"VERALTET","feld":"revision"}`.

### L3 · Monatsvorschau ohne Abschluss

`POST /vorschauen`

PV verwendet dieselben Felder, Regeln und Eingabetypen wie bei L1. I2 und I3 liefern den gewählten Stand und die Rechenwerte. I5 wird ausgelassen. Die Antwort zeigt fünf Beträge. Für „Details“ liefert `details` die monatliche Pendlerpauschale `pp` aus I2 und die laufende Lohnsteuerbasis `lst_bmg` aus I3 in EUR. Bei Fall 1 ergeben 2.500,00 € abzüglich 434,25 € SV und 58,00 € Pauschale die Steuerbasis von 2.007,75 €. Die Anzeige übernimmt diese Werte vom Server. Der Abschluss berechnet erneut mit den gültigen Daten. Ändert die PV eine Eingabe oder die Person, verwirft React die Vorschau. Der Server merkt sich die geprüften Eingaben und Stände in der Sitzung für diese Person und diesen Monat. Weicht die Basis beim Abschluss von der angezeigten Vorschau ab, beendet L1 den Versuch mit **409** `{"code":"VERALTET","feld":"vorschau"}`. Die PV prüft eine neue Vorschau.

**Anfrage** `{"person_id":1,"monat":"2026-06","extras":{"dga_wochen":5}}`

**200**

```json
{
  "geldbrutto": "2500.00", "sv": "434.25", "lst": "136.78",
  "auszahlung": "1928.97", "dg_gesamt": "3255.50",
  "details": {"pp":"58.00","lst_bmg":"2007.75"}
}
```

**Fehlerfall.** Mit `{"person_id":1,"monat":"2026-06","extras":{"dga_wochen":5,"ue100":"1.00","sonntag":false}}` liefert die API **422** `{"code":"SONNTAG","feld":"sonntag"}`. Kein Lauf wird gespeichert.

### L4 · Monatsstatus für die Lohnmaske

`GET /lohnstatus?person_id=1&monat=2026-06`

Nur PV. Ivan Strainovic verwendet für L01 und L05 die Sicht [lohn_monatsbasis](RELATIONEN.md). Pflichtparameter sind die positive Personen-ID und ein Monat im Jahr 2026. Der Dienst bindet die Parameter und wandelt den Monat intern in den ersten Kalendertag um. Er gibt genau eine Zeile als JSON zurück. Die Beträge und Stunden haben zwei Nachkommastellen. Fehlende Werte bleiben `null`.

| Status | Daten und Verhalten in der Maske |
|---|---|
| BEREIT | Alle drei Versions-IDs liegen vor. Brutto und Wochenstunden kommen aus dem Vertrag. L3 kann eine Vorschau liefern. Lauf-ID, Revision und Auszahlung fehlen bis zum Abschluss. |
| LUECKE | Mindestens eine der drei IDs fehlt. Die Maske bezeichnet die betroffenen Felder und sperrt Vorschau und Abschluss. Bei fehlendem Vertrag fehlen auch Brutto und Stunden. |
| ABGESCHLOSSEN | Die letzte Revision liefert die gespeicherten Werte. Statt eines weiteren Erstabschlusses bietet die Maske den Beleg und eine Korrektur über L2 an. |

**200 · Juni vor dem Erstabschluss**

```json
{
  "person_id": 1, "pnr": "P0001", "monat": "2026-06",
  "profil_id": 11, "vertrag_id": 21, "tarif_id": 31,
  "brutto": "2500.00", "stunden": "38.50",
  "lauf_id": null, "revision": null, "auszahlung": null,
  "status": "BEREIT"
}
```

**200 · Juni vor der Korrektur**

```json
{
  "person_id": 1, "pnr": "P0001", "monat": "2026-06",
  "profil_id": 11, "vertrag_id": 21, "tarif_id": 31,
  "brutto": "2500.00", "stunden": "38.50",
  "lauf_id": 61, "revision": 1, "auszahlung": "1928.97",
  "status": "ABGESCHLOSSEN"
}
```

**200 · Juni nach der Korrektur**

```json
{
  "person_id": 1, "pnr": "P0001", "monat": "2026-06",
  "profil_id": 11, "vertrag_id": 21, "tarif_id": 31,
  "brutto": "2500.00", "stunden": "38.50",
  "lauf_id": 62, "revision": 2, "auszahlung": "1928.97",
  "status": "ABGESCHLOSSEN"
}
```

`GET /lohnstatus?person_id=1&monat=2026-07`

**200 · Juli nach dem Vertragswechsel**

```json
{
  "person_id": 1, "pnr": "P0001", "monat": "2026-07",
  "profil_id": 12, "vertrag_id": 22, "tarif_id": 32,
  "brutto": "2700.00", "stunden": "38.50",
  "lauf_id": null, "revision": null, "auszahlung": null,
  "status": "BEREIT"
}
```

`GET /lohnstatus?person_id=1&monat=2026-10`

**200 · Oktober nach dem Vertragsende**

```json
{
  "person_id": 1, "pnr": "P0001", "monat": "2026-10",
  "profil_id": 12, "vertrag_id": null, "tarif_id": 32,
  "brutto": null, "stunden": null,
  "lauf_id": null, "revision": null, "auszahlung": null,
  "status": "LUECKE"
}
```

**Fehlerfälle.** Konto 41 erhält für die Juni-Abfrage **403** `{"code":"VERBOTEN","feld":"rolle"}`. Für eine nicht vorhandene oder inaktive Person wie in `GET /lohnstatus?person_id=99&monat=2026-06` gilt **404** `{"code":"PERSON","feld":"person_id"}`. Die Abfrage `GET /lohnstatus?person_id=1&monat=2027-01` liegt außerhalb von 2026 und führt zu **422** `{"code":"MONAT","feld":"monat"}`.

**Abgrenzung zu V2 und L1.** L4 zeigt auch unvollständige Monate. Bei V2 ist dieselbe Lücke ein Konflikt mit HTTP 409, weil der Rechendienst eine vollständige Basis verlangt. Die Sicht reserviert keinen Lauf. L1 prüft die Stände innerhalb seiner eigenen Transaktion erneut. Nach L2 für Juni liefert L4 den Lauf 62 und Revision 2. Die geplanten Fälle DB13–DB15 betreffen die Monatssicht. Die Rollen werden zusätzlich auf HTTP-Ebene geprüft.

## 6. Monatsdetail, PDF und Summen

Die Ansichten arbeiten mit gespeicherten Werten. Beim direkten Aufruf einer ID prüft der Server die Rolle und die Zugehörigkeit zur Person. Eine spätere Änderung von Adresse, Brutto oder Tarif verändert die historische Darstellung nicht.

Für den Aufruf A1 entsprechen die DN-Felder den Rechengrößen der Wiener Unterrichtsfälle. `sv_bmg` steht für die gesamte laufende SV-Basis, `sv_basis` für die durch die Höchstgrenze begrenzte Basis. `svsonder` und `lst_sb` sind die Abzüge auf die SZ. `sz_im_sechstel` ist der begünstigte Bruttoteil, `sz_tarif` der Zuschlag zur laufenden Steuerbasis nach anteiliger SV. `netto` und `sobz` sind die Nettowerte für laufenden Bezug und SZ. Die PV-Antwort enthält außerdem die DG-SV für beide Teile, den bereits in der laufenden DG-SV enthaltenen Übernahmebetrag und die weiteren DG-Abgaben.

### A1 · Monatliche Abrechnung öffnen

`GET /laeufe/61`

Die ID bezeichnet einen konkreten Lauf. MA mit Person 1 erhält ausschließlich die DN-Ansicht. PV sieht zusätzlich die DG-Positionen. Beide Antworten zeigen den zum Abschluss gespeicherten Stand.

**200 · MA**

```json
{
  "id": 61,
  "person_id": 1,
  "pnr": "P0001",
  "name": "Fall 1 Muster",
  "adresse": "Testgasse 1, 1200 Wien",
  "monat": "2026-06",
  "revision": 1,
  "geldbrutto": "2500.00",
  "sachbezug": "0.00",
  "sv_bmg": "2500.00",
  "sv_basis": "2500.00",
  "sv": "434.25",
  "lst_bmg": "2007.75",
  "lst": "136.78",
  "sonderzahlungen": "0.00",
  "svsonder": "0.00",
  "lst_sb": "0.00",
  "sz_im_sechstel": "0.00",
  "sz_tarif": "0.00",
  "netto": "1928.97",
  "sobz": "0.00",
  "auszahlung": "1928.97",
  "gewerkschaft": "0.00",
  "ecard": "0.00",
  "steuerfreie_zuschlaege": "0.00"
}
```

**200 · PV**

```json
{
  "id": 61,
  "person_id": 1,
  "pnr": "P0001",
  "name": "Fall 1 Muster",
  "adresse": "Testgasse 1, 1200 Wien",
  "monat": "2026-06",
  "revision": 1,
  "geldbrutto": "2500.00",
  "sachbezug": "0.00",
  "sv_bmg": "2500.00",
  "sv_basis": "2500.00",
  "sv": "434.25",
  "lst_bmg": "2007.75",
  "lst": "136.78",
  "sonderzahlungen": "0.00",
  "svsonder": "0.00",
  "lst_sb": "0.00",
  "sz_im_sechstel": "0.00",
  "sz_tarif": "0.00",
  "netto": "1928.97",
  "sobz": "0.00",
  "auszahlung": "1928.97",
  "gewerkschaft": "0.00",
  "ecard": "0.00",
  "steuerfreie_zuschlaege": "0.00",
  "dienstg_sv": "530.75",
  "dienstg_svsonder": "0.00",
  "dg_uebernahme": "0.00",
  "kommst": "75.00",
  "db": "92.50",
  "dz": "9.00",
  "bv": "38.25",
  "dga": "10.00",
  "dg_gesamt": "3255.50"
}
```

**Fehlerfall.** MA mit Person 2 versucht `GET /laeufe/61`. Die Antwort enthält keine Daten von Person 1. Ergebnis **403** `{"code":"VERBOTEN","feld":"id"}`.

### A2 · Monatsabrechnung als PDF beziehen

`GET /laeufe/61/pdf`

Zulässig für MA mit eigener Lauf-ID und für PV. Das Dokument enthält die DN-Abrechnung, unabhängig von der anfordernden Rolle. Dieselbe Zugriffsprüfung wie bei A1 erfolgt vor der Ausgabe. Der Browser fordert `application/pdf` an.

**200 · Binäre Antwort**

```http
HTTP/1.1 200 OK
Content-Type: application/pdf
Content-Disposition: attachment; filename="PayCore_P0001_2026-06_R1.pdf"
Cache-Control: no-store
```

Der Antwortkörper enthält die PDF-Datei. Der Abnahmetest öffnet die Datei und prüft das vollständige DN-Beispiel aus A1. Sichtbar sind unter anderem Fall 1 Muster, Testgasse 1, 1200 Wien, P0001, Juni 2026, Revision 1, Brutto 2.500,00 €, SV-DN 434,25 €, LSt 136,78 € und Auszahlung 1.928,97 €. DG-Aufwand und Zugangsdaten dürfen nicht enthalten sein.

**Fehlerfall.** MA mit Person 2 fordert dieselbe Datei an. Der Server liefert JSON ohne PDF-Inhalt. Ergebnis **403** `{"code":"VERBOTEN","feld":"id"}`.

### A3 · Eigenes Jahr anzeigen

`GET /ich/jahr/2026`

Nur MA. Das Jahr ist ein vierstelliger Pfadwert. Der Dienst filtert `ma_monatsliste` mit der Konto-ID aus der Sitzung und dem Jahr. Er übernimmt `lauf_id` als `id`. Die Revisionsnummer des ausgewählten Belegs kommt über A1. Die Liste selbst zeigt Monat und Auszahlung. Die Ansicht nimmt keine fremde Konto- oder Personen-ID aus der Anfrage an. Je Monat liefert die Liste die höchste Revision mit Lauf-ID und Auszahlung. Monate ohne Lauf fehlen in der Liste. React kennzeichnet sie als „Keine Abrechnung“. `summe` ist die Summe der vorhandenen Auszahlungen.

**200** `{"monate":[{"monat":"2026-06","id":61,"auszahlung":"1928.97"}],"summe":"1928.97"}`

**200 · Nach L2**

```json
{"monate":[{"monat":"2026-06","id":62,"auszahlung":"1928.97"}],"summe":"1928.97"}
```

**Fehlerfall.** Der Pfad `GET /ich/jahr/2025` liegt außerhalb des vereinbarten Abrechnungsjahrs. Ergebnis **422** `{"code":"JAHR","feld":"jahr"}`.

### A4 · Betriebliche Auswertung laden

`GET /betrieb/2026`

Nur PV. Das Jahr ist ein vierstelliger Pfadwert. Die Liste enthält je vorhandenem Monat die Summe aus laufendem Geldbrutto und SZ sowie die Summe der DG-Gesamtkosten. Grundlage ist die höchste Revision je Person und Monat in `lauf_aktuell`. A3 und A4 sortieren nach Monat aufsteigend. Ohne Lauf liefert A4 `[]`, A3 liefert `{"monate":[],"summe":"0.00"}`. Das Beispiel enthält eine abgerechnete Person. Nach L2 bleiben beide Beträge unverändert.

**200** `[{"monat":"2026-06","brutto":"2500.00","dg_gesamt":"3255.50"}]`

**Fehlerfall.** Ein MA-Konto fordert `GET /betrieb/2026` an. Ergebnis **403** `{"code":"VERBOTEN","feld":"rolle"}`.

## 7. Interne Operationen

Die folgenden Objekte beschreiben die Python-Aufrufe in einer lesbaren JSON-Darstellung. Die Anwendung verwendet intern typisierte Objekte, Dezimalwerte und Datumswerte. `pid` ist die positive Personen-ID, `m` der Monat. Der Adapter verwendet für `m` ein Python-Datum mit dem ersten Tag des Monats. Das Feld `zeit` zeigt die PostgreSQL-Spanne. Bei I3 sind `monat` und `jahr` im Ergebnis ganze Zahlen. Die übrigen Ergebniswerte sind Geldbeträge in EUR. In I5 enthält `eingabe` die drei Basisobjekte und die Zusatzwerte, `ergebnis` die vollständige Rückgabe von I3. Für ausgelassene optionale Felder im Objekt `extras` gilt beim Speichern der definierte Standardwert. Der Beleg verwendet immer die gespeicherten Ergebniswerte. Die Beispiele I1–I5 verwenden den Stand beim ersten Abschluss vor dem Umzug P3 sowie vor den Vertrags- und Tarifwechseln über V1 und V3. Alle Argumente der jeweiligen Signatur sind erforderlich.

**Ablauf.** Die PV-Anfrage L1 löst `LaufService.abschliessen` aus. Der Laufdienst erhält über I2 die zeitlich gültige Basis mit dem Profil aus I1. I3 berechnet die Werte. I5 speichert den vollständigen Stand. Erst nach dem Commit liefert die API die Kurzantwort L1. I4 prüft bei späteren Lesezugriffen die Berechtigung vor der Auslieferung.

### I1 · `ProfilService.stand(pid, m) → Profil`

Ristic stellt die Profildaten für Vertrags- und Laufdienst bereit. Der Profiladapter liest die Person mit den zum Monat gültigen Merkmalen und Kindern. `id` meint hier den Profilschlüssel.

**Argumente** `{"pid":1,"m":"2026-06"}`

**Rückgabe**

```json
{
  "id": 11,
  "person_id": 1,
  "zeit": "[2026-01-01,)",
  "pnr": "P0001",
  "geburt": "1990-01-01",
  "vorname": "Fall 1",
  "nachname": "Muster",
  "adresse": "Testgasse 1, 1200 Wien",
  "pp": "58.00",
  "pe": "12.00",
  "frei": "0.00",
  "abzug": "KEIN",
  "fabo": false,
  "kinder": []
}
```

**Fehlerfall.** Beim Aufruf `stand(2, "2026-06")` existiert Person 2 im fiktiven Beispiel ohne gültiges Profil. Der Dienst meldet `{"code":"LUECKE","feld":"profil"}`. Die API ordnet den Fehler HTTP 409 zu.

### I2 · `VertragsService.basis(pid, m) → Basis`

Vitorovic stellt die zeitliche Auswahl für V2 und den Laufdienst bereit. Die Basis besteht aus Person, Monat, dem Profil aus I1, genau einem Vertrag und einem Wiener Tarif. In diesen drei Teilobjekten bezeichnet `id` die jeweilige Version.

**Argumente** `{"pid":1,"m":"2026-06"}`

**Rückgabe**

```json
{
  "person_id": 1,
  "monat": "2026-06",
  "profil": {
    "id": 11,
    "person_id": 1,
    "zeit": "[2026-01-01,)",
    "pnr": "P0001",
    "geburt": "1990-01-01",
    "vorname": "Fall 1",
    "nachname": "Muster",
    "adresse": "Testgasse 1, 1200 Wien",
    "pp": "58.00",
    "pe": "12.00",
    "frei": "0.00",
    "abzug": "KEIN",
    "fabo": false,
    "kinder": []
  },
  "vertrag": {
    "id": 21,
    "person_id": 1,
    "zeit": "[2026-01-01,)",
    "brutto": "2500.00",
    "stunden": "38.50",
    "teiler": "143.00",
    "kv": null
  },
  "tarif": {
    "id": 31,
    "region": "Wien",
    "zeit": "[2026-01-01,2027-01-01)",
    "werte": {
      "sv_dn": "0.1737",
      "sv_dg": "0.2123",
      "lst_satz": "0.30",
      "lst_abzug": "453.55",
      "kommst": "0.03",
      "db": "0.037",
      "dz": "0.0036",
      "bv": "0.0153",
      "dga_woche": "2.00"
    }
  }
}
```

**Fehlerfall.** Für `basis(1, "2026-10")` ist im Test nach V4 kein weiterer Vertrag hinterlegt. Der Dienst meldet `{"code":"LUECKE","feld":"vertrag"}`. Die API ordnet den Fehler HTTP 409 zu.

### I3 · `Rechner.rechnen(basis, extras) → Ergebnis`

Strainovic liefert dem Laufdienst die DN- und DG-Werte. Die Berechnung nutzt nur die übergebenen Werte. Der Ausgabemonat des Rechenkerns ist wie in der Vorlage eine Ganzzahl zusammen mit dem Jahr. Die API stellt beide als `YYYY-MM` dar.

**Argumente**

```json
{
  "basis": {
    "person_id": 1,
    "monat": "2026-06",
    "profil": {
      "id": 11,
      "person_id": 1,
      "zeit": "[2026-01-01,)",
      "pnr": "P0001",
      "geburt": "1990-01-01",
      "vorname": "Fall 1",
      "nachname": "Muster",
      "adresse": "Testgasse 1, 1200 Wien",
      "pp": "58.00",
      "pe": "12.00",
      "frei": "0.00",
      "abzug": "KEIN",
      "fabo": false,
      "kinder": []
    },
    "vertrag": {
      "id": 21,
      "person_id": 1,
      "zeit": "[2026-01-01,)",
      "brutto": "2500.00",
      "stunden": "38.50",
      "teiler": "143.00",
      "kv": null
    },
    "tarif": {
      "id": 31,
      "region": "Wien",
      "zeit": "[2026-01-01,2027-01-01)",
      "werte": {
        "sv_dn": "0.1737",
        "sv_dg": "0.2123",
        "lst_satz": "0.30",
        "lst_abzug": "453.55",
        "kommst": "0.03",
        "db": "0.037",
        "dz": "0.0036",
        "bv": "0.0153",
        "dga_woche": "2.00"
      }
    }
  },
  "extras": {"dga_wochen":5}
}
```

**Rückgabe**

```json
{
  "monat": 6,
  "jahr": 2026,
  "geldbrutto": "2500.00",
  "sachbezug": "0.00",
  "sv_bmg": "2500.00",
  "sv_basis": "2500.00",
  "sv": "434.25",
  "lst_bmg": "2007.75",
  "lst": "136.78",
  "sonderzahlungen": "0.00",
  "svsonder": "0.00",
  "lst_sb": "0.00",
  "sz_im_sechstel": "0.00",
  "sz_tarif": "0.00",
  "netto": "1928.97",
  "sobz": "0.00",
  "auszahlung": "1928.97",
  "gewerkschaft": "0.00",
  "ecard": "0.00",
  "steuerfreie_zuschlaege": "0.00",
  "dienstg_sv": "530.75",
  "dienstg_svsonder": "0.00",
  "dg_uebernahme": "0.00",
  "kommst": "75.00",
  "db": "92.50",
  "dz": "9.00",
  "bv": "38.25",
  "dga": "10.00",
  "dg_gesamt": "3255.50"
}
```

**Fehlerfall.** Mit derselben Basis und `{"dga_wochen":5,"ue100":"1.00","sonntag":false}` fehlt die Bestätigung. Der Dienst meldet `{"code":"SONNTAG","feld":"sonntag"}`. Die API ordnet den Fehler HTTP 422 zu.

### I4 · `GeschütztesArchiv.lesen(user, id) → Lauf`

Rajkovic stellt dem Berichtsdienst einen auf die Rolle beschränkten Lauf bereit. `user` ist ein serverseitig verifiziertes Sitzungsobjekt mit Konto-ID, Rolle und zugehöriger Person. `id` ist die Lauf-ID. Nur die für die Rolle zugelassenen Felder gelangen an die Ausgabe. Die PV-Variante ist in A1 vollständig aufgeführt.

**Argumente** `{"user":{"id":41,"rolle":"MA","person_id":1},"id":61}`

**Rückgabe**

```json
{
  "id": 61,
  "person_id": 1,
  "pnr": "P0001",
  "name": "Fall 1 Muster",
  "adresse": "Testgasse 1, 1200 Wien",
  "monat": "2026-06",
  "revision": 1,
  "geldbrutto": "2500.00",
  "sachbezug": "0.00",
  "sv_bmg": "2500.00",
  "sv_basis": "2500.00",
  "sv": "434.25",
  "lst_bmg": "2007.75",
  "lst": "136.78",
  "sonderzahlungen": "0.00",
  "svsonder": "0.00",
  "lst_sb": "0.00",
  "sz_im_sechstel": "0.00",
  "sz_tarif": "0.00",
  "netto": "1928.97",
  "sobz": "0.00",
  "auszahlung": "1928.97",
  "gewerkschaft": "0.00",
  "ecard": "0.00",
  "steuerfreie_zuschlaege": "0.00"
}
```

**Fehlerfall.** Der Aufruf mit `{"user":{"id":42,"rolle":"MA","person_id":2},"id":61}` würde eine fremde Abrechnung offenlegen. Der Dienst meldet `{"code":"VERBOTEN","feld":"id"}`. Die API ordnet den Fehler HTTP 403 zu.

### I5 · `LaufRepo.speichern(snapshot) → Laufkennung`

Strainovic kapselt den PostgreSQL-Schreibzugriff für den Laufdienst. Der Snapshot enthält die Versionen aus I2, die Zusatzwerte und das Ergebnis aus I3. Bei einer Korrektur ergänzt der Dienst in `eingabe` zusätzlich `"grund":"Kontrolllauf"` und `"vorgaenger":61`. Die Datenbank vergibt Lauf-ID und Zeitstempel. Sie prüft Personenbezug, Monatsstand und Revisionsnummer. Die Kennung darf erst nach erfolgreichem Commit an die API zurückgegeben werden.

**Argumente**

```json
{
  "snapshot": {
    "person_id": 1,
    "monat": "2026-06",
    "revision": 1,
    "profil_id": 11,
    "vertrag_id": 21,
    "tarif_id": 31,
    "eingabe": {
      "profil": {
        "id": 11,
        "person_id": 1,
        "zeit": "[2026-01-01,)",
        "pnr": "P0001",
        "geburt": "1990-01-01",
        "vorname": "Fall 1",
        "nachname": "Muster",
        "adresse": "Testgasse 1, 1200 Wien",
        "pp": "58.00",
        "pe": "12.00",
        "frei": "0.00",
        "abzug": "KEIN",
        "fabo": false,
        "kinder": []
      },
      "vertrag": {
        "id": 21,
        "person_id": 1,
        "zeit": "[2026-01-01,)",
        "brutto": "2500.00",
        "stunden": "38.50",
        "teiler": "143.00",
        "kv": null
      },
      "tarif": {
        "id": 31,
        "region": "Wien",
        "zeit": "[2026-01-01,2027-01-01)",
        "werte": {
          "sv_dn": "0.1737",
          "sv_dg": "0.2123",
          "lst_satz": "0.30",
          "lst_abzug": "453.55",
          "kommst": "0.03",
          "db": "0.037",
          "dz": "0.0036",
          "bv": "0.0153",
          "dga_woche": "2.00"
        }
      },
      "extras": {"dga_wochen":5}
    },
    "ergebnis": {
      "monat": 6,
      "jahr": 2026,
      "geldbrutto": "2500.00",
      "sachbezug": "0.00",
      "sv_bmg": "2500.00",
      "sv_basis": "2500.00",
      "sv": "434.25",
      "lst_bmg": "2007.75",
      "lst": "136.78",
      "sonderzahlungen": "0.00",
      "svsonder": "0.00",
      "lst_sb": "0.00",
      "sz_im_sechstel": "0.00",
      "sz_tarif": "0.00",
      "netto": "1928.97",
      "sobz": "0.00",
      "auszahlung": "1928.97",
      "gewerkschaft": "0.00",
      "ecard": "0.00",
      "steuerfreie_zuschlaege": "0.00",
      "dienstg_sv": "530.75",
      "dienstg_svsonder": "0.00",
      "dg_uebernahme": "0.00",
      "kommst": "75.00",
      "db": "92.50",
      "dz": "9.00",
      "bv": "38.25",
      "dga": "10.00",
      "dg_gesamt": "3255.50"
    }
  }
}
```

**Rückgabe** `{"id":61,"revision":1}`

**Fehlerfall.** Ein zweiter Schreibversuch mit genau diesem Snapshot verletzt die Eindeutigkeit von Person, Monat und Revision. Der Dienst meldet `{"code":"BEREITS_ABGERECHNET","feld":"monat"}`. Die API ordnet den Fehler HTTP 409 zu.

## 8. Änderungen und nächste Prüfungen

| Datum | Anlass | Entscheidung für den Entwurf |
|:--|:--|:--|
| 16.12.2026 | Übergaben zwischen den vier Fachbereichen | REST-Aufrufe und interne Operationen anhand des Juni-Laufs mit Person 1, Profil 11, Vertrag 21 und Tarif 31 festgelegt. |
| 17.12.2026 | Monatssicht für die Lohnmaske | L4 für die Zustände BEREIT, LUECKE und ABGESCHLOSSEN ergänzt. A3 nutzt die nach Konto gefilterte Sicht `ma_monatsliste`. |
| 17.12.2026 | Nachvollziehbarkeit der Vorschau und Korrektur | In L3 den Rechenweg ergänzt. Die Beispiele zeigen den Tarifwechsel in V3, den Verlauf von L4 und die korrigierte Jahresliste A3. |
| 18.12.2026 | Abgrenzung der A1-Planung | Eingabeformen, Rechte und Übergaben präzisiert. Die Kontrollfälle beschreiben die erwartete Wirkung für die spätere Integration. |

**Änderungsverfahren.** Eine Änderung erhält ein Issue mit Schnittstellen-ID, Grund, betroffenen Nutzern und einem Beispiel vor und nach der Anpassung. Anbieter und ein nutzender Bereich prüfen den Pull Request gemeinsam. Beispieldaten, Vertragstests, Dokumentation und Changelog ändern sich im selben Stand. Rückwärtskompatible Ergänzungen bleiben unter `/api/v1`. Für inkompatible Änderungen wird eine neue Hauptversion vereinbart und der Umstieg dokumentiert.

| Zeitpunkt | Geplanter Nachweis |
|---|---|
| A1 · Feedback am 21.12.2026 | Die vier Bereiche erklären den Übergabefall und klären die offenen Fachregeln für Kinder, rückwirkende Änderungen und Tarifparameter. |
| A2 · 14.01.2027 | React zeigt gekennzeichnete Testantworten. Jede fachliche Ansicht soll mindestens einen Fehlerfall anzeigen. |
| A3 · 28.01.2027 | Die PV legt einen Juni-Lauf über React, Python und PostgreSQL an. Konto 41 lädt seinen Beleg. Für Konto 42 sperrt die API den direkten Zugriff. |
| A4 · 26.02.2027 | Das Team prüft alle sieben Fälle, Historie, Korrektur, Rollen, Berichte und PDF. Jedes Ergebnis verweist auf den geprüften Git-Stand. |

**Grundlagen.** Projektbeschreibung S. 3–4 und 8–9, [Projektplan, S. 12–19 und 30](PayCore_Projektplan_A1.pdf), [Relationenschema und geplante Datenprüfungen](RELATIONEN.md) sowie die sieben Wiener Unterrichtsfälle.

## 9. Gemeinsamer Kontrollfall für die Planung

Die folgenden Übergaben lassen sich im Feedbackgespräch anhand der Beispiele nachverfolgen. Die späteren Integrationstests sollen dieselben Werte prüfen.

| Übergabe | Vergleich im Erfolgsfall | Gezielte Abweichung und erwartete Reaktion |
|---|---|---|
| Ristic → Vitorovic · P3, P4, I1 | Testgasse 1 bleibt im Juni mit Profil 11 erhalten. Ab Juli erscheint Ring 8 mit Profil 12. | Ein Anteil von 0,75 führt zu 422. Die bisherige Profilversion bleibt unverändert. |
| Vitorovic → Strainovic · V2, I2, L4 | Juni liefert 11, 21 und 31. Juli liefert 12, 22 und 32. | Nach Vertragsende meldet L4 im Oktober LUECKE. V2 liefert 409 für `vertrag`. |
| Strainovic → Rajkovic · I3, I5, A1 | 2.500,00 € minus 434,25 € SV und 136,78 € LSt ergeben 1.928,97 €. Die gespeicherte Ausgabe muss centgenau übereinstimmen. | Bei zwei konkurrierenden Erstabschlüssen darf nur einer die Lauf-ID erhalten. Der zweite Aufruf endet mit 409. |
| Rajkovic → Mitarbeiterportal · I4, A2, A3 | Konto 41 kann Lauf 61 öffnen. Nach L2 zählt nur 62 in der Jahresübersicht. | Konto 42 erhält 403 für den fremden Beleg. Der Server liefert weder PDF-Daten noch DG-Werte. |
