# PayCore · Relationenschema und Lesesichten

**A1 · Datenbankentwurf · PostgreSQL · Wien 2026 · 18.12.2026**

Der Entwurf für das Schema `paycore` umfasst sieben Tabellen mit insgesamt 47 Spalten, acht Fremdschlüsseln und drei abgeleiteten Sichten für die Lohnmaske, das Mitarbeiterportal und die Auswertung. Die Regeln gelten für die spätere Implementierung. Ein Beispiel verbindet alle vier Bereiche. Person 1 erhält im Juni das Profil 11, den Vertrag 21 und den Tarif 31. Der erste Abschluss erzeugt Lauf 61. Die Korrektur erzeugt Lauf 62 und lässt 61 im Archiv.

[Projektplan, S. 12–14](PayCore_Projektplan_A1.pdf) · [Schnittstellen und JSON-Beispiele](SCHNITTSTELLEN.md)

**Warum PostgreSQL?** Ein Gehaltswechsel betrifft mindestens zwei Vertragsstände. Eine Transaktion sichert beide Änderungen gemeinsam. Bereichstypen mit Ausschlussregeln verhindern auch bei parallelen Eingaben überlappende Verträge. Eine Prüfung allein in der Eingabemaske könnte zwei gleichzeitige Änderungen zulassen. Das Team plant dafür die Erweiterung `btree_gist` bei der lokalen Einrichtung ein.

**Warum Verweise und Kopien?** Die Versionsschlüssel im Lauf führen zum verwendeten Profil, Vertrag und Tarif. Zusätzlich bewahrt jeder Lauf eine unveränderliche Kopie der Eingaben und Ergebnisse. So lässt sich ein Beleg auch nach einer rückwirkenden Änderung ohne Neuberechnung anzeigen. Das kostet zusätzlichen Speicher. Kinder, Ansprüche und Tarifwerte werden für den Abschluss deshalb nur einmal kopiert. Für aktuelle Änderungen bleiben die dafür vorgesehenen Tabellen maßgeblich.

## 1. Schlüssel und Beziehungen

**PK** bezeichnet den Primärschlüssel, **FK** einen Fremdschlüssel und **UQ** eine Eindeutigkeitsregel. Nur die mit **NULL** gekennzeichneten Spalten der Basistabellen dürfen leer bleiben. Als PV wird die Personalverrechnung bezeichnet, als MA ein Mitarbeiterkonto. DN und DG stehen für Dienstnehmer und Dienstgeber. Ein Gedankenstrich in der Spalte „Vorgabe“ bedeutet, dass es keinen expliziten Standardwert gibt. Für jede `id` ist `bigserial` vorgesehen. PostgreSQL speichert sie als `bigint` mit eigener Sequenz. Ein zusammengesetzter Fremdschlüssel verlangt, dass beide Werte gemeinsam in derselben Zielzeile vorkommen.

| FK | Von | Nach | Zulässige Zuordnung |
|---|---|---|---|
| 1 | `profil.person_id` | `person.id` | Ein Profil gehört zu genau einer Person. Je Person sind null oder mehrere Profilstände möglich. |
| 2 | `kind.profil_id` | `profil.id` | Ein Kinderdatensatz gehört zu einem Profilstand. Zu einem Stand können beliebig viele oder keine Kinderdatensätze gehören. |
| 3 | `vertrag.person_id` | `person.id` | Eine Version gehört zu einer Person. Eine Person kann mehrere Vertragsstände oder noch keinen besitzen. |
| 4 | `konto.person_id` | `person.id` | Eine Person besitzt höchstens ein MA-Konto. Jedes MA-Konto gehört genau einer Person. Bei ADMIN und PV fehlt der Personenbezug. |
| 5 | `lauf.person_id` | `person.id` | Pro Person sind null oder mehrere Läufe möglich. Ein Lauf gehört genau einer Person. |
| 6 | `lauf(profil_id, person_id)` | `profil(id, person_id)` | Ein Lauf verwendet genau eine eigene Profilversion. Eine Version kann in beliebig vielen Läufen vorkommen. |
| 7 | `lauf(vertrag_id, person_id)` | `vertrag(id, person_id)` | Ein Lauf verwendet genau eine eigene Vertragsversion. Eine Version kann in beliebig vielen Läufen vorkommen. |
| 8 | `lauf.tarif_id` | `tarif.id` | Ein Lauf verwendet einen Wiener Tarifstand. Beliebig viele Personen und Monate können denselben Tarifstand verwenden. |

