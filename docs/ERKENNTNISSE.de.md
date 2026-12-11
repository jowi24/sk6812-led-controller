# Erkenntnisse und Designentscheidungen

Stand: 19.10.2026, v0.5 (Entscheidungen: [ENTSCHEIDUNGEN-v0.5.de.md](ENTSCHEIDUNGEN-v0.5.de.md))

## Ausgangslage

Ein SK6812-RGBW-Strip (80 LEDs, 5 V) unter dem TV-Schrank erweitert das Philips Ambilight.
Er läuft seit Jahren an einer NodeMCU (ESP8266) mit der diyHue-Firmware `Generic_SK6812_Strip`.
Die Firmware teilt den Strip in drei Hue-Lichter (25 / 30 / 25 LEDs). Der Fernseher („Ambilight + hue“) ordnet sie den Positionen links, Mitte und rechts zu.

Der Aufbau ist von Hand verdrahtet: Netzteil Mean Well RS-15-5, NodeMCU auf Lochraster, Datenleitung direkt vom ESP zum Strip.

## Was am Provisorium fehlt

| Problem | Hintergrund | Lösung auf der Platine |
|---|---|---|
| 3,3-V-Datenpegel | SK6812 an 5 V erwartet High ≥ 0,7 · VDD ≈ 3,5 V. Läuft oft trotzdem, ist aber außerhalb der Spezifikation. | 74AHCT1G125 an 5 V + 330 Ω Serienwiderstand |
| Kein Puffer-Elko | Einschaltstrom und Lastsprünge des Strips | 1000 µF am Eingang, 470 µF am Ausgang |
| Keine Sicherung | Kurzschluss im Strip oder in der Leitung | bis v0.3: 7-A-Sicherung (Littelfuse Nano2); ab v0.4 keine Sicherung, der Wandler begrenzt und schaltet ab (siehe unten) |
| Standby-Strom | Auch ausgeschaltete SK6812 ziehen Strom | P-MOSFET schaltet den Strip komplett ab |
| Netzteil zu klein | RGBW ≈ 4 Kanäle × 15–20 mA ≈ 80 mA/LED → 80 LEDs ≈ 6,4 A bei Vollweiß; RS-15-5 liefert 3 A | Auslegung auf ~7 A, Netzteil nach Messung wählen |
| ESP8266 | Auslaufmodell, wenig RAM | ESP32-C3 |

## Stromversorgung ab v0.4: USB-C PD

> Stand v0.5 (19.10.2026): **HUSB238_002DD** statt CH224A/CH224K – Begründung in [Entscheidungen v0.5](ENTSCHEIDUNGEN-v0.5.de.md) (E2). Die CH224-Abschnitte unten sind historisch.

Warum: USB-C-Ladegeräte hat fast jeder, ein passendes Hohlstecker-Netzteil müsste man erst kaufen. USB-C liefert bei 5 V aber höchstens 3 A – mehr Leistung gibt es nur über höhere Spannungen.

- **HUSB238_002DD** (Hynetek, DFN-10 3 × 3 mm, USB-IF-zertifiziert) handelt die Spannung aus. Er kann **höchstens 20 V** anfordern (5/9/12/15/18/20 V, kein PPS) – damit sind TPS51396A (max. 26 V) und SMBJ22A gegen 28 V geschützt.
  - Start ohne Firmware: **VSET R30 = 6,04 kΩ → 9 V**, **ISET R31 = 10,5 kΩ → 2,0 A** (18-W- und 20-W-Lader bleiben bei 9 V; höhere ISET-Werte würden sie auf 5 V zurückwerfen).
  - VIN über R12 10 Ω aus VBUS, C8 1 µF/50 V direkt am Pin (Referenzschaltung). CC1/CC2 direkt an J3 (Rd intern, Dead-Battery), ESD-Schutz D6/D7 PESD24VS1UA.
  - D+/D− offen: Die Apple-/BC1.2-Erkennung nach 1,5 s ohne PD würde sonst das native USB des ESP stören. GATE offen (schaltet bei _002DD schon nach dem Power-on-Reset, taugt nicht als Statussignal).
  - I²C an GPIO0 (SCL) / GPIO1 (SDA), Pull-ups R20/R21 4,7 kΩ auf 3,3 V, **feste Adresse 0x08**. Register SRC_PDO_5V…20V (0x02–0x07) liefern pro Spannung „verfügbar“ und Maximalstrom, PD_STATUS0/1 den aktuellen Contract. Wechsel: SRC_PDO (0x08) schreiben, dann GO_COMMAND (0x09) = 0x01.
  - Es gibt kein PD_OK-Signal mehr; GPIO5 ist frei und als Reservepad TP6 herausgeführt.
