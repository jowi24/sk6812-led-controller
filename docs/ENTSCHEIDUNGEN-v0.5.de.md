# Entscheidungen v0.5 (19.10.2026)

Grundlage: [Design-Review v0.4](DESIGN-REVIEW-v0.4.de.md) und Schaltplan-Review vom 19.10.2026 (Befunde P1–P14).
Vorgehen: Jeder Befund wurde aus vier Blickwinkeln bewertet: Leistungselektronik, USB-PD/Firmware, Einkauf/Fertigung und Risiko (bewusst als Gegenposition). Danach fiel die Entscheidung.
Ziele: Die Anforderungen aus dem [README](../README.md) bleiben erfüllt, keine unnötig teuren Teile, minimales Risiko, dass die Platine in der Praxis nicht funktioniert.

## Übersicht

| # | Befund | Entscheidung |
|---|---|---|
| E1 | P1 Einschaltstrom Strip | C7 vor Q2, sanftes Einschalten mit R28 10k / C20 47 nF / R11 100k (bereits umgesetzt) |
| E2 | P2/P3/P12 PD-Chip kann keine PDOs lesen, 28 V anforderbar | **HUSB238_002DD** statt CH224A, ISET 2 A, VSET 9 V |
| E3 | P4 EN-Teiler zu knapp | R16 150k → **100k** |
| E4 | P5/P11 Eingangskapazität | **4 × 10 µF/50 V X7R 1210 + 47 µF/35 V Elko** (Dämpfung) |
| E5 | P6 DATA floatet beim Booten | **100k Pull-down** an DATA_3V3 |
| E6 | P7 Wärme bei 7 A | keine Teileänderung; Layoutregeln + Firmware-Grenze |
| E7 | P8 Nur-5-V-Betrieb | keine Hardwareänderung; Firmware-Leistungsgrenze |
| E8 | P9 Kurzschluss/Sicherung | keine Sicherung auf der Platine; Doku |
| E9 | P10 ESD an CC | **2 × PESD24VS1UA** an CC1/CC2 |
| E10 | P13 Doku/J6 | J6 als Ausgang beschriften, Doku auf HUSB238 und 5–20 V |
| E11 | Kosten | Widerstände und Standardkondensatoren auf gängige Standardteile |
| E12 | P14 PCB veraltet | Layout neu erzeugen, DRC, Review |

## E1 – Einschaltstrom des Strips (P1)

- **Problem:** Q2 hat beim harten Einschalten den leeren C7 (330 µF) direkt an den Wandlerausgang gehängt. Folgen: Brownout des ESP oder UVP-Latch des TPS51396A.
- **Entscheidung:** C7 sitzt an +5 V vor Q2. Das Gate wird über R28 (10k, Serie) und C20 (47 nF, Gate–Drain) gebremst, R11 = 100k.
- **Rechnung** (Leistungselektronik):

  | Größe | Wert |
  |---|---|
  | Rampe | ≈ 0,9 ms |
  | Einschaltstrom bei 470 µF am Strip | ≈ 2,8 A |
  | Vgs | ≈ −4,5 V |
  | Ausschalten | 5–8 ms |
  | Verlustenergie Q2 bei 7 A | ≤ 20 mJ realistisch, ≤ 140 mJ im schlechtesten Fall (unkritisch) |
  | Ausgangskapazität (nominal / wirksam) | ≈ 494 µF / ≈ 440 µF (≤ 500 µF) |

- **Vorgaben für Doku/Firmware:**
  - Zusätzliche Kapazität am Strip höchstens 470 µF.
  - Firmware schaltet die LEDs schwarz, bevor GPIO4 abschaltet.
- **Verworfen:** C20 = 100 nF. Das Ausschalten wäre doppelt so langsam, und bei üblicher Strip-Kapazität gibt es keinen Nutzen.
- **Prototyp-Test:** 5-V-Einbruch und Strom durch Q2 mit dem Oszilloskop beim Einschalten eines realen Strips messen.

## E2 – PD-Controller (P2, P3, P12)