Im ER-Diagramm auf S. 13 entsprechen die beiden zusammengesetzten Verweise FK¹ und FK² den Nummern 6 und 7 dieser Tabelle.

**Warum die Schlüsselpaarung zählt.** Vertrag 23 existiert und gilt im Juni. Er gehört aber Person 2. Der Versuch, ihn im Lauf für Person 1 zu verwenden, scheitert an FK 7, da das Paar (23, 1) fehlt. Der Vertrag 22 gehört dagegen Person 1. Im Juni sperrt ihn die Zeitprüfung, da er erst am 1. Juli beginnt. Der geplante Test DB09 unterscheidet diese Fehler.

Alle Fremdschlüssel verwenden das PostgreSQL-Standardverhalten `NO ACTION` für Änderungen und Löschungen. Es gibt keine automatische Kaskadenlöschung. Personen- und Kontostatus sind getrennt. Das Ende eines Vertrags ergibt sich aus der oberen Datumsgrenze. Ein archivierter Lauf bleibt erhalten.

## 2. Tabellen mit Attributen und Wertebereichen

### person · Personalstamm

| Attribut | SQL-Typ | Vorgabe | Schlüssel und Bedeutung |
|---|---|---|---|
| `id` | bigserial | Sequenz | PK. Stabile interne Kennung. |
| `pnr` | text | – | UQ. Personalnummer, nach Entfernen äußerer Leerzeichen nicht leer. Beispiel P0001. |
| `geburt` | date | – | Geburtsdatum. Ein ungültiges Kalenderdatum ist unzulässig. Altersgrenzen prüft die Fachlogik. |
| `aktiv` | boolean | true | Steuert die Auswahl in der PV-Lohnmaske. Historische Belege bleiben erhalten. |

### profil · Stand der persönlichen Abrechnungsmerkmale

| Attribut | SQL-Typ | Vorgabe | Schlüssel und Bedeutung |
|---|---|---|---|
| `id` | bigserial | Sequenz | PK. Jede Fassung erhält eine neue ID. |
| `person_id` | bigint | – | FK 1. Zusammen mit `id` eindeutig als Ziel von FK 6. |
| `zeit` | daterange | – | Volle Monate, keine Überschneidung je Person. |
| `vorname` | text | – | Vorname, nach Entfernen äußerer Leerzeichen nicht leer. |
| `nachname` | text | – | Nachname, nach Entfernen äußerer Leerzeichen nicht leer. |
| `adresse` | text | – | Anschrift zum gültigen Stand, nach Entfernen äußerer Leerzeichen nicht leer. |
| `pp` | numeric(12,2) | 0 | Monatliche Pendlerpauschale in EUR, mindestens 0. |
| `pe` | numeric(12,2) | 0 | Monatlicher Pendlereuro in EUR, mindestens 0. |
| `frei` | numeric(12,2) | 0 | Monatlicher Freibetrag in EUR, mindestens 0. |
| `abzug` | text | KEIN | Genau einer der Werte KEIN, AVAB oder AEAB. |
| `fabo` | boolean | false | Familienbonus für diesen Stand bestätigt. Die Fachlogik prüft dazu den Kinderbestand. |

### kind · Anspruch je Profilversion

| Attribut | SQL-Typ | Vorgabe | Schlüssel und Bedeutung |
|---|---|---|---|
| `id` | bigserial | Sequenz | PK der konkreten Zeile innerhalb des Datenbestands. |
| `profil_id` | bigint | – | FK 2. Die Gültigkeit folgt aus dem zugehörigen Profil. |
| `geburt` | date | – | Geburtsdatum des Kindes als Grundlage der Altersprüfung. |
| `anteil` | numeric(3,2) | – | Zulässig sind 0,00, 0,50 und 1,00. Der Wert 0,75 wird zurückgewiesen. |
| `anspruch` | boolean | false | Bestätigter Anspruch. Die fachliche Zulässigkeit prüft der Profildienst. |

