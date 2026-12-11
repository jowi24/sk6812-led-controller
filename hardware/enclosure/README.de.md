# Gehäuse SK6812 LED Controller (Platine Rev 0.5)

Parametrisch in FreeCAD erzeugt aus `gehaeuse.py`. Die Maße stammen aus `docs/GEHAEUSE-MASSE.de.md`.

```bash
PYTHONIOENCODING=utf-8 /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd gehaeuse.py
```

Das Skript schreibt `gehaeuse.FCStd` (Wanne, Deckel und Platine zur Kontrolle), STEP- und STL-Dateien. Außerdem prüft es, ob sich Platine und Gehäuse überschneiden. `platine.step` stammt aus `kicad-cli pcb export step … --drill-origin --subst-models`.

## Maße

- Außen 85 × 59 × 25,7 mm (mit Laschen 101 mm breit), Wand 2 mm, Boden 2 mm, Deckel 2 mm
- Platine auf 5-mm-Bolzen, 15,1 mm Innenhöhe über der Platine (KF128-Klemmen 14,1 mm)

## Teile und Druck

| Datei | Druck |
|---|---|
| `gehaeuse-wanne.stl` | Boden aufs Bett, keine Stützen |
| `gehaeuse-deckel.stl` | schon gedreht: Oberseite aufs Bett, keine Stützen |

PETG empfohlen, weil die Federzungen der Taster flexen müssen und Q2/U6 unter Last warm werden. Für die Status-LED eignet sich transparentes Filament als Einlage, oder man lässt das Ø-2,5-mm-Loch offen.

## Montage

1. Platine in die Wanne legen (USB-C links).
2. Kabel für J4 (rechts) und J6 (oben) anklemmen und in die Kerben legen. Kabelbinder durch H5/H6/H7 dienen als Zugentlastung.
3. Deckel aufsetzen. Seine Zungen schließen die Kerben bis auf eine Öffnung von 7 mm Höhe.
4. 4× M3 Senkkopf von unten (M3 × 16 oder M3 × 20, selbstschneidend in die 2,5-mm-Vorbohrung). Die Schrauben klemmen die Platine zwischen Bolzen und Deckelsäulen.
5. Optional: Laschen (Ø 3,6 mm, gesenkt) zum Anschrauben unter den TV-Schrank.

## Geprüft am gedruckten Gehäuse

- Taster TS-1187A: Die Stößel im Deckel betätigen alle Taster zuverlässig (Betätigerhöhe 1,5 mm, `BTN_H`/`BTN_GAP`), obwohl es für die Taster kein 3D-Modell gibt.

## Noch ungeprüft

- USB-C hat kein 3D-Modell. Die Öffnung (12,4 × 6,6 mm, Mitte 1,6 mm über der Platine) folgt dem Datenblatt.
- Die Lage der Kabeleinführung der KF128 ist nicht bemaßt. Die Öffnung reicht von 1 bis 8 mm über der Platine.