- **Problem:**
  - Der CH224A kann keine PDO-Liste lesen und kein PPS. Die Doku hatte beides versprochen.
  - Per I²C lassen sich 28 V anfordern. Das zerstört den TPS51396A (max. 26 V) und D1.
- **Optionen:**

  | Option | Bewertung |
  |---|---|
  | CH224A behalten, Doku korrigieren | 28-V-Risiko bleibt |
  | CH224Q | PDO-Liste, aber 28 V bleibt; DFN 2 × 2 mm mit 0,4 mm Raster |
  | CH224A/Q + Abschaltung über 24 V | mehr Teile, neue Fehlerquellen |
  | **HUSB238_002DD** | gewählt |

- **Entscheidung: HUSB238_002DD** (LCSC C7471904, 0,47 $ @10, ~12 800 auf Lager, DFN-10 3 × 3 mm, 0,5 mm Raster, USB-IF-zertifiziert).
  - Er kann **höchstens 20 V** anfordern. Damit ist das 28-V-Risiko im Silizium ausgeschlossen.
  - Die Register SRC_PDO_5V…20V liefern pro Spannung „verfügbar“ und den Maximalstrom.
  - Feste I²C-Adresse 0x08.
  - Mehrkosten ≈ 0,13 $.
- **Beschaltung U5:**

  | Pin | Name | Beschaltung |
  |---|---|---|
  | 1 | VIN | über R12 10 Ω an VBUS, C8 1 µF/50 V direkt am Pin nach GND (Referenzschaltung) |
  | 2/3 | D+/D− | offen. Die BC1.2-/Apple-Erkennung nach 1,5 s ohne PD würde sonst das native USB des ESP stören. |
  | 4/5 | CC1/CC2 | direkt an J3 (Rd intern, Dead-Battery) |
  | 6/7 | SDA/SCL | GPIO1/GPIO0, Pull-ups R20/R21 4,7k auf 3,3 V (Pins bis 6 V, VIH 1,4 V) |
  | 8 | VSET | 6,04k 1 % nach GND → Start mit **9 V** |
  | 9 | ISET | **10,5k 1 % → 2,0 A** |
  | 10 | GATE | offen |
  | 11 | EP | GND |

- **ISET-Wahl:**
  - 2 A ist zugleich der angeforderte Betriebsstrom (RDO). 18-W-Lader (9 V/2 A) und 20-W-Lader (9 V/2,22 A) liefern weiter 9 V.
  - Höhere Werte würden diese Lader auf 5 V zurückwerfen.
  - Mit ISET an GND (1,25 A) würde dauerhaft weniger angefordert als bei ~2 A Strip-Last gebraucht wird. Das wurde aus Risikosicht verworfen.
- **Entfällt:**
  - R24 (CFG1)
  - R13 (PD_OK-Pull-up)
  - R25/R26 (DNP DP/DM)
  - Netz PD_OK: GPIO5 ist frei und als Reservepad TP6 herausgeführt
- **PD-Status:** Die Firmware liest PD_STATUS0/1 per I²C. Der GATE-Pin taugt nicht als Statussignal, weil er bei _002DD schon nach dem Power-on-Reset schaltet.
- **Footprint:** `Package_DFN_QFN:DFN-10-1EP_3x3mm_P0.5mm_EP1.65x2.38mm`.
  - Gegen die Gehäusezeichnung (Datenblatt S. 13) geprüft: D = E = 3,0, EP 1,7 × 2,4 nominal (1,6–1,8 × 2,3–2,5), b 0,25, L 0,4, e 0,5.
- **Symbol:** eigenes `sk6812:HUSB238`.
- **Firmware-Vorgaben:**
  - LEDs bleiben aus, bis der Contract per I²C bestätigt ist.
  - Bei I²C-Fehler gilt der 5-V-Minimalmodus.
  - PDO-Wechsel: SRC_PDO_x prüfen → SRC_PDO schreiben → GO_COMMAND = 0x01 → PD_STATUS und VBUS_SENSE verifizieren. LEDs vorher aus.
  - Wechsel nur auf Benutzeranforderung, nicht automatisch bei jedem Boot. Ein Fehlerzähler verhindert eine Reset-Schleife.