**Profilwechsel P3.** Der Dienst sperrt den bisherigen Stand für die Dauer der Transaktion, setzt sein exklusives Ende auf den ersten Tag des neuen Zeitraums und speichert das neue Profil samt gültiger Kinderliste. Unveränderte Kinderdaten erhalten im neuen Profil eigene Zeilen. Bei einem Fehler setzt der Dienst den gesamten Wechsel zurück. Der Test DB06 soll nachweisen, dass bei einem ungültigen Anteil im neuen Profil 13 das Profil 12 bestehen bleibt.

### vertrag · Vertragsversion

| Attribut | SQL-Typ | Vorgabe | Schlüssel und Bedeutung |
|---|---|---|---|
| `id` | bigserial | Sequenz | PK der Vertragsversion. |
| `person_id` | bigint | – | FK 3. Zusammen mit `id` eindeutig als Ziel von FK 7. |
| `zeit` | daterange | – | Volle Monate, keine Überschneidung je Person. |
| `brutto` | numeric(12,2) | – | Vertragliches Monatsbrutto in EUR, größer als 0. |
| `stunden` | numeric(5,2) | – | Wochenarbeitszeit in Stunden, größer als 0. |
| `teiler` | numeric(6,2) | – | KV-Teiler für Überstunden, größer als 0. |
| `kv` | text | NULL | Optionale Bezeichnung des Kollektivvertrags. |

### tarif · Berechnungsparameter

| Attribut | SQL-Typ | Vorgabe | Schlüssel und Bedeutung |
|---|---|---|---|
| `id` | bigserial | Sequenz | PK des Parameterstands. |
| `region` | text | – | Nach Entfernen äußerer Leerzeichen nicht leer. Abschlüsse im Pflichtkern verlangen Wien. |
| `zeit` | daterange | – | Volle Monate, keine Überschneidung je Region. |
| `werte` | jsonb | – | Nicht leeres Objekt. Der Rechendienst prüft die je Fall benötigten Schlüssel, Sätze und Grenzwerte. |

Der Datenentwurf verwendet für den ersten Referenzfall neun Werte, darunter `sv_dn`, `sv_dg`, `lst_satz` und `dga_woche`. Das Beispiel in V3 dokumentiert alle neun. Dieser Ausschnitt deckt nur Fall 1 ab. Für weitere Fälle prüft der Rechendienst die Vollständigkeit des Parametersatzes vor der Freigabe.

### konto · Zugriff

| Attribut | SQL-Typ | Vorgabe | Schlüssel und Bedeutung |
|---|---|---|---|
| `id` | bigserial | Sequenz | PK des Kontos. Die API bezieht ihn aus der Sitzung. |
| `login` | text | – | UQ. Anmeldename, nach Entfernen äußerer Leerzeichen nicht leer. |
| `hash` | text | – | Ausschließlich Passwort-Hash, nach Entfernen äußerer Leerzeichen nicht leer. Dieser Wert darf in keiner API-Antwort erscheinen. |
| `rolle` | text | – | Genau eine Rolle aus ADMIN, PV, MA. |
| `person_id` | bigint | NULL | UQ und FK 4. Für MA zwingend belegt, für ADMIN und PV zwingend NULL. |
| `aktiv` | boolean | true | Sperrt bei false die Kontonutzung. Die MA-Liste enthält nur aktive Konten. |

### lauf · Unveränderlicher Monatsabschluss

| Attribut | SQL-Typ | Vorgabe | Schlüssel und Bedeutung |
|---|---|---|---|
| `id` | bigserial | Sequenz | PK der konkreten Revision, z. B. 61 oder 62. |
| `person_id` | bigint | – | FK 5 und Teil der beiden zusammengesetzten Fremdschlüssel 6 und 7. |
| `monat` | date | – | Erster Kalendertag eines Monats im Jahr 2026. |
| `revision` | integer | – | Positiv. UQ über `(person_id, monat, revision)`. Erstabschluss 1, danach lückenlos aufsteigend. |
| `profil_id` | bigint | – | FK 6 gemeinsam mit `person_id`. |
| `vertrag_id` | bigint | – | FK 7 gemeinsam mit `person_id`. |
| `tarif_id` | bigint | – | FK 8. Beim Anlegen muss der Wiener Stand den Monat abdecken. |
| `eingabe` | jsonb | – | Nicht leeres Objekt mit den im Abschluss verwendeten Daten. Bei einer Korrektur enthält es auch Grund und Vorgänger-ID. |
| `ergebnis` | jsonb | – | Nicht leeres Objekt mit DN- und DG-Werten. `auszahlung` ist ein Dezimalstring mit zwei Nachkommastellen. |
| `erstellt` | timestamptz | now() | Zeitstempel des Transaktionsbeginns. Die Revision legt die Reihenfolge fest. |

