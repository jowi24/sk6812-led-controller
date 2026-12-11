# Risikomanagement v0.5 (20.10.2026)

Frage: Was kann schiefgehen, wenn wir das PCB v0.5 so bestellen, wie es ist?

Für jedes Risiko steht hier:
- wie wahrscheinlich es ist (W) und wie schwer die Folgen wären (S),
- was wir **vor der Bestellung** tun können,
- wie wir es **am Prototyp nachweisen**,
- wie es sich **danach korrigieren** lässt: per Firmware (FW), durch Umlöten (L) oder nur mit einer neuen Revision (Rev).

Grundlagen: [Entscheidungen v0.5](ENTSCHEIDUNGEN-v0.5.de.md), Schaltplan und Layout v0.5 (ERC 0, DRC 0 inkl. Schaltplanabgleich).

**Bewertung:** W und S jeweils 1 (gering) bis 3 (hoch). Priorität = W × S. Ab **6** muss vor der Bestellung etwas passieren oder das Risiko gilt als Prototyp-Pflichttest.

## Strategie

1. **Erst ein Prototyp-Los, keine Serie.** 5 Platinen bestellen, davon nur **2–3 bestücken lassen**. Die Mehrkosten sind gering, und die übrigen Leerplatinen dienen für Umbauten.
2. **Alles, was die Firmware nicht beheben kann, bekommt einen Platz zum Umlöten:**
   - Jedes Wertebauteil ist 0603, also mit Lötkolben tauschbar.
   - R28 lässt sich durch 0 Ω ersetzen, C20 kann wegfallen.
   - GPIO5 ist frei und liegt als Pad TP6 heraus, nutzbar für Fädeldrähte.
   - J5 (UART) ist unbestückt, aber als Notzugang vorhanden.
3. **Firmware zuerst defensiv:**
   - LEDs bleiben aus, bis der PD-Status bestätigt ist.
   - Standardgrenze 5 A.
   - Kein automatischer Wechsel auf eine höhere PD-Spannung.
4. **Vor der Bestellung prüfen:**
   - DFM-Prüfung des Fertigers und die Bauteilvorschau der CPL ansehen (Drehung, Pin 1).
   - Polarität von C7, C23, D1, D3–D7 und Pin 1 von U1–U6 in der 3D-Vorschau kontrollieren.

## A. Fertigung und Bestückung

| # | Risiko | W | S | P | Vor der Bestellung | Nachweis | Korrektur danach |
|---|---|---|---|---|---|---|---|
| A1 | **Falsche Drehung oder Pin 1 in der CPL** (v. a. U5 DFN, U6 VQFN, U2/U3/U4 SOT-23-5/6, Dioden). Häufigster Fehler bei Erstbestellungen. | 2 | 3 | **6** | In der Bauteilvorschau bzw. auf den Musterfotos des Bestückers jedes IC und jede Diode einzeln gegen den Siebdruck prüfen; Drehungen in der CPL ggf. korrigieren | Sichtprüfung der gelieferten Platinen vor dem ersten Einstecken | L: falsch gedrehte SOT/SOD-Teile umlöten; bei U5/U6 (DFN/QFN) nur mit Heißluft |
| A2 | **Lötfehler unter U5 (HUSB238, DFN 3×3) oder U6 (VQFN-HR 3×3).** Lötstellen nicht sichtbar. | 2 | 3 | **6** | Footprints mit Datenblatt abgeglichen (U5: Pad 11 = Massepad 1,65 × 2,38 mm; U6: TI-Footprint RJE); Massepad mit unterteilter Pastenschablone (KiCad-Standard) | Widerstand VBUS–GND und +5V–GND vor dem ersten Einstecken messen; Strom am Labornetzteil über USB-C-Trigger begrenzen | L: Heißluft nachlöten |
| A3 | **Elko-Höhe oder -Footprint passt nicht** (C23 SMD D6,3, C7 THT D8). | 1 | 1 | 1 | C23-Footprint CP_Elec_6.3x5.9 passt zur Höhe 6 mm im Datenblatt | Sichtprüfung | L: Elko liegend oder per Draht |
| A4 | **THT-Teile** (J4, J6, C7) werden bei vielen Bestückern nur gegen Aufpreis gelötet. | 2 | 1 | 2 | THT-Bestückung bestellen oder selbst löten | – | L: selbst löten |
| A5 | **Bauteil zum Bestellzeitpunkt vergriffen** | 1 | 2 | 2 | Kurz vor der Bestellung prüfen, solange der Bestand positiv ist | – | Zweitquellen stehen in ENTSCHEIDUNGEN (E4, E11) |