## E3 – EN-Teiler (P4)

- **Problem:** Mit 150k/68k und dem internen 2-µA-Pull-down liegen bei 4,75 V nur ≈ 1,39 V an EN, nötig sind bis 1,4 V.
- **Entscheidung:** R16 = **100k**.
  - Bei 4,75 V ≈ 1,84 V an EN.
  - Bei 9 V: 3,6 V. Ab ~12 V klemmt D4.
  - Strom durch die Z-Diode bei 20 V ≈ 0,15 mA. BZT52C5V1 liegt bei kleinem Strom unter 5,4 V (EN max. 6 V).
- **Verworfen:** 47k. Mehr Querstrom bringt keinen Gewinn, die Klemmspannung sinkt bei kleinem Strom ohnehin.
- **Prototyp-Test:** EN-Spannung bei 20 V messen.

## E4 – Eingangskapazität (P5, P11)

- **Problem:** Mit 2 × 10 µF (wirksam ~16 µF) liegt die Eingangskapazität deutlich unter den 40 µF, die TI empfiehlt. Gegen die Induktivität des USB-Kabels gibt es keine Dämpfung.
- **Entscheidung:**
  - **4 × 10 µF/50 V X7R 1210** (C138687, schon in der BOM) direkt an VIN/GND von U6.
  - **1 × 47 µF/35 V Alu-Elko SMD D6,3** (C346954, ESR ≈ 0,44 Ω) nahe J3 als Dämpfung.
- **USB-Grenze:** Beim Anstecken liegen damit ≈ 80 µF an VBUS statt der nominellen 10 µF. Das nehmen wir bewusst in Kauf.
  - PD-Lader verkraften das in der Praxis. Mit einem Lastschalter am GATE-Pin hätte der Hochstrompfad mehr Verlust und mehr Teile.
  - Prototyp-Test mit schwacher 5-V-Quelle (PC-Port, 5-V-Steckernetzteil).
- **Beschaffung:** C346954 hat nur ~1 100 Stück auf Lager. Zweitquelle ist ein beliebiger 47 µF/35 V, D6,3 × 5,8/7,7 mm, 105 °C, ESR 0,3–1 Ω.

## E5 – DATA beim Booten (P6)

- **Problem:** GPIO10 hat nach dem Reset keinen Pull, U3 gibt dann einen undefinierten Pegel aus.
- **Entscheidung:** **R29 100k** von DATA_3V3 nach GND.
  - Kostet praktisch nichts, die Firmware bleibt unverändert, und die erste LED wird bei abgeschaltetem Strip nicht mitversorgt.
- **Verworfen:** OE von U3 per GPIO steuern. Das braucht einen zusätzlichen Firmware-Pin.

## E6 – Wärme (P7)

- **Schätzung:** TPS51396A ~1,4 W, Q2 ~1,4 W bei 7 A. Tj ≈ 117 °C bei 40 °C Umgebung, das ist knapp.
- **Entscheidung:** Keine Teileänderung.
  - AONR21357 gewinnt im DFN-Gehäuse netto kaum etwas.
  - 4 Lagen oder 2 oz Kupfer würden die Kleinserie verteuern.
- **Layoutregeln:**
  - Thermovias unter U6: 1 Via 0,3/0,6 mm im EP + GND-Vias an Pins 7/8 (Footprint `sk6812:…_NoThermalVias`, siehe PCB-Nachtrag).
  - NC-Pins 10/16 von U6 an GND (TI: „Can be connected to GND plane for better thermal“), je mit GND-Via zur Unterseite; GND-Kupfer an U6 oben 32,1 → 34,9 mm², unten 67,4 → 72,9 mm², 14 GND-Vias im Bereich U6 (20.10.2026).
  - Durchgehende GND-Fläche auf der Unterseite.
  - Drain-Fläche von Q2 auf beiden Lagen mit vielen Vias.
  - 7-A-Pfade als Flächen ≥ 5 mm breit.