**Arbeitsteilung der Prüfungen.** Die Datenbank prüft das Datumsformat, die Grenzen, die Personenbindung und die zeitliche Deckung. Die numerischen Geld- und Vertragsfelder schließen `NaN` aus. Die API weist mehr als zwei Nachkommastellen bei Geld, Stunden, Teilern und Anteilen bereits vor der Typumwandlung zurück. So kann etwa 0,499 nicht durch Rundung zu einem erlaubten halben Anteil werden. Bei einem Lauf prüft SQL zusätzlich die abhängigen Felder `eingabe.profil.pnr`, `eingabe.vertrag.brutto`, `eingabe.vertrag.stunden` und `ergebnis.auszahlung`. Brutto und Stunden sind Dezimalstrings mit zwei Stellen nach dem Punkt. Der Python-Dienst füllt und prüft das vollständige Objekt nach I5 einschließlich Kindern, Zuschlägen und Tarifparametern. Er verwendet ausschließlich serverseitig ermittelte Ergebnisse. Die konkreten Objektbeispiele stehen in [I1–I5](SCHNITTSTELLEN.md).

## 3. Gültigkeit, Integrität und Korrektur

**Monatsgrenzen.** Das Intervall `[2026-01-01,2026-07-01)` schließt den 1. Jänner ein und endet vor dem 1. Juli. Der 30. Juni gehört zu Vertrag 21. Der 1. Juli gehört zu Vertrag 22. Ein leeres oberes Ende steht für unbegrenzte Gültigkeit. Die Spanne darf nicht leer sein und benötigt einen endlichen Anfang. Beginn und gegebenenfalls Ende fallen auf einen Monatsersten.

**Genau ein passender Stand.** Die Erweiterung `btree_gist` ermöglicht die drei Ausschlussregeln. Bei Profil und Vertrag schließt jede Regel eine Überschneidung der Zeiträume für dieselbe Person aus. Beim Tarif tritt die Region an die Stelle der Person. Damit existiert höchstens ein passender Stand. Eine Lücke bleibt zulässig, etwa nach einem Austritt. Für den Abschluss müssen alle drei Stände vorhanden sein. Der geplante Trigger `monatsstand` prüft ihre Gültigkeit beim Einfügen. Der Dienst und die Datenbank sperren die gelesenen Versionen bis zum Transaktionsende gegen konkurrierende Änderungen.

**Erstabschluss und Korrektur.** Lauf 61 enthält Juni, Revision 1 und keinen Vorgänger. Bei Revision 2 prüft der Trigger den nicht leeren Text `grund` und den numerischen Verweis `vorgaenger` auf die unmittelbar vorangehende Revision derselben Person im selben Monat. Beispiel für die zusätzlichen Felder ist `{"grund":"Kontrolllauf","vorgaenger":61}`. Zwei konkurrierende Korrekturen derselben Revision können wegen des eindeutigen Schlüssels nicht beide gespeichert werden. Die API meldet bei veraltetem Stand einen Konflikt. Der Trigger `append_only` verhindert UPDATE, DELETE und TRUNCATE auf `lauf`. Ein berechtigter Zugriff auf ID 61 kann daher weiterhin den damaligen Stand ausgeben.

**Rückwirkende Änderung als fachliche Entscheidung.** Der Zeitpunkt der Erfassung und der fachliche Gültigkeitsbeginn können auseinanderfallen. Im Entwurf wird ein im August gemeldeter Umzug per 01.07. als neuer Profilstand ab Juli erfasst. Der alte Stand endet vor Juli. Für einen bereits abgeschlossenen Juli bleibt das Original mit seiner alten Anschrift abrufbar. Die PV prüft den betroffenen Monat und startet nur bei begründetem Bedarf eine Korrektur über L2. Dabei lädt der Dienst die für Juli geltenden Stände und schreibt eine neue Revision. Es gibt keine automatische Neuberechnung aller Folgemonate.

