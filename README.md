# SK6812 LED Controller (diyHue / ESPHome)

[Deutsche Version](README.de.md)

ESP32-C3 controller for 5 V SK6812 RGBW LED strips, powered from a USB-C charger.
I built it for an **Ambilight extension under the TV cabinet** with [diyHue](https://github.com/diyhue/diyHue)
(Philips Ambilight + Hue without a Philips bridge or cloud). The same board drives a **180-LED bed light** with
ESPHome and Home Assistant.

![Board top](hardware/fab/render/render3d_top.png)

> **Status: Rev 0.5, manufactured and in daily use** (TV since November 2026, bed since November 2026).
> Known limits and open points for the next revision: [docs/TODO-v0.6.de.md](docs/TODO-v0.6.de.md) and
> the thermal results below.

## Features

- **USB-C Power Delivery:** a HUSB238 negotiates 5/9/12/15/18/20 V (max. 20 V, no PPS). Without firmware it
  starts at 9 V / 2 A (≈ 18 W, ≈ 3.2 A at 5 V), which is enough for a TV ambilight on a phone charger.
  The firmware reads the charger's offers over I²C (address 0x08) and can request another voltage.
- **8 A buck converter** TPS51396A to 5 V, forced PWM at 600 kHz (no audible coil whine at standby).
- Also runs on plain 5 V USB supplies without PD (the converter passes ~4.4–4.6 V through); the firmware measures
  VBUS and limits brightness.
- **ESP32-C3-WROOM-02** module (certified radio, antenna at the board edge with copper keep-out), native USB on the
  same USB-C connector for flashing and logs.
- **Level shifter** 3.3 V → 5 V (74AHCT1G125) with 330 Ω series resistor and ESD protection on the data output.
- **Strip power switch:** P-MOSFET AOD4185 turns the strip off completely (SK6812 draw current even when black).
  Soft start (~1 ms) limits the inrush into the strip capacitors to ~1.5 A.
- **Second LED output (J6)** to the strip end, behind the MOSFET. **Output only, do not feed power in.**
- Monitoring for the firmware: VBUS (ADC), PD contract (I²C), PGOOD of the 5 V converter.
- Two buttons (on / off, one is BOOT), reset button, status LED, UART header.
- 80 × 54 mm, 2 layers, 1 oz copper. 3D-printable case in [hardware/enclosure](hardware/enclosure).
- Pin mapping compatible with the ESP32-C3 sketches of [diyhue/Lights](https://github.com/diyhue/Lights).

| Function | GPIO |
|---|---|
| LED data | 10 |
| Strip power switch (MOSFET) | 4 |
| Status LED | 7 |
| Button ON / BOOT | 9 |
| Button OFF | 8 |
| Spare (TP6) | 5 |
| PD_SCL / PD_SDA (I²C to HUSB238, 0x08) | 0 / 1 |
| PGOOD 5 V converter (low = not ok) | 6 |
| VBUS_SENSE (ADC, divider 100k/10k → ×11) | 3 |
| USB D− / D+ | 18 / 19 |

## Firmware

ESPHome configuration and custom components (diyHue Entertainment, USB-PD voltage selection, flicker-free
SPI/DMA LED output) are in a separate repository:
**[jowi24/esphome-sk6812-led-controller](https://github.com/jowi24/esphome-sk6812-led-controller)**.

First flash: hold the ON/BOOT button while plugging in USB-C, then flash with ESPHome over USB. After that, updates
go over Wi-Fi (OTA).

Notes for your own firmware:

- Turn on the LEDs only after the PD contract is confirmed (PD_STATUS0/1). On I²C errors stay in a 5 V minimum mode.
- Request a voltage change at the earliest 5 s after boot and not when the wanted voltage is already present.
  One 65 W charger cut VBUS when asked for 15 V one second after plugging in
  ([report, German](docs/PROTOKOLL-PD-NETZTEIL-2026-11-20.de.md)).
- Power budget = negotiated current × VBUS × 0.85 (without PD: 5 V × 1.5 A). ESPHome applies color correction
  before the gamma curve: to limit the current to a fraction f, set the correction to f^(1/2.8), not f.
- Set the LEDs to black before switching them off via GPIO4. Add at most 470 µF at the strip.

## Measurements (Rev 0.5, bed strip, 180 × SK6812 RGBW, 100 % white)

| USB-PD voltage | VBUS under load | Power at the wall | Converter hotspot (22 °C room) |
|---|---|---|---|
| 9 V | 8.55 V | 27.5 W | – (charger at its limit) |
| 15 V | 14.89 V | 26.8 W | 85–86 °C |
| 20 V | 20.46 V | 26.9 W | 94–96 °C |

Rule of thumb: use the lowest voltage at which the charger delivers your power with ~30 % headroom.
At ~27 W the 2-layer / 1 oz board reaches its comfortable limit; the datasheet layout uses 4 layers / 2 oz.
The firmware default is therefore 5 A continuous at the 5 V output.

## Safety

- No mains voltage on the board, but up to 20 V at the input and up to ~7 A at the LED outputs.
- **No fuse on the board.** The converter limits the current and latches off on a hard short: unplug USB and plug it
  back in. Protect thin strip wires with an inline fuse sized for the wire.
- The TVS diode at VBUS catches spikes, not a permanent overvoltage. Use regulated USB-PD chargers.
- J6 is an output. Feeding voltage into J6 back-powers the 5 V rail through the MOSFET's body diode and trips the
  converter's overvoltage latch.

## Files

| Path | Content |
|---|---|
| `hardware/*.kicad_*` | KiCad 10 project (schematic, PCB, project-local symbols and footprints) |
| `hardware/sk6812-led-controller-schematic.pdf` | schematic as PDF |
| `hardware/fab/` | Gerber + drill (`gerber/`, also as ZIP), BOM, CPL/centroid, renders |
| `hardware/enclosure/` | case (FreeCAD script, FCStd, STEP, STL) |
| `hardware/scripts/` | layout pipeline (`run5.sh`), fabrication outputs (`fab5.sh`), renders (`render5.sh`) |
| `scripts/make_bom.py` | BOM generator from the schematic fields (Manufacturer, MPN, LCSC, DNP) |
| `docs/` | design decisions, risk analysis, lessons learned, measurements (German) |

`python3 scripts/make_bom.py` creates `hardware/fab/sk6812-led-controller-bom.csv` from the schematic.
`hardware/scripts/run5.sh` needs KiCad 10, Java and [Freerouting](https://github.com/freerouting/freerouting)
(`FREEROUTING_JAR=/path/to/freerouting.jar`).

## Documentation (German)

- [ERKENNTNISSE.de.md](docs/ERKENNTNISSE.de.md): lessons learned, measurements, WLED comparison, pitfalls
- [ENTSCHEIDUNGEN-v0.5.de.md](docs/ENTSCHEIDUNGEN-v0.5.de.md): design decisions for Rev 0.5 (PD controller, inrush, thermal, fuse, cost)
- [RISIKOMANAGEMENT-v0.5.de.md](docs/RISIKOMANAGEMENT-v0.5.de.md): risk analysis and prototype test plan
- [DESIGN-REVIEW-v0.4.de.md](docs/DESIGN-REVIEW-v0.4.de.md): review of Rev 0.4
- [GEHAEUSE-MASSE.de.md](docs/GEHAEUSE-MASSE.de.md): dimensions for the case
- [BOM.de.md](docs/BOM.de.md): requirements for the BOM generator

## License

- Hardware, enclosure and documentation: [CC BY-NC-SA 4.0](LICENSE). Commercial use only with permission.
- Scripts: [MIT](LICENSE-SCRIPTS).
- Firmware: MIT, in the [firmware repository](https://github.com/jowi24/esphome-sk6812-led-controller).

Inspired by the [diyHue ESP-C3 Controller Board](https://github.com/diyhue/Lights/tree/master/ESP32/ESP-C3_Controller_Board)
(CC BY-NC 3.0): the idea of switching the strip with a MOSFET and the pin mapping. No files were copied.

---
A project by [Smarthome? Aber sicher.](https://smarthome-aber-sicher.de) – Joachim Wilke
