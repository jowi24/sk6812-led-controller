# Design-Review Schaltplan v0.4 (18.10.2026)

> **Abgelöst durch [Entscheidungen v0.5](ENTSCHEIDUNGEN-v0.5.de.md) (19.10.2026).** U5 ist jetzt der **HUSB238_002DD** (max. 20 V, I²C 0x08, PDO-Liste lesbar), nicht mehr CH224A. Die CH224A-Aussagen unten sind historisch und an den markierten Stellen korrigiert: Der CH224A kann per I²C **keine PDO-Liste lesen und kein PPS/AVS** (nur CH224Q), aber 28 V anfordern – mehr als TPS51396A (26 V) und SMBJ22A vertragen. Dieses Dokument wird nicht weiter gepflegt.

> **Update 19.10.2026: alle Befunde 1–6 und 9 im Schaltplan umgesetzt**, siehe Abschnitt „Umsetzung“ am Ende. 7 erledigt, 8 teilweise (Lieferbarkeit ja, Herstellerstatus offen) (Abschnitt „Lieferbarkeit LCSC“).

Grundlage: eigene Kurzfassung der „Design Review Checklist: Essentials“ (Predictable Designs), Abschnitt Schaltplan.
Status: ✅ erfüllt · ⚠️ verbessern · ❌ Fehler, vor Bestellung beheben · ➖ nicht zutreffend

## Befunde

### ❌ Kritisch

1. **CH224K VBUS-Pin (U5.8) direkt an VBUS** – laut Datenblatt (Kap. 4.2 und 7.1) ist dieser Pin beim CH224K nur bis **13,5 V** belastbar und braucht einen **Serienwiderstand (Referenzschaltung: 10 kΩ)**. Bei 15/20 V würde der Chip zerstört.
   → 10 kΩ zwischen VBUS und U5.8.
2. **R12 (1 kΩ, 0603) vor CH224K-VDD** – VDD ist nur bis 3,6 V belastbar, der Widerstand fängt die Differenz ab. Bei 15 V ≈ 0,14 W, bei 20 V ≈ 0,28 W → 0603 (0,1 W) überlastet.
   → Bauform 1206 (0,25 W) mit 1,5 kΩ (20 V → ~0,19 W) oder 1 kΩ in 2010; Wert gegen Stromaufnahme CH224K bei 5 V prüfen.

### ⚠️ Verbessern

3. **Ausgangskapazität Wandler zu knapp** – TI verlangt für 5 V mindestens 66 µF. 4 × 22 µF/10 V X5R (1206) liefern bei 5 V DC-Bias effektiv nur ~45–50 µF (C7 hängt hinter dem MOSFET und zählt nur, wenn der Strip an ist).
   → 2 weitere 22 µF oder 4 × 47 µF/10 V (1210); Summe aller Cs inkl. C7 ≤ 500 µF beachten.
4. **Eingangskondensatoren unter DC-Bias** – 2 × 10 µF/50 V (1206) haben bei 15–20 V effektiv nur noch ~3–5 µF je Stück.
   → dritten 10 µF vorsehen oder 1210-Bauform.
5. **ESD-Schutz an J4/J6 (Strip-Anschluss) fehlt** – DATA_OUT geht nach außen, nur mit 330 Ω in Serie. CC1/CC2 an USB-C ebenfalls ungeschützt.
   → ESD-Diode an DATA_OUT (z. B. PESD5V0S1BL o. ä., 5 V), optional TVS an +5V_LED; CC-Leitungen: CH224K-Datenblatt zur ESD-Festigkeit prüfen.
6. **Testpunkte fehlen** – an VBUS, +5V, +3V3, +5V_LED, GND, DATA_OUT, PD_OK, VBUS_SENSE Testpads vorsehen (nicht an USB-Datenleitungen).
7. **C7-Bauform** – Panasonic EEU-FR1A331 (330 µF/10 V) ist kleiner als 8 mm; Footprint CP_Radial_D8.0mm_P3.50mm vs. tatsächliches Raster (evtl. 2,5 mm) gegen Datenblatt prüfen.
8. **Lebenszyklus/Lieferbarkeit der BOM noch nicht geprüft** (NRND/EOL) – v. a. AOD4185, AP2112K, TPS51396A, CH224K, ESP32-C3-WROOM-02 über Octopart/LCSC prüfen.
9. **UART-Stiftleiste J5** – Belegung 3V3/RX/TX/GND ist keine Standardbelegung → im Bestückungsdruck beschriften (optional, da USB-C zum Flashen reicht).