Das Team plant mit ganzen Monaten, weil die sieben Referenzfälle keine Aufteilung von Grundbezügen nach Kalendertagen vorgeben. Bei einem Wechsel am 15. Juli fordert die Maske einen gültigen Monatsersten. Sie verschiebt kein Datum stillschweigend. Kollidiert ein nachträglicher Stand mit einer weiteren geplanten Version, darf er deren Gültigkeit nicht überschreiben. Die PV prüft den Verlauf und wählt einen konfliktfreien Zeitraum. Die Behandlung solcher Nachmeldungen und die Grenze auf volle Monate sind im Unterricht abzustimmen. Prüfidee für S5 ist ein separater Juli-Lauf mit anschließendem Adresswechsel und Korrektur. Das alte PDF muss die alte Adresse, das korrigierte die neue Adresse zeigen. Die Jahresansicht zählt Juli nur einmal. Die Kontrollkorrektur für Juni prüft ergänzend, ob beim unveränderten Betrag nur die neueste Revision zählt.

## 4. Abgeleitete Sichten für die Oberfläche

Sichten besitzen hier keine eigenen gespeicherten Zeilen. Die Schlüssel in der folgenden Tabelle beschreiben die Eindeutigkeit der Ergebnisse. Der Zugriff auf PostgreSQL erfolgt ausschließlich über den Server.

| Sicht | Eine Zeile je | Datenquelle | Verwendung |
|---|---|---|---|
| `lauf_aktuell` | Person und vorhandenem Monat | Höchste Revision aus `lauf` nach absteigender Sortierung der Revisionsnummern | Basis für A4 und die beiden weiteren Sichten. Alle zehn Spalten haben dieselben Namen und Typen wie in `lauf`. |
| `lohn_monatsbasis` | Aktiver Person und Monat 2026 | Person, zwölf Monatserste, gültige Profil-, Vertrags- und Tarifversionen sowie `lauf_aktuell` | Ivan Strainovic · Vorbereitung und Status der Lohnmaske für PV. |
| `ma_monatsliste` | Aktivem MA-Konto und vorhandenem Abrechnungsmonat | Konto mit Rolle MA über die zugehörige Person an `lauf_aktuell` gebunden | Rajkovic · Jahresansicht A3 und Auswahl der Monatsbelege. |

### lohn_monatsbasis · Lohnmaske der Personalverrechnung

**L4** verbindet die Lohnmaske mit dieser Sicht. Für `GET /lohnstatus?person_id=1&monat=2026-06` unter `/api/v1` prüft der Dienst die Rolle PV. Danach filtert er die Sicht mit der ID 1 und dem Monatsersten 2026-06-01. Vor der Korrektur erhält die Maske Lauf 61 mit Revision 1, danach Lauf 62 mit Revision 2. Die Auszahlung bleibt gleich.

| Spalten | SQL-Typen in gleicher Reihenfolge | Herkunft |
|---|---|---|
| `person_id`, `pnr`, `monat` | bigint, text, date | Aktive Person und Kalendermonat. Nach Abschluss kommt die Personalnummer aus dem gespeicherten Profil. |
| `profil_id`, `vertrag_id`, `tarif_id` | bigint, bigint, bigint | Bei Abschluss die gespeicherten Versionsschlüssel, sonst die für diesen Monat gültigen IDs. Fehlende Stände bleiben NULL. |
| `brutto`, `stunden` | numeric(12,2), numeric(5,2) | Vertragsbrutto in EUR und Wochenstunden. Bei Abschluss aus dem Snapshot, sonst aus der Vertragsversion. Bei fehlendem Vertrag NULL. |
| `lauf_id`, `revision`, `auszahlung` | bigint, integer, numeric(12,2) | Aktueller Lauf und bereits gespeicherte Auszahlung in EUR. Bei offenem Monat sind alle drei Werte NULL. |
| `status` | text | ABGESCHLOSSEN hat Vorrang. Ohne Lauf folgt LUECKE bei mindestens einer fehlenden Version, sonst BEREIT. |

