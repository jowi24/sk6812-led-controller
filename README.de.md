# SK6812 LED Controller (diyHue / ESPHome)

[English version](README.md)

Offene Hardware (nicht kommerziell) für SK6812-LED-Strips (5 V, RGBW) auf Basis des ESP32-C3.
Entstanden für eine **Ambilight-Erweiterung unter dem TV-Schrank** mit [diyHue](https://github.com/diyhue/diyHue)
(Philips Ambilight + Hue, ohne Philips-Bridge und ohne Cloud) – und genauso nutzbar mit **ESPHome / Home Assistant**,
z. B. für eine lange Bettbeleuchtung.

> Status: **Rev 0.5, gefertigt und im Alltag im Einsatz** (TV und Bett seit November 2026). Bekannte Grenzen und offene Punkte für die nächste Revision: [docs/TODO-v0.6.de.md](docs/TODO-v0.6.de.md).

## Features

- **Stromversorgung über USB-C PD**: HUSB238 handelt die Spannung aus – Start immer 9 V (VSET), angefordert werden 2 A (ISET), also ohne Firmware ≈ 18 W (≈ 3,2 A am 5-V-Ausgang). Danach **liest die Firmware per I²C (Adresse 0x08)**, welche Festspannungen das Ladegerät mit welchem Strom kann, und wählt bei Bedarf eine andere (5/9/12/15/18/20 V, **max. 20 V** – mehr kann der Chip nicht anfordern, kein PPS). TPS51396A wandelt auf 5 V (bis 8 A). TV-Ambilight läuft schon mit einem 20-W-Handylader (9 V), lange Strips mit 45 W+
- Läuft auch an normalen 5-V-USB-Netzteilen ohne PD (Wandler reicht ~4,4–4,6 V durch); die Firmware misst die Eingangsspannung und begrenzt die Helligkeit
- ESP32-C3-WROOM-02 (Modul mit Antenne und Funkzulassung), dieselbe USB-C-Buchse zum Flashen und Debuggen
- ESP liest den PD-Status per I²C (PD_STATUS0/1) und misst VBUS über einen Spannungsteiler (GPIO3); GPIO5 ist frei (Reservepad TP6)
- Pegelwandler 3,3 V → 5 V (74AHCT1G125) für saubere Datensignale
- P-MOSFET schaltet den Strip im Aus-Zustand komplett stromlos (SK6812 ziehen auch „aus“ Strom)
- Ausgelegt für lange Strips bis ca. 7 A; Strompfad als Kupferflächen (1 oz)
- Zweiter LED-Ausgang (J6) zum Strip-Ende, hinter dem MOSFET. **Nur Ausgang – keine Spannung einspeisen** (Rückspeisung über die Body-Diode von Q2 löst die Überspannungsabschaltung des Wandlers aus)
- TVS-Schutzdiode an VBUS (gegen Spitzen, kein Schutz gegen dauerhafte Überspannung), ESD-Schutz an USB (D+/D−, CC1/CC2) und Datenausgang, Puffer-Elko am Strip-Ausgang und gedämpfte Eingangskapazität
- Keine Sicherung auf der Platine: Der Wandler begrenzt den Strom. **Bei Kurzschluss am Strip schaltet er dauerhaft ab – USB-Stecker ziehen und neu stecken.** Dünne Strip-Leitungen bei Bedarf mit passender Inline-Sicherung im Kabel schützen
- Zwei Taster (An / Aus, einer davon BOOT), Reset-Taster, Status-LED, UART-Stiftleiste
- Pinbelegung kompatibel zu den ESP32-C3-Sketches von [diyhue/Lights](https://github.com/diyhue/Lights)

| Funktion | GPIO |
|---|---|
| LED-Daten | 10 |
| Strip-Stromschalter (MOSFET) | 4 |
| Status-LED | 7 |
| Taster AN / BOOT | 9 |
| Taster AUS | 8 |
| Reserve (TP6) | 5 |
| PD_SCL / PD_SDA (I²C zum HUSB238, Adresse 0x08) | 0 / 1 |
| PGOOD 5-V-Wandler (low = Spannung nicht ok) | 6 |
| VBUS_SENSE (ADC, Teiler 100k/10k → ×11) | 3 |
| USB D− / D+ | 18 / 19 |

### Hinweise für die Firmware

- LEDs erst einschalten, wenn der PD-Contract per I²C bestätigt ist (PD_STATUS0/1); bei I²C-Fehler 5-V-Minimalmodus.
- Spannungswechsel nur auf Benutzeranforderung: SRC_PDO_x prüfen → SRC_PDO schreiben → GO_COMMAND = 0x01 → PD_STATUS und VBUS_SENSE prüfen. LEDs vorher aus.
- Leistungsgrenze = ausgehandelter Strom × VBUS × 0,85 (ohne PD: 5 V × 1,5 A), Standard höchstens 5 A dauerhaft; PGOOD bei VBUS < 6 V nur als Hinweis werten.
- Vor dem Abschalten über GPIO4 die LEDs schwarz schalten; zusätzliche Kapazität am Strip höchstens 470 µF.

## Firmware

ESPHome-Konfiguration und eigene Komponenten (diyHue-Entertainment, USB-PD-Spannungswahl, flackerfreie LED-Ausgabe per SPI/DMA) liegen in einem eigenen Repository: **[jowi24/esphome-sk6812-led-controller](https://github.com/jowi24/esphome-sk6812-led-controller)**.

Erstes Flashen: Taster AN/BOOT gedrückt halten, USB-C einstecken, mit ESPHome per USB flashen. Danach gehen Updates per WLAN (OTA).

## Sicherheit

- Keine Netzspannung auf der Platine, aber bis 20 V am Eingang und bis ca. 7 A an den LED-Ausgängen.
- **Keine Sicherung auf der Platine.** Der Wandler begrenzt den Strom und schaltet bei Kurzschluss dauerhaft ab: USB ziehen und neu stecken. Dünne Strip-Leitungen mit einer passenden Inline-Sicherung schützen.
- Die TVS-Diode an VBUS fängt Spitzen ab, keine dauerhafte Überspannung. Geregelte USB-PD-Netzteile verwenden.
- J6 ist ein Ausgang. Eingespeiste Spannung speist über die Body-Diode des MOSFET auf +5 V zurück und löst die Überspannungsabschaltung des Wandlers aus.

## Stückliste (BOM)

`python3 scripts/make_bom.py` erzeugt `hardware/fab/sk6812-led-controller-bom.csv` direkt aus dem Schaltplan (Felder Manufacturer, MPN, LCSC, DNP): eine Zeile pro Bauteiltyp, Spalten wie in der PCBWay-BOM-Vorlage (Item #, Designator, Qty, Manufacturer, Mfg Part #, Description / Value, Package/Footprint, Mounting Type, Your Instructions / Notes; LCSC-Nummer als Zweitquelle in den Notizen), DNP-Teile in einem eigenen Block „DO NOT INSTALL“ am Ende, nur ASCII, ohne Testpunkte. Nach jeder Schaltplanänderung neu erzeugen; Anforderungen an den Schaltplan: [docs/BOM.de.md](docs/BOM.de.md). Unbestückt (DNP): J5 (UART-Leiste).

## Dokumentation

- [docs/ERKENNTNISSE.de.md](docs/ERKENNTNISSE.de.md) – Erkenntnisse, Messungen, WLED-Vergleich, Stolperfallen
- [docs/ENTSCHEIDUNGEN-v0.5.de.md](docs/ENTSCHEIDUNGEN-v0.5.de.md) – Designentscheidungen Rev 0.5
- [docs/RISIKOMANAGEMENT-v0.5.de.md](docs/RISIKOMANAGEMENT-v0.5.de.md) – Risikoanalyse und Prüfplan
- [docs/PROTOKOLL-PD-NETZTEIL-2026-11-20.de.md](docs/PROTOKOLL-PD-NETZTEIL-2026-11-20.de.md) – Reset-Schleife mit einem 65-W-Netzteil
- [docs/TODO-v0.6.de.md](docs/TODO-v0.6.de.md) – offene Punkte für Rev 0.6
- [hardware/enclosure/README.de.md](hardware/enclosure/README.de.md) – Gehäuse

## Lizenz

- Hardware, Gehäuse und Dokumentation: [CC BY-NC-SA 4.0](LICENSE). Kommerzielle Nutzung nur nach Absprache.
- Skripte: [MIT](LICENSE-SCRIPTS).
- Firmware: MIT, im [Firmware-Repository](https://github.com/jowi24/esphome-sk6812-led-controller).

Inspiriert vom [ESP-C3_Controller_Board](https://github.com/diyhue/Lights/tree/master/ESP32/ESP-C3_Controller_Board) des diyHue-Projekts (CC BY-NC 3.0). Übernommen sind nur die Idee der Strip-Abschaltung und die Pinbelegung, keine Dateien.

---
Ein Projekt von [Smarthome? Aber sicher.](https://smarthome-aber-sicher.de) – Joachim Wilke