- **Firmware:**
  - Standardgrenze **5 A dauerhaft**.
  - Mehr nur nach thermischem Prototyp-Test im TV-Schrank.
  - Bevorzugt 9 V anfordern, das macht die geringsten Schaltverluste.

## E7 – Nur-5-V-Betrieb (P8)

- **Problem:** Ohne PD liefert der Wandler ≈ 4,4–4,6 V. PGOOD kann dann flackern.
- **Entscheidung:** Keine Hardwareänderung.
  - Die Firmware wertet PGOOD bei VBUS < 6 V nur als Hinweis (entprellt ≥ 100 ms).
  - Leistungsgrenze = ausgehandelter Strom × VBUS × 0,85 (ohne PD: 5 V × 1,5 A).

## E8 – Kurzschluss/Sicherung (P9)

- **Entscheidung:** **Keine Sicherung auf der Platine.** Aus Risikosicht sprach einiges für einen Footprint für eine 7,5-A-Sicherung. Die Entscheidung fiel dagegen:
  - Der Wandler begrenzt den Strom (Talwert 8,1–12 A). Bei hartem Kurzschluss schaltet er dauerhaft ab (UVP-Latch). Die Platine ist dann sicher aus.
  - Eine Sicherung über 7 A auf der Platine schützt dünne Strip-Leitungen nicht besser als die Strombegrenzung. Sie kostet aber bis 0,5 W Verlust und Platz.
  - Der Schutz dünner Leitungen hängt vom Kabelquerschnitt ab. Er gehört als passende Inline-Sicherung ins Kabel, das ist dokumentiert.
- **Doku:** „Kurzschluss → Platine aus, USB neu stecken“.

## E9 – ESD an CC (P10)

- **Entscheidung:** **D6/D7 Nexperia PESD24VS1UA** (C552476, SOD-323, 24 V, 23 pF, 0,04 $) von CC1/CC2 nach GND, direkt an J3.
  - Der HBM-Wert des Chips (±6 kV) ersetzt keinen Schutz am berührbaren Stecker nach IEC 61000-4-2.
  - 23 pF sind für CC unkritisch (cReceiver bis 600 pF).
  - 24 V Sperrspannung reicht auch, wenn CC versehentlich auf VBUS 20 V liegt.

## E10 – Doku und J6 (P13)

- **J6:** heißt jetzt „LED-Ausgang Strip-Ende“ mit Siebdruck „OUT – keine Einspeisung“. Eingespeiste Spannung würde über die Body-Diode von Q2 auf +5 V zurückspeisen und das OVP-Latch des TPS51396A auslösen.
- **Doku:**
  - README, ERKENNTNISSE und Design-Review auf HUSB238 und 5–20 V.
  - Titelblock auf Rev. 0.5 mit Datum.

## E11 – Kosten (Standardteile)

- **Ausgangslage:** 34 von 39 BOM-Positionen waren Sonderteile, für die Bestücker meist eine Rüstgebühr pro Teil verlangen (hier ≈ 100 $ pro Auftrag).
- **Umstellung** auf technisch gleichwertige oder bessere Standardteile (Lager stichprobenartig geprüft):

  | Teil | Neu |
  |---|---|
  | 0603-Widerstände 1 % | UNI-ROYAL 0603WAF (10k C25804, 330R C23138, 1k C21190, 100k C25803, 300k C23024, 43k C23172, 68k C23231, 220k C22961, 30k C22984, 4,7k C23162) |
  | 1 µF 16 V | Samsung CL10A105KB8NNNC **50 V** (C15849) |
  | 100 nF 50 V X7R | Yageo CC0603KRX7R9BB104 (C14663) |
  | 22 µF 10 V 1206 | Samsung CL31A226KAHNNNE **25 V** (C12891), weniger DC-Bias-Verlust |
  | MMBT3904 | JCET (C20526) |

- **Status-LED D3:** KT-0603G (C12624, Sonderteil wie bisher) statt APTD1608LZGCK. Spart 0,35 $.
- **Bleibt:**
  - USBLC6-2SC6 von ST, keine Klone im ESD-Pfad.
  - 10 µF/50 V X7R 1210 und 47 µF/16 V 1210, dafür gibt es keinen gleichwertigen Standardersatz.