- *Historisch (v0.4):* **CH224A** (VBUS/VHV bis 32 V, I²C nur Status und Spannungswahl, Start 9 V über 6,8 kΩ an CFG1). Er konnte keine PDO-Liste lesen und per I²C 28 V anfordern – deshalb ersetzt.
- *Historisch (frühe v0.4):* **CH224K** (WCH), **gesteuert vom ESP**: CFG1 fest an GND, CFG2 → GPIO0, CFG3 → GPIO1, je 100 kΩ Pulldown. Pegel laut Datenblatt (CFG1/2/3): 000 = 9 V, 001 = 12 V, 011 = 15 V, 010 = 20 V. VDD über 1 kΩ aus VBUS + 1 µF, PG → `PD_OK` an GPIO5. Er konnte die Fähigkeiten des Ladegeräts nicht auslesen.
- **VBUS-Messung**: 100 kΩ / 10 kΩ + 100 nF an GPIO3 (ADC). 20 V → 1,82 V. Damit kennt die Firmware die echte Eingangsspannung (5 / 9 / 12 / 15 / 20 V) und sieht Einbrüche unter Last.
- **TPS51396A** (TI, 4,5–24 V, 8 A synchron) macht daraus 5 V: R18/R19 = 220 k/30 k (0,6 V Referenz), L1 = 2,2 µH (Isat > 12 A), Ausgang 3 × 47 µF + 22 µF, 100 pF Feedforward, **OOA-Mode 600 kHz (MODE 300 k/43 k)** – schaltet nie langsamer als ~25 kHz, damit im Standby kein hörbares Spulenfiepen (Wohn-/Schlafzimmer); Eco-Mode wäre im Leerlauf minimal sparsamer, BST 100 nF, VCC 1 µF. **PGOOD → GPIO6** (R27 10 k auf 3,3 V, open drain, low bei Unter-/Überspannung am Ausgang, Übertemperatur, Soft-Start): Firmware kann bei Spannungseinbruch ohne PD sofort dimmen. EN über **100 k**/68 k aus VBUS plus **5,1-V-Z-Diode (BZT52C5V1)** als Klemmung: 4,75 V → ≈ 1,84 V (sicher über VENH max. 1,4 V, inkl. 2 µA internem Pull-down), 9 V → 3,6 V, ab ~12 V klemmt D4 (EN-Maximum 6 V). Bis v0.4 waren es 150 k – bei 4,75 V nur ≈ 1,39 V, Start ohne PD nicht garantiert.
- **Ohne PD** (normales 5-V-USB-Netzteil, PC-Port): VBUS bleibt 5 V, der Wandler reicht ~4,4–4,6 V durch (Einschaltschwelle 4,2–4,4 V Eingang); PGOOD kann dann flackern und ist bei VBUS < 6 V nur ein Hinweis. ESP, Flashen und kurze Strips funktionieren. Die Firmware kennt die Stromgrenze der Quelle nicht → vorsichtig starten (~1–1,5 A), VBUS überwachen, bei Einbruch (< ~4,6 V) sofort dimmen.
- **Leistungsbudget für die Firmware**: ausgehandelter Strom × VBUS × 0,85 (ohne PD: 5 V × 1,5 A); Standardgrenze 5 A dauerhaft (Wärme, E6), mehr nur nach Thermiktest. Bevorzugt 9 V anfordern (geringste Schaltverluste). DATA_3V3 hat einen 100-k-Pull-down (R29), damit der Pegelwandler beim Booten keinen undefinierten Pegel ausgibt.
- Gesamte Ausgangskapazität laut Datenblatt max. 500 µF → C7 auf 330 µF reduziert, der 1000-µF-Elko am Eingang entfällt.
- **Strip-Einschaltstrom (19.10.):** C7 sitzt **vor** Q2 an +5 V (wie beim diyHue-ESP-C3-Board). Hinter Q2 hätte das harte Einschalten den leeren Elko schlagartig an den Wandlerausgang (~100 µF wirksam) gehängt: +5 V bricht ein → Brownout des ESP oder latchende UVP des TPS51396A (< 60 % für 256 µs, nur durch Neustecken rücksetzbar). Zusätzlich schaltet Q2 sanft: R28 10 k in Serie zum Gate, C20 47 nF Gate–Drain (Miller), R11 100 k → Rampe ~1 ms, ~1,5 A Einschaltstrom in die Strip-Kondensatoren, Vgs ≈ −4,5 V. Falls unnötig: R28 = 0 Ω, C20 unbestückt. Ausschalten dauert dadurch einige ms – Erwärmung von Q2 beim Abschalten unter Volllast am Prototyp prüfen.
- Eingangsschutz für bis zu 20 V: TVS **SMBJ22A** an VBUS (schützt nicht gegen dauerhafte 28 V – die kann der HUSB238 nicht anfordern). **Grenze:** Die SMBJ22A klemmt bei vollem Pulsstrom erst bei ≈ 35,5 V, der TPS51396A verträgt 26 V. Sie fängt also nur Spitzen mit begrenzter Energie ab (Hot-Plug-Überschwinger, Lastabwurf, ESD) – zusammen mit der Dämpfung durch C23. Ein echter Überspannungsschutz unter 26 V bräuchte eine OVP-Abschaltung (Mehrkosten, Verlust im 5-A-Pfad); bei geregelten PD-Ladern bewusst nicht vorgesehen (E13). Eingangskapazität ab v0.5: **4 × 10 µF/50 V X7R 1210** (C9/C10/C21/C22) direkt an U6 + 100 nF, dazu **47 µF/35 V Alu-Elko** (C23, ESR ≈ 0,44 Ω) als Dämpfung gegen die Kabelinduktivität. Beim Anstecken liegen damit ≈ 80 µF an VBUS statt nominell 10 µF – bewusst in Kauf genommen.
- USB-ESD-Schutz USBLC6: VBUS-Pin jetzt an +5 V statt an VBUS (VBUS kann 15 V führen).
- Entfallen: Hohlbuchse, 5-V-Schraubklemme, Sicherung, Schottky-Diode USB→5 V, CC-Widerstände (macht der PD-Chip).
- **Kurzschluss / Sicherung (E8):** keine Sicherung auf der Platine. Der Wandler begrenzt den Strom (Talwert 8,1–12 A) und schaltet bei hartem Kurzschluss dauerhaft ab (UVP-Latch) → Platine aus, USB neu stecken. Dünne Strip-Leitungen bei Bedarf mit passender Inline-Sicherung im Kabel schützen.
- **J6 ist ein Ausgang** zum Strip-Ende, keine Einspeisung: Eingespeiste Spannung würde über die Body-Diode von Q2 auf +5 V zurückspeisen und das OVP-Latch des TPS51396A auslösen.