## B. USB-C und PD-Versorgung

| # | Risiko | W | S | P | Vor der Bestellung | Nachweis | Korrektur danach |
|---|---|---|---|---|---|---|---|
| B1 | **HUSB238 handelt mit manchen Ladern nicht wie erwartet aus** (Lader fällt auf 5 V, oder 9 V/2 A wird abgelehnt) | 2 | 2 | 4 | ISET = 2 A so gewählt, dass 18/20-W-Lader 9 V geben | Lader-Matrix: 5-V-Netzteil, PC-Port, 18 W, 20 W, 45 W, 65 W; PD_STATUS per I²C und VBUS_SENSE loggen | FW: andere PDO per I²C wählen. L: R31 (ISET) oder R30 (VSET) tauschen, Werte aus Datenblatt-Tabelle 6/7 |
| B2 | **Per I²C gewählte PDO wird mit zu wenig Strom angefordert** (nicht dokumentiert, ob voller PDO-Strom) | 2 | 2 | 4 | – | Leistung bei 15/20 V schrittweise erhöhen; mit PD-Analysator oder USB-Messgerät prüfen, ob der Lader abschaltet | FW: Leistungsgrenze auf ausgehandelten Strom = 2 A setzen; ggf. höhere Spannung statt höherem Strom wählen |
| B3 | **Hot-Plug an schwacher 5-V-Quelle:** ≈ 80 µF an VBUS, Quelle geht in Überstromabschaltung (Hiccup) | 1 | 2 | 2 | – | Anstecken an PC-Port, alter USB-A-Lader mit A-auf-C-Kabel | L: C23 (Elko) weglassen, dann ≈ 30 µF |
| B4 | **Spannungsspitze über 26 V am TPS51396A** (TVS klemmt erst bei ~35 V, E13) | 1 | 3 | 3 | Bewusst akzeptiert: geregelte PD-Lader, HUSB238-Überspannungsschutz, Dämpfung durch C23 | Oszilloskop an VBUS beim Anstecken, bei 20 V und Lastabwurf 5 A → 0 (Strip aus) | FW: bevorzugt 9 V anfordern, das gibt die größte Reserve |
| B5 | **D+/D− des HUSB238 offen**, aber BC1.2-Erkennung nach 1,5 s ohne PD stört trotzdem? | 1 | 1 | 1 | D+/D− des HUSB238 sind nicht mit USB verbunden | USB-Enumeration am PC | – |
| B6 | **Kein PD_OK-Pin mehr** (HUSB238 hat keinen PG): Firmware sieht den Contract nur per I²C | 1 | 2 | 2 | – | I²C-Kommunikation mit Adresse 0x08 testen | FW: VBUS_SENSE als Rückfallebene. L: GPIO5 (TP6) ist frei für spätere Signale |
| B7 | **ESP-Reset beim PDO-Wechsel oder Hard-Reset** (VBUS kurz auf 0/5 V) | 2 | 1 | 2 | – | Wechsel 9 → 20 → 9 V unter Last | FW: nur auf Wunsch wechseln, LEDs vorher aus, Fehlerzähler im NVS gegen Reset-Schleifen. **20.11.: eingetreten** mit Lenovo 65 W bei 15-V-Anfrage ≈ 1 s nach dem Einstecken (VBUS weg, Safe Mode) → FW wechselt frühestens nach 5 s, [Protokoll](PROTOKOLL-PD-NETZTEIL-2026-11-20.de.md) |

## C. 5-V-Wandler (TPS51396A)