- **Lagerkritisch (< 1 000 Stück), vor der Bestellung reservieren:**
  - C7 C165541
  - D1 C10214 (Zweitquelle MDD C113993)
  - L1 C408482
  - C346954

## E12 – PCB (P14)

Das Layout wird mit der Skript-Pipeline (`hardware/scripts`) neu erzeugt: Platzierung, Hochstromflächen, Freerouting, GND-Stitching. Danach folgen DRC und unabhängige Reviews von Schaltplan und PCB.

## Freigabekriterien am Prototyp (vor Serienbestellung)

1. Lader-Matrix:
   - reine 5-V-Quelle / PC-Port
   - 9 V/2 A (18 W)
   - 9 V/2,22 A (20 W)
   - 45 W (15/20 V)
   - Prüfen: Start, PD_STATUS, VBUS_SENSE.
2. Hot-Plug an schwacher 5-V-Quelle (Eingangskapazität E4).
3. Strip einschalten mit realem Strip, 5-V-Einbruch und Strom durch Q2 messen (E1).
4. Volllast 5 A und 7 A im geschlossenen TV-Schrank, Temperaturen von U6, Q2 und L1 (E6).
5. Kurzschluss am Strip-Ausgang: Wandler latcht ab, Platine bleibt heil (E8).
6. PDO-Wechsel per I²C unter Last aus (E2), EN-Spannung bei 20 V (E3).

## E13 – Ergebnisse des Abschlussreviews (19.10.2026)

Schaltplan und PCB wurden in zwei getrennten Durchgängen geprüft.

**Schaltplan:** keine blockierenden Fehler.

- **TVS-Grenze (🟠, bewusst akzeptiert):**
  - D1 SMBJ22A klemmt bei vollem Pulsstrom bei ≈ 35,5 V. U6 verträgt nur 26 V, C23 35 V.
  - Ein echter Überspannungsschutz unter 26 V (Abschaltung über einen Lastschalter) brächte Mehrkosten, Verlust im 5-A-Pfad und neue Fehlerquellen.
  - PD-Lader sind geregelt, und der HUSB238 schaltet bei 1,2 × angeforderter Spannung ab (Überspannungsschutz). Die verbleibenden Gefahren sind energiearme Spitzen (Hot-Plug, Lastabwurf, ESD), die D1 zusammen mit der Dämpfung durch C23 abfängt.
  - Dokumentiert in ERKENNTNISSE und README.
- **ISET 2 A (🟠, Doku korrigiert):**
  - Ohne Firmware sind 9 V/2 A ausgehandelt, also ≈ 3,2 A am Ausgang.
  - Ob ein per I²C gewähltes PDO mit vollem PDO-Strom angefordert wird, ist am Prototyp zu prüfen (Freigabekriterium 6).
- **Doku (🟡):**
  - ERC-Ausnahmen genannt.
  - Kopfzeile von ERKENNTNISSE auf v0.5 gesetzt.

**PCB:** Befunde behoben, siehe Abschnitt PCB-Nacharbeit.
- Bohrungen von 0,2 mm auf ≥ 0,3 mm.
- +5V vor Q2 auf ≥ 5 mm verbreitert.
- USB D+/D− als Paar geführt.
- Antennenfreiraum erweitert.

**PCB-Nachtrag (Footprints, U6-Wärme, USB-Kreuzung):**
- **Projektbibliothek `sk6812` (`hardware/sk6812.pretty`, fp-lib-table mit `${KIPRJMOD}`):**
  - U1 `sk6812:ESP32-C3-WROOM-02_NoThermalVias`, U6 `sk6812:Texas_RJE0020A_…_NoThermalVias`: Standard-Footprints ohne die 0,2-mm-Via-Pads; Silkscreen von U1 endet vor der Platinenkante.
  - Thermovias (0,3/0,6 mm) sind Board-Vias aus post5.py (U1: 3 × 3, U6: 1 im EP + Vias neben Pins 7/8). Grund: im EP von U6 passt nur 1 Via; die übrigen müssen frei neben den Pins sitzen.
  - DRC-Prüfung `lib_footprint_mismatch` wieder auf KiCad-Standard (Warnung), 0 Befunde.