### ✅ Erfüllt / ➖ nicht zutreffend

| Prüfpunkt | Bewertung |
|---|---|
| Gehäusevariante passt zu Symbol/Footprint | ✅ Pinnummern aller 58 Bauteile gegen Footprint-Pads geprüft (keine Abweichung); Ausnahme C7 s. o. |
| Derating Spannung Cs (~2×) | ✅ Cin 50 V @ 20 V, Cout 10 V @ 5 V, C3 25 V @ 3,3 V, C2/C8/C13 16 V @ ≤ 5 V |
| Derating Widerstände (≤ 50 %) | ⚠️ alle unkritisch außer R12 (s. o.); R16/R22 < 5 mW |
| Verpolungs-/Überspannungsschutz | ✅ USB-C nicht verpolbar; TVS SMBJ22A an VBUS (Klemmspannung > 26 V Wandler-Max – Schutz nur gegen Spitzen) |
| Linearregler Dropout/Verlust | ✅ AP2112K: 5 V → 3,3 V, ~0,2 W Mittelwert; auch bei 4,7 V (ohne PD) genug Abstand |
| Schaltregler-Cs laut Datenblatt | ⚠️ Typ/Werte nach TI-Tabelle (2,2 µH, 220k/30k, Cff 100 pF, BST 100 nF, VCC 1 µF), Menge Cout s. o. |
| Keine Last direkt am MCU-Pin | ✅ Strip über Q1/Q2, LED mit 1 kΩ (~1 mA) |
| Gate-/Enable-Pulldowns | ✅ R10 (Basis Q1), R11 (Gate Q2 auf Aus), R20/R21 (CFG → 9 V beim Start), EN-RC am ESP |
| Abblockung jedes ICs | ✅ U1 (10 µF + 100 nF), U2, U3 (100 nF), U5 (1 µF), U6 (Cin, VCC, BST) |
| Werte Haupt-ICs laut Datenblatt | ✅ ESP32-C3-WROOM-02 (10 µF/100 nF, EN 10 k/1 µF), TPS51396A (Tabelle 8-2) |
| Quarz | ➖ im Modul |
| I²C / SPI | ➖ nicht verwendet |
| Pegelwandler an Domänengrenzen | ✅ DATA 3,3 → 5 V (74AHCT1G125); PD_OK open drain auf 3,3 V; CFG2/3 mit 3,3-V-Pegel laut Datenblatt zulässig |
| ADC-Eingang geschützt, Bereich passt | ✅ VBUS_SENSE: 9 kΩ Quellimpedanz + 100 nF, 26 V → 2,36 V; GPIO3 = ADC1 (funktioniert mit WLAN) |
| Strapping/Boot/Enable-Pins | ✅ GPIO2/8/9 Pull-ups, GPIO9 = BOOT-Taster; TPS51396A EN über Teiler + Z-Diode, MODE gesetzt (OOA 600 kHz, 300 k/43 k), SS intern; AP2112 EN fest; 74AHCT OE an GND |
| Unbenutzte Eingänge | ✅ CH224K DP/DM, SBU offen markiert; TPS PGOOD nachträglich an GPIO6 (R27 10 k Pull-up, 19.10.) |
| MCU-Pins gegen Funktionstabelle | ✅ GPIO18/19 = USB, GPIO3 = ADC1, GPIO0/1 frei (kein 32-kHz-Quarz), keine Input-only-Pins genutzt |
| Funk-Anpassnetzwerk | ➖ Modul mit PCB-Antenne |
| Programmierzugang | ✅ USB-C (natives USB des C3) + UART-Leiste |
| ERC | ✅ 0 Fehler, 0 Warnungen; im Projekt global ignoriert: „Global label only appears once“, „Four connection points are joined together“, SPICE-Modell, Footprint-Filter |

## Hinweise fürs Layout (Abschnitt PCB der Checkliste)

- Hot-Loop Cin → TPS51396A VIN/GND so klein wie möglich, Cin direkt an VIN-Pins
- Thermal-Vias unter dem EP von U6 (Footprint *_ThermalVias*) und CH224K
- Antennen-Keepout laut ESP32-C3-WROOM-02-Datenblatt, auf allen Lagen kein Kupfer
- USB D+/D− als Paar, durchgehende Masse darunter
- Strompfad +5V/+5V_LED für bis 8 A (Flächen, mehrere Vias)
- VBUS_SENSE und FB-Leitung weg von SW-Knoten und Spule
- Pin-1-/Polaritätsmarkierungen (D1, D4, C7, ICs) im Bestückungsdruck

