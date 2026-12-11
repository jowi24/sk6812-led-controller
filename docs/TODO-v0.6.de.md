# TODOs für Rev 0.6

Gesammelt bei der Prüfung der Musterfotos von PCBWay (Rev 0.5) am 09.11.2026.
Für die Bestückung waren diese Punkte unkritisch, weil PCBWay nach CPL und BOM bestückt und nicht nach dem Bestückungsdruck.

## Bestückungsdruck (F.Silkscreen)

### Fehlende Referenzen
Die Referenz ist im Footprint auf `hide` gesetzt und fehlt deshalb auf der Platine:

- [ ] **U3** (74AHCT1G125): Referenz einblenden und neben den Chip setzen. Der Offset steht derzeit bei (−165 / −124) mm, also weit außerhalb der Platine.
- [ ] **R18** (220 k): Referenz einblenden. Auf dem Foto hat der Widerstand zwischen R17 und R19 kein Label.
- [ ] R17 und R27 haben eine ausgeblendete Referenz, auf der Platine steht aber trotzdem ein Label (vermutlich als separater Text). Vereinheitlichen: Referenz einblenden, den Zusatztext entfernen.

### Irreführend platzierte Labels
Diese Labels liegen näher an einem fremden Bauteil als am eigenen:

| Label | steht bei | Abstand eigenes / fremdes Teil |
|---|---|---|
| U2 | C2 | 4,8 / 1,6 mm (die 180°-Drehung schiebt das Label auf die andere Seite von C2) |
| R6 | C19 | 2,6 / 1,6 mm |
| R10 | R9 | 3,3 / 1,5 mm |
| R21 | R20 | 3,1 / 2,3 mm |
| R22 | R31 | 4,7 / 3,1 mm |
| C14 | R17 | 3,5 / 2,4 mm |

- [ ] Die Labels oben direkt an ihr Bauteil setzen.
- [ ] Danach den Check erneut laufen lassen (siehe unten). Grenzfälle wie R14/R15, R16/R17, R19/R15, R31/U5 und Q1/TP6 dabei mit ansehen.

### Prüfskript
- [ ] Unter `hardware/scripts/` ein Skript ablegen, das vor jedem Export meldet:
  - ausgeblendete Referenzen (außer H*, TP*)
  - Labels, die näher an einem fremden Footprint als am eigenen liegen
  - Rotation des Footprints berücksichtigen (absolute Labelposition = Footprint-Position + gedrehter Offset)
  - große Bauteile (Elkos, Klemmen, Taster) per Bounding-Box statt über die Mitte bewerten

## Bauteile / BOM

- [x] **U3 geklärt (09.11.):** Der Aufdruck „37QH“ ist laut TI-Datenblatt (Package Option Addendum, Spalte „Part marking“) eine offizielle Markierung des SN74AHCT1G125DBVR: (37QH, 3BEF, B253, B25G, B25J, B25L, B25S). Die PCBWay-Angebots-BOM vom 23.10. nennt TI SN74AHCT1G125DBVR, „No substitution“. Keine Rückfrage nötig.
  - [ ] Beim ersten Test trotzdem den Pegel am Datenausgang hinter R7 mit dem Oszi messen (5-V-Pegel erwartet).
- [x] D5: In der BOM stand PESD5V0S1BL (SOD-882). Für den SOD-323-Footprint ist es **PESD5V0S1BA,115** (LCSC C19224), in Rev 0.5 nach der Rückfrage des Bestückers getauscht und in der BOM korrigiert.

## Erledigt / geprüft in Rev 0.5 (zur Info)

- Polung aller gepolten Bauteile auf den Musterfotos korrekt: C7, C23, D1, D3 (von PCBWay mit „+“-Aufkleber markiert), D4, D6, D7
- Pin 1 von U2, U3, U4, U5 und U6 korrekt
- Alle Widerstandswerte laut Aufdruck korrekt (EIA-96 bzw. 3-stellig), inkl. R30 = 6,04 k und R31 = 10,5 k für den HUSB238
- Markierungscodes gegen die Datenblätter geprüft: U2 „G3P“ = AP2112K-3.3TRG1 (Diodes), U3 „37QH“ = SN74AHCT1G125DBVR (TI), D1 „LX“ = SMBJ22A (Littelfuse), D4 „W8“ = BZT52C5V1 (Diodes), D5 „E6“ = PESD5V0S1BA (Nexperia), D6/D7 „2E“ = PESD24VS1UA (Nexperia), U4 „UL26“ = USBLC6-2SC6, Q1 „1AM“ = MMBT3904, Q2 „D4185“ = AOD4185