| # | Risiko | W | S | P | Vor der Bestellung | Nachweis | Korrektur danach |
|---|---|---|---|---|---|---|---|
| C1 | **Wandler startet nicht oder schwingt** (Layout Hot-Loop, FB-Führung) | 1 | 3 | 3 | Hot-Loop C9/C10/C11 ≈ 4 × 5 mm auf einer Lage, FB weg von SW; Werte nach TI-Tabelle 8-2 | Labornetzteil 5/9/20 V mit Strombegrenzung; Ausgang, Rippel und Sprungantwort 0 → 3 A | L: Cff C14 (47–330 pF) und Ausgangskondensatoren anpassen |
| C2 | **Zu heiß bei hoher Last** (2 Lagen, 1 oz, ~1,4 W in U6 und ~1,4 W in Q2 bei 7 A) | 2 | 2 | 4 | GND-Kupfer und Vias an U6 maximiert, NC-Pins 10/16 an GND, Kupferflächen an Q2 | Wärmebild oder Thermoelement bei 3/5/7 A, 30 min, im Gehäuse unter dem TV-Schrank | FW: Grenze 5 A (Standard), bei Bedarf weniger; 9 V statt 20 V. L: Kühlkörper auf Q2/L1 kleben |
| C3 | **Kein Start ohne PD** (EN-Teiler) | 1 | 2 | 2 | R16 = 100k (E3) | Start an 4,75 V Labornetzteil | L: R16 ändern |
| C4 | **EN über 6 V bei 20 V** (Klemmung durch Z-Diode bei kleinem Strom) | 1 | 3 | 3 | Rechnung ≤ 5,4 V | EN-Spannung bei 20 V messen | L: R16 kleiner oder andere Z-Diode |
| C5 | **Strombegrenzung oder Unterspannung schaltet ab** (UVP-Latch, z. B. bei Kurzschluss im Strip): Platine bleibt aus bis zum Neustecken | 2 | 1 | 2 | Bewusst so (sicherer Zustand, E8) | Kurzschluss am Strip-Ausgang testen | Doku: neu stecken |
| C6 | **Nur 5 V (ohne PD):** Ausgang 4,3–4,6 V, PGOOD flackert | 3 | 1 | 3 | – | Messen an 5-V-Netzteil | FW: PGOOD unter 6 V VBUS nur als Hinweis werten, Helligkeit begrenzen |
| C7 | **Spulenfiepen im Standby** | 1 | 1 | 1 | OOA-Modus (immer > 25 kHz) | Hören im Leerlauf | L: R14/R15 für anderen Modus |

## D. Strip-Schalter, Daten, Ausgang

| # | Risiko | W | S | P | Vor der Bestellung | Nachweis | Korrektur danach |
|---|---|---|---|---|---|---|---|
| D1 | **Einschalten des Strips lässt +5 V einbrechen** (ESP-Reset) – trotz sanftem Einschalten | 1 | 2 | 2 | C7 vor Q2, Rampe ≈ 1 ms (E1) | Oszilloskop: +5 V und 3,3 V beim Einschalten mit realem Strip, auch langer Strip | L: C20 größer (100 nF) für langsamere Rampe |
| D2 | **Q2 wird beim langsamen Ausschalten unter Last heiß** | 1 | 2 | 2 | Rechnung ≤ 140 mJ im schlechtesten Fall | Ausschalten bei voller Last mehrfach | FW: LEDs vor dem Ausschalten schwarz → Q2 schaltet stromlos. L: C20 kleiner, R28 = 0 Ω |
| D3 | **Q2 schaltet nicht voll durch** (Vgs nur ≈ −4,5 V, bei 5-V-Betrieb ≈ −4 V) | 1 | 2 | 2 | AOD4185: Rds(on) bei −4,5 V spezifiziert | Spannungsabfall an Q2 bei 5 A messen | L: R11 größer (z. B. 220k) |
| D4 | **Datensignal nicht sauber** (Flackern am Strip-Anfang) | 1 | 2 | 2 | 74AHCT1G125 auf 5 V, 330 Ω, ESD-Diode D5 | 80 LEDs und langer Strip, Oszilloskop an DATA_OUT | L: R7 anpassen (100–470 Ω) |
| D5 | **Rückspeisung über J6** (jemand speist dort ein) → Überspannungs-Latch | 1 | 2 | 2 | Siebdruck „OUT – keine Einspeisung“, Doku | – | Doku |
| D6 | **Strip-Leitung zu dünn für den Strom, keine Sicherung** → Erwärmung | 1 | 3 | 3 | Bewusst (E8); Doku: Inline-Sicherung passend zum Kabel | – | FW: Leistungsgrenze; Inline-Sicherung im Kabel |

## E. ESP32-C3, USB, Funk