Leistung bei 5 V (grob, ~90 % Wirkungsgrad). Ohne Firmware fordert der HUSB238 **9 V mit 2 A** an (ISET) → ≈ 3,2 A am Ausgang; das reicht fürs TV-Ambilight (gemessen ~2 A, max. 3,26 A). Wählt die Firmware per I²C eine PDO, überschreibt das laut Datenblatt das RDO aus VSET/ISET – der angeforderte Strom sollte dann der PDO-Strom sein (**am Prototyp mit PD-Analysator/Lader prüfen**, bis dahin mit 2 A rechnen): 30-W-Lader (15 V/2 A) ≈ 5,4 A; 45-W-Lader (15 V/3 A oder 20 V/2,25 A) ≈ 7–8 A, begrenzt durch die Firmware-Grenze (Standard 5 A, E6). Geeignet z. B. Ugreen 45 W, Lenovo 45 W USB-C, Anker Nano 20/30/45/65 W.

## Stromversorgung bis v0.3 (Hohlstecker)

- **Hohlbuchse 5,5/2,1 mm** für ein Mean-Well-Steckernetzteil, **parallel dazu eine Schraubklemme** für Hutschienen-Netzteile oder längere Strips.
- Mean-Well-Adapter mit 5 V / 2,1-mm-Stecker (Händlerangaben, Datenblatt prüfen): GST25E05 4 A, GST36E05 4,3 A (Steckernetzteile), GST40A05 5 A, GST60A05 6 A (Tischnetzteile). Mehr als 6 A gibt es bei 5 V nicht als Adapter.
- **Netzteil richtig dimensionieren:** Alle LEDs auf Vollweiß schalten und den Strom auf der 5-V-Leitung messen (Multimeter in Reihe im 10-A-Bereich oder DC-fähige Strommesszange). Messwert + 20 % Reserve.
- Schutz: Die TVS-Diode SMBJ5.0A klemmt Überspannung. Bei Verpolung leitet sie, und die Sicherung löst aus.