## Umsetzung (19.10.2026)

| # | Befund | Lösung |
|---|---|---|
| 1 | CH224K VBUS-Pin max. 13,5 V | **Umstieg auf CH224A** (LCSC C42459160, pinkompatibel): VBUS- und VHV-Pin bis 32 V, direkt an VBUS |
| 2 | R12 überlastet | entfällt mit CH224A (VHV direkt an VBUS); C8 jetzt 1 µF/**50 V** (0805). v0.5: R12 = 10 Ω vor HUSB238-VIN (Referenzschaltung, Strom ≈ 3 mA, unkritisch) |
| – | Spannungswahl | CH224A im Einzelwiderstand-Modus: **R24 6,8 kΩ an CFG1 → Start 9 V**; danach **I²C** (CFG2=SCL an GPIO0, CFG3=SDA an GPIO1, Adresse 0x22/0x23) mit **R20/R21 4,7 kΩ** Pull-ups auf 3,3 V; ~~Firmware kann Status, max. Strom und alle Lader-PDOs lesen sowie 5–28 V/PPS/AVS anfordern~~ **Korrektur:** CH224A liest nur Status und aktuellen Strom und wählt eine Festspannung (5–28 V, keine PDO-Liste, kein PPS/AVS); 28 V wären zerstörerisch → v0.5: HUSB238 (E2) |
| 3 | Ausgangskapazität | C15–C17 → **47 µF/10 V X5R 1210**, C18 22 µF: effektiv ~85 µF ≥ 66 µF; Summe nominal inkl. C7 ≈ 493 µF ≤ 500 µF |
| 4 | Eingangskapazität | C9/C10 → 10 µF/50 V **X7R 1210** (weniger DC-Bias-Verlust) |
| 5 | ESD DATA_OUT | **D5 PESD5V0S1BA,115** (SOD-323; BL wäre SOD-882, Korrektur 03.11.2026 nach PCBWay-EQ) an DATA_OUT nach GND |
| 6 | Testpunkte | **TP1–TP8**: VBUS, +5V, +3V3, +5V_LED, DATA_OUT, PD_OK, VBUS_SENSE, GND (Pads Ø 1,5 mm) |
| 9 | J5-Belegung | Hinweistext im Schaltplan, im Bestückungsdruck beschriften |

ERC nach Umbau: 0 Fehler, 0 Warnungen. (v0.4) Eigenes Symbol `sk6812:CH224A` in `hardware/sk6812.kicad_sym` (aus CH224K abgeleitet, Pin 1 = VHV, Pins 2/3 = CFG2/SCL, CFG3/SDA).

## Lieferbarkeit LCSC (19.10.2026, Befunde 7 und 8)

Geprüft über den LCSC-Teilekatalog, alle Teile mit LCSC-Nummer in `hardware/fab/sk6812-led-controller-bom.csv`.

| Bauteil | Problem | Lösung |
|---|---|---|
| C7 EEU-FR1A331 | bei LCSC nicht gelistet | **SamYoung NXA 16V330 8×11,5** (C165541), 330 µF/16 V, Ø 8 mm, Raster 3,5 mm → passt auf vorhandenen Footprint `CP_Radial_D8.0mm_P3.50mm` (Befund 7 erledigt) |
| C15–C17 CL32A476MPJNNNE | 0 Stück | **Murata GRM32ER61C476KE15L** (C77101), 47 µF/**16 V** X5R 1210, ~69 000 Stück, günstiger; 16 V verliert unter 5 V DC-Bias weniger Kapazität |
| L1 SRP1038C-2R2M | 0 Stück | **Sunlord MWSA1004S-2R2MT** (C408482), 2,2 µH, Isat 16,5 A, Irms 12 A, 7 mΩ; Footprint auf `L_Sunlord_MWSA1004S` (11 × 10 mm) umgestellt |
| Q2 AOD4185L (C77993) | nur 9 Stück | gleiches Teil ohne „L“-Suffix: **AOD4185** (C400894), ~77 000 Stück |

Alle übrigen Teile exakt gefunden und ausreichend am Lager (kleinster Bestand: SMBJ22A 719, D3 2342, ESP32-C3-WROOM-02-N4 5164, TPS51396ARJER 7529, CH224A 12 766). NRND/EOL-Status beim Hersteller ist damit noch nicht geprüft, nur die Lieferbarkeit. Bestandszahlen schwanken; vor der Bestellung erneut prüfen.