Die Sicht verbindet jede aktive Person mit den zwölf Monatsersten 2026. Die äußeren Verknüpfungen erhalten auch Monate ohne gültige Daten. Die drei Ausschlussregeln und die Auswahl der höchsten Revision verhindern doppelte Zeilen. Der Status BEREIT bestätigt, dass die Versionen vorhanden sind. Vor dem Abschluss prüft L1 die Parameter und Eingaben erneut. Der Status LUECKE sperrt den Abschluss. Bei ABGESCHLOSSEN kann PV den Beleg öffnen oder eine begründete Korrektur über L2 anstoßen.

**Erwartete Anzeige für P0001 nach der Kontrollkorrektur**

| Monat | Profil / Vertrag / Tarif | Vertragsbrutto | Stunden | Lauf / Revision | Auszahlung | Status |
|---|---|---:|---:|---|---:|---|
| Juni | 11 / 21 / 31 | 2.500,00 € | 38,50 | 62 / 2 | 1.928,97 € | ABGESCHLOSSEN |
| Juli | 12 / 22 / 32 | 2.700,00 € | 38,50 | – | – | BEREIT |
| Oktober | 12 / – / 32 | – | – | – | – | LUECKE |

**Auswahl für L4.** Die Filterwerte für `person_id` und `monat` werden getrennt von der Abfrage übergeben. Die Zeitangabe der Oberfläche „Juni 2026“ entspricht im REST-Aufruf `2026-06` und in der Sicht dem Datum `2026-06-01`.

### ma_monatsliste · Eigene Monatsbelege

Die Sicht enthält genau fünf Spalten in dieser Reihenfolge. `konto_id bigint` bindet das aktive MA-Konto. `lauf_id bigint` bezeichnet den jüngsten Beleg. `monat date`, `revision integer` und `auszahlung numeric(12,2)` liefern den Monatsstand. DG-Kosten, Passwort-Hashes und die beiden vollständigen JSON-Objekte fehlen in dieser Projektion.

**Berechtigungsgrenze.** Die Sicht kennt alle aktiven MA-Konten mit Belegen. Der Server muss deshalb die Konto-ID aus der verifizierten Sitzung als ersten Parameter einsetzen. Die Anfrage enthält nur das gewünschte Jahr. Die Abfrage bindet für 2026 als Grenzen den 01.01.2026 und den 01.01.2027. Die API sortiert nach Monat, gibt `lauf_id` als `id` zurück, formatiert den Monat als `YYYY-MM`, liefert Geld als Dezimalstring und summiert die Auszahlungen. Fehlende Monate kennzeichnet React ausdrücklich. Eine Abrechnung über 0,00 € erscheint als vorhandener Beleg. Für einen fehlenden Monat gibt es keine Zeile.

Der direkte Abruf eines konkreten Laufs oder PDFs über A1 und A2 verwendet I4. Der geschützte Archivzugriff prüft dort die Rolle und die Zugehörigkeit zur Person erneut. Ein fremder Beleg führt zu HTTP 403. Der Server prüft den Zugriff auch dann, wenn die Oberfläche die Schaltfläche für fremde Daten ausblendet. Für die spätere Installation sind getrennte Datenbankrechte einzurichten. Anwendungskonten und Datenbankzugänge bleiben getrennt.

## 5. Geplante Prüfungen zur späteren Integration

Diese Fälle legen die erwarteten Ergebnisse für AP 3.1 bis 4.5 fest. Sie beschreiben den künftigen PostgreSQL-Entwurf. Die für A1 ausgeführten Unit-Tests betreffen ausschließlich die bereitgestellte Python-Vorlage.

Für jeden Fall wird ein eigener fiktiver Ausgangsstand vorbereitet. P0001 gehört zu Person 1 und Konto 41. Person 2 besitzt Konto 42. Das Beispiel für Juni verwendet 11, 21 und 31. Für den Wechsel im Juli sind 12, 22 und 32 vorgesehen. Vertrag 22 endet vor dem 1. Oktober. Lauf 61 bezeichnet den Erstabschluss, Lauf 62 seine Kontrollkorrektur. Abweichungen für Fehlersituationen stehen in der jeweiligen Zeile.