## Messungen am TV-Strip (80 × SK6812 RGBW, diyHue-Firmware)

| Zustand | Strom (5 V, inkl. NodeMCU) |
|---|---|
| Aus | 0,096 A (davon ESP8266 ~70–80 mA) |
| Rot / Grün / Blau | je ~0,72 A |
| Gelb / Cyan / Magenta | 1,18 / 1,24 / 0,93 A |
| Weiß über Farbkoordinaten (wie vom TV) | 1,96 A |
| Weiß über Farbtemperatur 2000 / 2700 / 4000 / 6500 K | 2,38 / 2,63 / 2,93 / 3,26 A |

- Maximum 3,26 A (Kaltweiß), Ambilight-Betrieb höchstens ~2 A. Netzteil 5 V / 4 A reicht.
- Gegenprobe: Am Netzteil liegen bei 3,26 A noch 5,1 V an, es drosselt also nicht.
- Spannungsabfall: am Strip-Ende nur 4,2 V bei 5 cm Zuleitung, der Verlust entsteht im Strip-Kupfer. Beim TV-Strip ist optisch kein Unterschied sichtbar.
- Langer Strip (Bett, alter Aufbau): sichtbar andere Farben am Ende und farbiges Flackern am Anfang. Typische Ursachen sind Spannungsabfall und ein unsauberes Datensignal (3,3-V-Pegel, kein Serienwiderstand). Daher hat die Platine einen Pegelwandler, einen 330-Ω-Widerstand und **J6 für die Einspeisung am Strip-Ende**.

## ESP32-C3 statt ESP8266

- **Modul statt nacktem Chip** (ESP32-C3-WROOM-02): Antenne und Funkzulassung sind dabei, ein eigenes HF-Design ist nicht nötig.
- **Natives USB:** USB-C direkt an GPIO18/19, kein USB-Seriell-Chip nötig. ESD-Schutz USBLC6-2SC6.
- **Pinbelegung wie die diyHue-ESP32-C3-Sketches**, damit deren Firmware ohne Anpassung läuft.
- **Strapping-Pins** GPIO2, 8, 9 mit 10-kΩ-Pull-ups. GPIO9 ist gleichzeitig der An-Taster und der BOOT-Taster.

## Layout

- 80 × 54 mm, 2 Lagen, 1 oz Kupfer. Der Hochstrompfad (Wandler → MOSFET → J4/J6; bis v0.3: Eingang → Sicherung → MOSFET) läuft als 5–6 mm breite Kupferfläche (IPC-2221: 7 A ≈ 4,4 mm bei 10 °C Erwärmung). Die MOSFET-Lasche sitzt auf der +5V_LED-Fläche und dient als Kühlfläche.
- GND als Fläche auf beiden Lagen, Durchkontaktierungen zur Verbindung. Die Unterseite ist durchgehende Masse und trägt den Rückstrom.
- Antenne am Platinenrand, darunter und daneben kein Kupfer (Sperrfläche).
- Signale per Freerouting (GND wird nicht geroutet, sondern über Flächen und Durchkontaktierungen angebunden; Leistungsflächen sind für den Router Sperrflächen). Reproduzierbar mit `hardware/scripts/run5.sh` (v0.5; Freerouting ist nicht deterministisch, das Skript wiederholt bis DRC sauber ist).
- Fertigungsdaten: `hardware/fab/` (Gerber + Bohrdaten in `gerber/`, BOM, Centroid `*-pos.csv`/CPL `*-cpl.csv` mit Ursprung unten links, Renders in `render/`).

## WLAN-Empfang

Unter dem TV-Schrank hatte die NodeMCU nur **−74 dBm** Empfang. Die diyHue-Firmware kommt damit zurecht, WLED nicht (siehe unten).
Für das Layout heißt das: Die Modulantenne gehört an den Platinenrand, und unter und neben ihr darf kein Kupfer liegen. Ggf. als Variante das ESP32-C3-WROOM-02U mit Anschluss für eine externe Antenne vorsehen.

## Vergleich: Reicht ein fertiger WLED-Controller?

