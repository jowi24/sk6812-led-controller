# BOM-Erzeugung: Anforderungen an den Schaltplan

`scripts/make_bom.py` erzeugt `hardware/fab/sk6812-led-controller-bom.csv` aus dem Schaltplan
(über `kicad-cli sch export bom`). Damit das funktioniert, muss der Schaltplan Folgendes erfüllen.
Bei Verstößen bricht das Skript mit einer Meldung ab (Ausnahmen unten markiert).

## Voraussetzungen

- `kicad-cli` (KiCad ≥ 8, getestet mit 10.0.6) im `PATH`.
- Schaltplan liegt unter `hardware/sk6812-led-controller.kicad_sch`, Ausgabe nach `hardware/fab/`.

## Pflichtfelder pro Bauteil

| Feld | Regel |
|---|---|
| **Reference** | Buchstaben + Zahl (`R12`, `SW3`) – wird für die natürliche Sortierung zerlegt. Annotation vollständig, keine `R?`. |
| **MPN** | exakte Herstellerteilenummer. **Pflicht** für jedes bestückte Bauteil, sonst Abbruch (`R5: MPN fehlt`). Nur DNP-Teile dürfen ohne MPN sein (Ausgabe `-`). |
| **Manufacturer** | Herstellername. Leer → Ausgabe `generic` (kein Abbruch). |
| **LCSC** | LCSC-Nummer (`C12345`). Leer erlaubt (kein Abbruch), dann fehlt die Zweitquelle in der Notiz-Spalte. |
| **Footprint** | muss zu einem Muster in der Tabelle `PKG` im Skript passen, sonst Abbruch (`Unbekannter Footprint: …`). |

Gruppiert wird nach **MPN + DNP-Status**: gleiche MPN = eine Zeile. Zwei Bauteile mit gleicher MPN
aber unterschiedlichem Footprint würden daher fälschlich zusammengefasst – gleiche MPN muss immer
gleiche Bauform bedeuten.

## Beschreibung (Spalte Description / Value)

Kommt **nicht** aus dem Schaltplan, sondern aus der Tabelle `DESC` im Skript (Schlüssel = MPN).
Neue MPN → Eintrag in `DESC` ergänzen, sonst Abbruch (`Beschreibung fehlt fuer …`).
Das `Value`-Feld im Schaltplan wird für die BOM nicht verwendet.

## Bauform und Montageart

- **Package** wird aus dem Footprint-Namen über `PKG` abgeleitet (erstes passendes Muster gewinnt –
  spezielle Muster wie `SOT-23-6` vor `SOT-23`).
- **Type = THT**, wenn der Footprint-Name `Capacitor_THT`, `TerminalBlock` oder `PinHeader` enthält,
  sonst SMD. Neue THT-Bibliotheken (z. B. `Connector_JST` THT) in `THT` ergänzen.

## DNP (nicht bestücken)

- Im Schaltplan am Symbol **„Do not populate“** setzen (`dnp yes`) **und „Exclude from BOM“ aus lassen**
  (`in_bom yes`). Mit `in_bom no` taucht das Teil gar nicht in der BOM auf.
- DNP-Teile stehen nicht in der Hauptliste, sondern in einem eigenen Block „DO NOT INSTALL“ am Ende
  (Item `DNP1` …, Qty 0, Notiz `DO NOT INSTALL`). PCBWay hatte bei einem DNP-Teil in der Hauptliste nachgefragt.
- Aktuell DNP: J5 (UART-Leiste).

## Ausgelassene Bauteile

- Referenzen mit **`TP`** (Testpunkte, nur Pads) werden immer weggelassen.
- Symbole mit „Exclude from BOM“ (`in_bom no`), z. B. Power-Symbole und PWR_FLAG, liefert KiCad nicht mit.
- Weitere reine Footprint-Bauteile ohne Bestückung (Montagelöcher, Logos, Fiducials) brauchen
  `in_bom no` oder eine Referenz mit `TP`-Präfix – sonst Abbruch wegen fehlender MPN.

## Zeichensatz

Alle Felder, die in die BOM gehen (Reference, Manufacturer, MPN, LCSC, DESC-Einträge), müssen
**reines ASCII** sein – keine `µ`, `Ω`, Umlaute, `–`. Sonst Abbruch (`Nicht-ASCII-Zeichen in der BOM`).
Kommas und `&` sind erlaubt (CSV-Quoting übernimmt das Skript).

## Ablauf nach Schaltplanänderung

1. Felder MPN/Manufacturer/LCSC am neuen/geänderten Bauteil setzen.
2. Neue MPN in `DESC`, ggf. neuen Footprint in `PKG` eintragen.
3. `python3 scripts/make_bom.py` – Ausgabe prüfen (Zeilen/Bauteile/DNP-Zahl).
4. Nach dem Layout: Designatoren der BOM gegen die Pick&Place-Datei (CPL) prüfen.

## Ersatzteile (Notiz-Spalte)

Jede bestückte Position bekommt in `Your Instructions / Notes` entweder `Substitute allowed: …` oder
`No substitution`. Die Regeln stehen in `SUBST` in `scripts/make_bom.py` (Muster auf die MPN):
Ersatz erlaubt nur für MLCC, 0603-Widerstände, die grüne LED, die Z-Diode D4 und Q1 (MMBT3904).
Fest sind ICs, L1, Q2, Schutzdioden, Elkos (ESR/Bauform), Stecker und Taster (Footprint).
Neue MPNs ohne passendes Muster sind automatisch `No substitution`.