| ID | Bezug | Geplanter Versuch | Erwartetes Ergebnis |
|---|---|---|---|
| DB01 | P01, P04, P05 | Jeweils getrennt P0001 erneut anlegen, den 31.02.1999 wählen, Anteil 0,75 oder negative Pauschale eintragen. | Jede Eingabe wird abgelehnt. Die bisherigen Werte 58,00 € und 12,00 € bleiben erhalten. |
| DB02 | X2 | Ein MA-Konto ohne Person, ein zweites für Person 1 und ein PV-Konto mit Personenbezug anlegen. | Alle drei Zuordnungen scheitern. Konto 41 bleibt das einzige MA-Konto von Person 1. |
| DB03 | L05 | Lauf 61 speichern. Dann denselben Abschluss wiederholen und gesondert einen Lauf ohne Auszahlung anlegen. | Nur Revision 1 des ersten Versuchs bleibt gespeichert. |
| DB04 | A01, A03 | Die eigene Monatsliste für Konto 41 und 42 lesen. Konto 41 sperren und erneut abfragen. | Die Sicht liefert fünf Spalten. Nur das aktive Konto 41 sieht Lauf 61. |
| DB05 | P03 | Die Anschrift ab Juli ändern und anschließend den Juni-Beleg öffnen. Eine Überschneidung versuchen. | Profil 11 gilt im Juni, Profil 12 ab Juli. „Testgasse 1“ bleibt auf dem Juni-Beleg. Die Überschneidung scheitert. |
| DB06 | P03, P04 | Im August beim Wechsel von Profil 12 auf 13 einen ungültigen Kinderanteil von 0,75 einsetzen. | Der gesamte Wechsel wird zurückgesetzt. Profil 12 gilt im August weiterhin. |
| DB07 | V01–V03 | Vertrag 21 durch 22 zum 01.07. ablösen. Getrennt eine Überschneidung und einen Beginn am 15.07. versuchen. | Nur der Wechsel am Monatsersten gelingt. Die Vertragszeiträume grenzen lückenlos aneinander. |
| DB08 | V04, V05 | Tarif 31 mit 32 per Juli ablösen, einen überlappenden Tarif versuchen und Vertrag 22 zum 01.10. beenden. | Nur 32 gilt im Juli. September hat einen gültigen Vertrag, Oktober keinen. |
| DB09 | V02, L05 | Für Person 1 im Juni nacheinander Vertrag 23 von Person 2, Juli-Vertrag 22 oder Juli-Tarif 32 einsetzen. | Die Personenbindung sperrt 23. Die Zeitprüfung sperrt 22 und 32. |
| DB10 | L05 | Einen archivierten Lauf ändern oder löschen und das Archiv zu leeren versuchen. | Alle drei Versuche scheitern. Der ursprüngliche Stand bleibt lesbar. |
| DB11 | L05, A05 | Lauf 61 ohne Grund oder mit einer veralteten Vorgänger-ID korrigieren. | Beide Versuche scheitern. Es entsteht keine weitere Revision. |
| DB12 | A03–A05 | Nach Lauf 62 beide Archivfassungen lesen und die Juni-Summen bilden. | Nur Revision 2 zählt. Auszahlung 1.928,97 €, Brutto 2.500,00 €, DG-Aufwand 3.255,50 €. |
| DB13 | L01, L05 | Die Monatssicht für zwei aktive Personen im Jahr 2026 öffnen. | 24 eindeutige Zeilen. Bei Person 1 erscheint im Juni Lauf 62, im Juli der Status BEREIT. |
| DB14 | V04, V05, L01 | In drei offenen Monaten jeweils Profil, Vertrag oder Tarif weglassen. | Jeder betroffene Monat bleibt mit LUECKE sichtbar. L3 und L1 sind gesperrt. |
| DB15 | L05 | Nach der Juni-Korrektur die Anschrift für Juli wechseln und die Person anschließend deaktivieren. | Der Wechsel lässt die archivierten Werte unberührt. Die PV-Monatsliste blendet die inaktive Person aus. Beide Revisionen bleiben im Archiv. |

Beim späteren Durchlauf dokumentiert die zuständige Person für jede ID den geprüften Git-Stand, das Datum, den Ist-Wert und eine mögliche Abweichung. Für S5 werden zusätzlich beide PDF-Fassungen des rückwirkend korrigierten Juli verglichen.