| # | Risiko | W | S | P | Vor der Bestellung | Nachweis | Korrektur danach |
|---|---|---|---|---|---|---|---|
| E1 | **WLAN-Empfang zu schlecht unter dem TV-Schrank** (vorher −74 dBm mit NodeMCU) | 2 | 2 | 4 | Antenne bündig am Rand, Kupfer-Sperrfläche ±5,5 mm auf beiden Lagen | RSSI am Einsatzort gegen NodeMCU vergleichen | Platine so montieren, dass die Antenne frei liegt; kein Metall davor. Rev: WROOM-02U mit externer Antenne (pinkompatibel, Modul kürzer – Footprint vor Einsatz prüfen) |
| E2 | **USB-Enumeration klappt nicht oder ist instabil** | 1 | 2 | 2 | D+/D− als Paar ohne Vias, ΔL 1,3 mm, USBLC6 von ST | Flashen über USB-C, `esptool chip_id`, Dauer-Log | J5 UART-Notzugang (Stiftleiste nachlöten) mit BOOT-Taster |
| E3 | **Boot-Modus falsch** (Strapping GPIO2/8/9) | 1 | 3 | 3 | Pull-ups R4/R5/R6 10k, BOOT-Taster an GPIO9 | Normalstart und Download-Modus (BOOT + RESET) | L: Pull-ups prüfen |
| E4 | **Status-LED KT-0603G zu dunkel/hell** bei 1 kΩ | 1 | 1 | 1 | – | Sichtprüfung | L: R8 ändern; FW: PWM |

## F. Firmware-Abhängigkeiten (kein Hardwarerisiko, aber Funktion)

| # | Thema | Maßnahme |
|---|---|---|
| F1 | diyHue-Sketches kennen weder HUSB238 noch Leistungsgrenzen | Pinbelegung bleibt kompatibel; die Grundfunktion (LEDs, Taster, MOSFET) läuft mit den Original-Sketches. Ohne I²C bleibt es bei 9 V/2 A ≈ 3,2 A Strip, das reicht fürs Ambilight. |
| F2 | ESPHome-Konfiguration | Eigene Komponente oder Lambda für HUSB238 (I²C 0x08: PD_STATUS0/1, SRC_PDO_x, SRC_PDO, GO_COMMAND) |
| F3 | Leistungsgrenze | ABL (automatische Helligkeitsbegrenzung) aus Strom × Spannung × 0,85, Standard 5 A |

## Bewertung: Kann bestellt werden?

**Ja, als Prototyp-Los.** Kein Risiko hat Priorität 9. Die Risiken mit Priorität 6 (A1, A2) sind reine Bestückungsthemen und vor der Bestellung beherrschbar (CPL-Vorschau). Alle Funktionsrisiken lassen sich per Firmware oder durch Tausch von 0603-Bauteilen korrigieren. Ausnahmen, die eine neue Revision bräuchten:
- dauerhafter Überspannungsschutz (B4, bewusst akzeptiert),
- Funkempfang, wenn er trotz freier Antenne nicht reicht (E1 → WROOM-02U).

## Prüfliste vor der Bestellung

- [ ] DFM-Prüfung des Fertigers ohne Fehler
- [ ] Bauteilvorschau/Musterfotos: Drehung und Pin 1 aller ICs, Dioden, Elkos (A1)
- [ ] BOM- und CPL-Bezeichner identisch (`python3 scripts/make_bom.py`, `hardware/scripts/fab5.sh`)
- [ ] Bestände positiv
- [ ] 5 Leerplatinen, 2–3 bestückt; THT-Teile (J4, J6, C7) selbst löten oder mitbestellen

## Prüfplan Prototyp (Reihenfolge)

1. Sichtprüfung, Widerstand VBUS/+5V/+3V3 gegen GND (A1, A2).
2. Labornetzteil 5 V mit 200 mA Strombegrenzung über USB-C-Trigger oder an TP1: Ruhestrom, +5 V, +3,3 V (C1, C3).
3. Flashen über USB-C (E2, E3); I²C zum HUSB238, PD_STATUS lesen (B6).
4. Lader-Matrix (B1, B2, B3, C6), EN-Spannung bei 20 V (C4).
5. Strip ein/aus mit Oszilloskop (D1, D2), Datensignal (D4).
6. Last 3/5/7 A, Temperaturen nach 30 min (C2, D3).
7. Kurzschluss am Ausgang (C5), PDO-Wechsel unter Last (B7).
8. WLAN am Einsatzort (E1).
