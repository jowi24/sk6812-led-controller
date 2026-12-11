# Gehäusemaße SK6812 LED Controller (Platine Rev 0.5)

Quelle: `hardware/sk6812-led-controller.kicad_pcb`, erzeugt mit `hardware/scripts/run5.sh`.

## Koordinatensystem

- Der Ursprung (0/0) liegt an der Platinenecke unten links. Das ist der Drill/Place-Origin, den auch die Gerber-, Bohr- und Positionsdateien verwenden.
- X zeigt nach rechts, Y nach oben (Draufsicht auf die Bestückungsseite).
- Umrechnung aus KiCad-Koordinaten: X = x − 100, Y = 154 − y.
- Alle Maße in mm. Höhen gelten über der Platinenoberseite.

## Platine

| Größe | Wert |
|---|---|
| Außenmaß | 80,0 × 54,0 mm, rechteckig, keine Eckenradien |
| Dicke | 1,6 mm (Standard, 2 Lagen) |
| Bestückung | nur Oberseite. Unterseite ohne Bauteile, nur THT-Lötstellen (J4, J6, C7, J5, Stifte bis ca. 2 mm) |

## Montage- und Zugentlastungslöcher (NPTH, ohne Kupfer)

Um jedes Loch liegt eine Sperrfläche auf beiden Lagen: keine Leiterbahnen, Vias oder Kupferflächen. Bei H1–H4 ist zusätzlich der Courtyard Ø 6,9 mm bauteilfrei.

| Ref | X | Y | Loch | Sperrfläche | Zweck |
|---|---|---|---|---|---|
| H1 | 4,0 | 50,0 | Ø 3,2 (M3) | Ø 7 | Montage oben links |
| H2 | 76,0 | 50,0 | Ø 3,2 (M3) | Ø 7 | Montage oben rechts |
| H3 | 4,0 | 4,0 | Ø 3,2 (M3) | Ø 7 | Montage unten links |
| H4 | 76,0 | 6,5 | Ø 3,2 (M3) | Ø 7 | Montage unten rechts (2,5 mm höher als H3, damit SW3 mit seinem Freiraum Ø 9 daneben passt) |
| H5 | 55,0 | 51,6 | Langloch 4,0 × 2,5 (Längsachse X) | Langloch + 0,75 | Kabelbinder J6 (links neben J6, außerhalb des J6-Strompfads) |
| H6 | 77,0 | 23,0 | Ø 2,5 | Ø 4 | Kabelbinder J4 (rechter Rand unter J4) |
| H7 | 77,0 | 16,5 | Ø 2,5 | Ø 4 | Kabelbinder J4, Abstand zu H6: 6,5 mm |

- Abstand der M3-Löcher zum Antennen-Keepout: mindestens 21,5 mm (H3/H4). Gefordert sind ≥ 8 mm.
- **Abstandsbolzen:** Die Unterseite hat keine Bauteile. THT-Stifte stehen bis ca. 2 mm über. Empfohlen sind Bolzen ≥ 5 mm (≥ 3 mm Luftspalt unter den Stiften).

## Steckverbinder am Rand

| Ref | Rand | Lage | Front / Körper | Höhe |
|---|---|---|---|---|
| J3 USB-C (HRO TYPE-C-31-M-12) | links | Mitte der Öffnung Y = 26,0. Gehäuse Y 21,48…30,52 (9,04 breit) | Front bei X = −0,40, also 0,40 mm über den Rand (Fab-Umriss) | Gehäuse 3,26 (Datenblatt), Öffnungsmitte ≈ 1,6 |
| J4 Strip (Kefa KF128-5.08-3P, 3-pol.) | rechts | Körper Y 27,00…42,24 (15,24 breit). Klemmen Y = 39,70 / 34,62 / 29,54 (+5V_LED / DATA / GND) | Körper X 69,2…80,0 (10,7 tief, Front bündig mit dem Rand ±0,1), Kabeleinführung nach außen | **14,1** (Datenblatt) |
| J6 OUT (Kefa KF128-5.08-2P, 2-pol.) | oben | Körper X 60,46…70,62 (10,16 breit). Klemmen X = 63,00 / 68,08 (+5V_LED / GND) | Körper Y 43,2…54,0 (10,7 tief, Front bündig mit dem Rand ±0,1), Kabeleinführung nach außen | **14,1** (Datenblatt) |