- **U6 (TPS51396A, HotRod):**
  - Wärme fließt laut TI über die GND-Pins 7/8/18 sowie über VIN- und SW-Kupfer ab; das EP ist klein.
  - Neue F.Cu-Zone `GND_U6` verbindet das EP direkt mit den Pins 7/8 und mit `GND_HOTLOOP`.
  - PGOOD ist eng um das NC-Via geführt. Unter Pin 7/8 kommen 2 zusätzliche GND-Vias hinzu; der Hot-Loop C11/C9/C10 bleibt unverändert.
  - Offen: NC-Pins 10/16 könnten laut TI auf GND liegen (Schaltplanänderung).
- **U4 (USBLC6-2SC6) +5V-Kreuzung:**
  - Pin 5 liegt bauartbedingt zwischen D+ und D−. Eine kreuzungsfreie Führung ist bei keiner Drehung möglich, auch nicht mit einseitigem Anschluss, weil 1/3 und 4/6 auf der Platine verbunden sein müssen.
  - Lösung: eine kurze, rechtwinklige B.Cu-Kreuzung unter D− (1,35 mm, vorher 1,55 mm).
  - Zwei GND-Stitching-Vias beidseitig unter D+ (F.Cu-GND neben dem Paar).
  - Für USB Full-Speed ist das unkritisch.

**PCB-Nachtrag (Gehäuse):** Maße stehen in GEHAEUSE-MASSE.de.md.
- **Montagelöcher:** 4 × M3 (H1–H4) in den Ecken, je mit Sperrfläche Ø 7 mm.
- **Zugentlastung J6:** ein Langloch (H5) statt zwei Löchern. Hinter J6 fließt der +5V_LED-Strom; Löcher dort hätten die Mindestbreite verletzt.
- **Zugentlastung J4:** zwei Löcher (H6/H7) am rechten Rand, außerhalb der Flächen.
- **J3 (USB-C):** steht 0,4 mm über den Rand. Dafür gibt es den Projekt-Footprint `sk6812:…_EdgeMount` mit gekürztem Bestückungsdruck an der Front.
- **J4/J6:** sitzen 0,15 mm hinter dem Rand.
- **C7:** liegend montiert (`sk6812:CP_Radial_D8.0mm_P3.50mm_Horizontal`) neben der Q2-Source, Bauhöhe 8 mm.
- **Taster:** SW2/SW3 rechts unten mit 10 mm Mittenabstand, SW1 links unten. D3 sitzt zwischen SW2 und SW3.
- **GND-Lücken B.Cu:**
  - `stitch5.py` füllt zuerst ohne Inselentfernung. Jedes GND-Flächenstück ≥ 4 mm² erhält mindestens 2 Vias. Danach wird mit Inselentfernung neu gefüllt, und Vias ohne Kupfer werden entfernt.
  - Vor jedem Füllen im Skript wird die Konnektivität neu aufgebaut. Ohne das entfernte der Füller angebundene Flächen als „Inseln“, und die gespeicherte Füllung wich vom DRC-Refill ab.
  - Bei der Gelegenheit gefunden: Der Antennen-Keepout aus `zones5.py` (x 125,5–154,5) wurde wegen eines Kommentarfehlers nie angelegt. Jetzt ist er aktiv.

**Nachtrag Testpads (21.10.2026):** Ergebnis der Prüfung gegen die Design-Review-Checkliste. Neu sind TP9 PD_SDA, TP10 PD_SCL und TP11 EN des ESP (Pads Ø 1,5 mm). Damit lässt sich die I²C-Verbindung zum HUSB238 mit dem Logikanalysator mitlesen und der Reset messen. TP9/TP10 sitzen links unten neben TP1/TP8, TP11 rechts neben TP3.