Getestet am 16.10.2026 auf derselben NodeMCU, im selben WLAN, mit WLED 16.0.1.

**Aufbau**
- WLED: SK6812 RGBW, 80 LEDs, GPIO3, drei Segmente (0–24, 25–54, 55–79).
- diyHue legt **pro WLED-Segment ein eigenes Hue-Licht** an, und der Entertainment-Modus bedient die Segmente einzeln per UDP.

**Ergebnis**
- Der Fernseher kann die drei WLED-Segmente zuordnen, **aber die Darstellung hängt stark hinterher**.
- WLED antwortete auf HTTP-Anfragen meist erst nach ~4 s, diyHue meldete die Lichter zeitweise als nicht erreichbar.
- Die diyHue-Firmware läuft auf identischer Hardware flüssig.

**Einordnung:** Auf einem ESP8266 bei schwachem WLAN ist der WLED-Weg deutlich schlechter. Ob das auf einem ESP32-C3 auch gilt, wird nach der Fertigung erneut getestet.

**WLED in diyHue einbinden**
- Die automatische Suche fand WLED nicht. mDNS kommt nicht in einen LXC-Container, und der Netz-Scan übersah das langsam antwortende Gerät.
- Manuell ging es per API (ein Aufruf je Segment, `Content-Type: application/json`):

  ```http
  POST /api/<key>/lights
  {"ip": "<WLED-IP>", "protocol": "wled",
   "config": {"lightName": "WLED TV rechts", "lightModelID": "LST002",
              "ledCount": 25, "mdns_name": "wled-tv", "mac": "<mac>",
              "segmentId": 0, "segment_start": 0, "udp_port": 21324}}
  ```

## Stolperfallen

- **diyHue-Suchlauf:** Er nimmt **alle** Tasmota- und Shelly-Geräte im Netz als Lichter auf, wenn diese Protokolle aktiviert sind, also z. B. auch Heizungsrelais oder Garagentoröffner. Ein „Alle aus“ würde sie mitschalten. Vor einer Suche die Protokolle prüfen oder Geräte gezielt per IP hinzufügen.
- **Vor Firmware-Experimenten ein Flash-Backup ziehen.** Das Zurückspielen geht dann ohne Arduino IDE, inklusive Einstellungen:

  ```bash
  esptool --port <port> read-flash 0 ALL backup.bin     # ~6 min bei 4 MB
  esptool --port <port> -b 460800 write-flash 0 backup.bin
  ```

  Das Backup enthält WLAN-Zugangsdaten, also nie veröffentlichen.
- **diyHue-Konfiguration** vor Experimenten sichern. Beim Wiederherstellen erst den Dienst stoppen, dann die Dateien kopieren, dann den Dienst starten. Der Dienst speichert beim Stoppen seinen aktuellen Zustand.
- **NodeMCU / ESP8266:** Die diyHue-Firmware nutzt GPIO3 (RX) für die LED-Daten. Bei angestecktem USB teilt sich dieser Pin die Leitung mit dem USB-Seriell-Chip, deshalb im Betrieb ohne USB testen.
- **USB-PD-Spannung nicht direkt nach dem Einstecken wechseln:** Ein Lenovo-65-W-Netzteil schaltet VBUS komplett ab, wenn der HUSB238 ≈ 1 s nach dem Einstecken 15 V anfordert (Apple 90 W verträgt es). Folge: Reset-Schleife und nach 10 Boots der ESPHome Safe Mode (5 min nur WLAN + OTA, Status-LED blinkt schnell). Abhilfe in der Firmware: frühestens 5 s nach dem Start wechseln, nicht neu anfordern, wenn die Spannung schon anliegt, Schleifen über ein Boot-Protokoll im Flash erkennen ([Protokoll 20.11.2026](PROTOKOLL-PD-NETZTEIL-2026-11-20.de.md)).

## Verwandte Projekte

- [diyhue/Lights – ESP-C3_Controller_Board](https://github.com/diyhue/Lights/tree/master/ESP32/ESP-C3_Controller_Board): ähnlicher Ansatz für WS2812/WS2815 mit MOSFET-Abschaltung, Lizenz CC BY-NC 3.0. Von dort stammt die Idee der Strip-Abschaltung, Dateien wurden nicht übernommen.
- Fertige WLED-Controller (z. B. QuinLED, Gledopto, Athom) als Alternative, wenn WLED reicht.