Maße J4/J6 laut Hersteller-Zeichnung Cixi Kefa KF128-5.08 (LCSC C474953/C474952): Höhe 14,10 mm über Platine, Tiefe 10,70 mm, Pinreihe 5,40 / 5,30 mm von den Außenseiten, Pins 4,3 mm lang (stehen unten ≈ 2,7 mm über), Schraube M2,5 von oben, Abisolierlänge 6–7 mm, 22–12 AWG / 2,5 mm². Die Lage der Kabelöffnung (Höhe/Breite) ist in der Zeichnung nicht bemaßt – am Muster messen oder Öffnung im Gehäuse großzügig (≈ 5 × 5 mm je Pol, Unterkante ≈ 1,5 mm über Platine) vorsehen.

J4/J6 nutzen eigene Footprints `sk6812:TerminalBlock_Kefa_KF128-5.08_1x0n_P5.08mm_Horizontal` (Bohrung Ø 1,4 mm laut Hersteller statt 1,3 mm beim Phoenix-Footprint, Körperkontur 10,7 mm tief). Pinpositionen unverändert; die KF128 ist 0,1–0,2 mm tiefer zur Front als die Phoenix-Kontur und endet damit bündig mit dem Rand. Das 3D-Modell ist weiterhin das Phoenix-Modell (≈ 13,8 mm) – für die Gehäusekonstruktion gelten die Datenblattmaße oben.

## Taster (TS-1187A-B-A-B, 5,1 × 5,1 mm, oben betätigt)

| Ref | Funktion | X | Y | Höhe Betätiger |
|---|---|---|---|---|
| SW1 | RESET | 12,0 | 3,4 | ≈ 1,5 |
| SW2 | ON / BOOT | 58,3 | 3,4 | ≈ 1,5 |
| SW3 | OFF | 68,3 | 3,4 | ≈ 1,5 |

- Mittenabstand SW2–SW3: 10,0 mm. SW1 sitzt allein links unten.
- Um jeden Taster ist ein Kreis Ø 9 mm frei von Bauteilen über 1 mm Höhe. Das U1-Modul (Gehäusekante X ≤ 49,05) ist 9,25 mm von SW2 entfernt.
- Kein Taster liegt im Antennen-Keepout.
- Die Beschriftung RESET, ON/BOOT und OFF steht auf dem Bestückungsdruck über den Tastern.

## Status-LED

| Ref | X | Y | Hinweis |
|---|---|---|---|
| D3 „WiFi“ (0603) | 63,3 | 9,0 | Ø 5 mm frei von Bauteilen, für Lichtleiter oder Fenster. Liegt zwischen SW2 und SW3, 5,6 mm über deren Mittellinie. |

## Wärmequellen (für Lüftungsschlitze im Deckel)

| Ref | Bauteil | Mitte X / Y | Fläche (Fab) | Höhe |
|---|---|---|---|---|
| U6 | Buck TPS51396A (≈ 1,4 W) | 19,5 / 38,0 | X 17,95…21,05, Y 36,45…39,55 | ≈ 1 |
| L1 | Speicherdrossel 11 × 10 mm | 21,75 / 48,6 | X 16,20…27,30, Y 43,55…53,65 | ≈ 4 |
| Q2 | P-MOSFET AOD4185 (≈ 1,4 W bei 7 A) | 53,5 / 46,0 | X 47,64…57,66, Y 42,70…49,30 | ≈ 2,3 |

Unter U6, Q2 und L1 sitzen auf der Unterseite keine Bauteile. Die gesamte Bestückung ist oben.

## Höchste Bauteile

| Ref | Höhe | Lage |
|---|---|---|
| J4, J6 | 14,1 | siehe Steckverbinder |
| J5 UART-Stiftleiste (DNP, optional) | ≈ 8,7 | X 21,0, Y 11,4…3,8 (senkrecht) |
| C7 330 µF, liegend | 8,0 | Körper X 46,95…60,55, Y 32,4…40,5. Anschlüsse bei X 47,0, Y 38,2 (+) und Y 34,7 (−) |
| C23 | 5,9 | X 1,95…8,65, Y 38,65…45,35 |

## Antennenbereich ESP32-C3-WROOM-02 (U1)

- Keepout: X 25,5…54,5, Y 0…6,2. Kein Kupfer auf beiden Lagen, keine Löcher oder Inserts, Metall ≥ 8 mm entfernt.
- Das Modulende (Antenne) liegt bündig am unteren Rand: X 30,95…49,05, Y = 0.
- Das Gehäuse sollte dort aus Kunststoff sein, ohne Metall oder Schrauben.

## Bestückungsdruck

- Titelblock in der Mitte (um X 36,3 / Y 31,8), 4 Zeilen, Schrifthöhe 1,1 mm, zentriert:
  - „SK6812 LED Controller“
  - „Rev 0.5 (2026-10)“
  - „Dr. Joachim Wilke“
  - „Smarthome? Aber sicher!“
