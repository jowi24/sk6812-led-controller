# -*- coding: utf-8 -*-
"""
Gehäuse für den SK6812 LED Controller (Platine Rev 0.5, 80 x 54 mm).

Erzeugt mit FreeCAD (Part-Workbench, ohne GUI):
    freecadcmd gehaeuse.py            -> FCStd + STEP + STL im Ordner dieses Skripts

Konzept
- Wanne (Unterteil) mit 4 Abstandsbolzen, Platine liegt lose drauf.
- Deckel mit 4 Säulen, die von oben auf die Platine drücken.
- 4x M3 Senkkopf von unten durch Wanne + Platine in die Deckelsäulen
  (Vorbohrung 2,5 mm für selbstschneidende M3 oder Gewinde schneiden).
  Länge: M3 x 16 (7,4 mm Eingriff) oder M3 x 20 (11,4 mm).
- USB-C links, Kabelschlitze für J4 (rechts) und J6 (oben) als Kerben in der
  Wannenwand, die der Deckel mit Zungen von oben verschließt: Kabel kann man
  einlegen, auch mit fertig gecrimpten Enden.
- Taster RESET / ON / OFF als Federzungen im Deckel mit Stößel.
- Loch über der WiFi-LED, Lüftungsschlitze über Buck-Wandler/Drossel und MOSFET.
- Optional 2 Laschen zum Anschrauben (z. B. unter den TV-Schrank).

Koordinaten wie in docs/GEHAEUSE-MASSE.de.md: Ursprung Platinenecke unten
links, X rechts, Y oben, Z = 0 ist die Unterseite der Wanne.
"""
import os
import FreeCAD as App
import Part
from FreeCAD import Vector as V

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = HERE

# ---------------------------------------------------------------- Parameter
PCB_W, PCB_H, PCB_T = 80.0, 54.0, 1.6
GAP = 0.5            # Luft Platine <-> Innenwand
WALL = 2.0           # Wandstärke
FLOOR = 2.0          # Bodenstärke
LID_T = 2.0          # Deckelstärke
STANDOFF_H = 5.0     # Abstandsbolzen (THT-Stifte stehen ~2 mm über)
COMP_H = 14.1        # höchstes Bauteil (J4/J6 Kefa KF128) über Platine
TOP_CLEAR = 1.0      # Luft über dem höchsten Bauteil
R_OUT = 3.0          # Eckenradius außen

BOSS_D = 7.0         # Bolzen-/Säulen-Durchmesser (Sperrfläche Ø 7)
SCREW_CLEAR = 3.4    # Durchgang M3
SCREW_PILOT = 2.5    # Vorbohrung M3 in der Deckelsäule
CSK_D = 6.6          # Senkung M3 (DIN 7991: Kopf 6,0)
PILOT_DEPTH = 14.0

HOLES = [(4.0, 50.0), (76.0, 50.0), (4.0, 4.0), (76.0, 6.5)]   # H1..H4

# Taster TS-1187A (Höhe Betätiger ~1,5 mm), Richtung der Federzunge
BTN_H = 1.5
BTN_GAP = 0.4        # Luft Stößel <-> Taster in Ruhelage
BUTTONS = [          # (Name, X, Y, Richtung zur Zungenwurzel)
    ("RESET", 12.0, 3.4, "+Y"),
    ("ON", 58.3, 3.4, "-X"),
    ("OFF", 68.3, 3.4, "+Y"),
]
TONGUE_W = 6.0
TONGUE_L = 12.0      # von Stößelmitte bis Wurzel
TONGUE_TIP = 3.0     # Überstand vor der Stößelmitte
SLOT = 0.6
PLUNGER_D = 3.5

LED = (63.3, 9.0)
LED_D = 2.5

USB_Y = 26.0
USB_ZC = 1.6         # Öffnungsmitte über Platinenoberseite
USB_W, USB_HT, USB_R = 12.4, 6.6, 3.2     # passt für übliche Stecker-Umspritzung
USB_RECESS = (15.0, 9.0, 0.8)             # Senkung außen (B, H, Tiefe)

# Kabelkerben: Körper der Klemmen + 0,3 je Seite
J4_Y = (27.00 - 0.3, 42.24 + 0.3)
J6_X = (60.46 - 0.3, 70.62 + 0.3)
CABLE_Z0 = 1.0       # Unterkante Öffnung über Platine
CABLE_OPEN_H = 7.0   # Höhe der Öffnung, darüber schließt die Deckelzunge
PLUG_CLEAR = 0.2

VENTS = [            # (x0, x1, y0, y1) Bereiche für Schlitze in X-Richtung
    (15.0, 28.0, 35.0, 52.0),   # U6 + L1
    (47.0, 58.0, 42.0, 50.0),   # Q2
]
VENT_W, VENT_PITCH = 1.5, 3.0

EARS = True          # Befestigungslaschen
EAR_POS = [("L", 44.0), ("R", 10.0)]      # Seite, Y-Mitte
EAR_W, EAR_L, EAR_T, EAR_HOLE, EAR_CSK = 10.0, 8.0, 3.0, 3.6, 7.0

ENGRAVE = True
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
ENGRAVE_DEPTH = 0.5

# ---------------------------------------------------------------- abgeleitet
Z_PCB = FLOOR + STANDOFF_H              # Platinenunterseite
Z_TOP = Z_PCB + PCB_T                   # Platinenoberseite
Z_LID = Z_TOP + COMP_H + TOP_CLEAR      # Deckelunterseite = Wannenrand
IX0, IY0 = -GAP, -GAP
IX1, IY1 = PCB_W + GAP, PCB_H + GAP
OX0, OY0 = IX0 - WALL, IY0 - WALL
OX1, OY1 = IX1 + WALL, IY1 + WALL


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rbox(x0, y0, z0, x1, y1, z1, r, axis="Z"):
    """Quader mit verrundeten Kanten parallel zu axis."""
    b = box(x0, y0, z0, x1, y1, z1)
    if r <= 0:
        return b
    idx = {"X": 0, "Y": 1, "Z": 2}[axis]
    edges = []
    for e in b.Edges:
        d = e.Vertexes[1].Point - e.Vertexes[0].Point
        comps = [abs(d.x), abs(d.y), abs(d.z)]
        if comps[idx] > 1e-6 and sum(comps) - comps[idx] < 1e-6:
            edges.append(e)
    return b.makeFillet(r, edges)


def cyl(x, y, z0, z1, d):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def cone(x, y, z0, z1, d0, d1):
    return Part.makeCone(d0 / 2, d1 / 2, z1 - z0, V(x, y, z0))


def fuse(shapes):
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.removeSplitter()


# ---------------------------------------------------------------- Wanne
def make_tub():
    outer = rbox(OX0, OY0, 0, OX1, OY1, Z_LID, R_OUT)
    inner = rbox(IX0, IY0, FLOOR, IX1, IY1, Z_LID + 1, max(R_OUT - WALL, 0.5))
    tub = outer.cut(inner)

    bosses = [cyl(x, y, FLOOR - 0.01, Z_PCB, BOSS_D) for x, y in HOLES]
    parts = [tub] + bosses

    if EARS:
        for side, yc in EAR_POS:
            if side == "L":
                ear = rbox(OX0 - EAR_L, yc - EAR_W / 2, 0, OX0 + R_OUT, yc + EAR_W / 2, EAR_T, EAR_W / 2 - 0.01)
            else:
                ear = rbox(OX1 - R_OUT, yc - EAR_W / 2, 0, OX1 + EAR_L, yc + EAR_W / 2, EAR_T, EAR_W / 2 - 0.01)
            parts.append(ear)
    tub = fuse(parts)

    cuts = []
    # Schraubenlöcher + Senkung von unten
    for x, y in HOLES:
        cuts.append(cyl(x, y, -1, Z_PCB + 1, SCREW_CLEAR))
        h = (CSK_D - SCREW_CLEAR) / 2  # 90°-Senkung
        cuts.append(cone(x, y, -0.01, h, CSK_D, SCREW_CLEAR))
    # Laschenlöcher, Senkung oben
    if EARS:
        for side, yc in EAR_POS:
            xc = OX0 - EAR_L / 2 if side == "L" else OX1 + EAR_L / 2
            cuts.append(cyl(xc, yc, -1, EAR_T + 1, EAR_HOLE))
            h = (EAR_CSK - EAR_HOLE) / 2
            cuts.append(cone(xc, yc, EAR_T - h, EAR_T + 0.01, EAR_HOLE, EAR_CSK))
    # USB-C
    zc = Z_TOP + USB_ZC
    cuts.append(rbox(OX0 - 1, USB_Y - USB_W / 2, zc - USB_HT / 2, IX0 + 0.01, USB_Y + USB_W / 2,
                     zc + USB_HT / 2, USB_R - 0.01, axis="X"))
    rw, rh, rd = USB_RECESS
    cuts.append(rbox(OX0 - 1, USB_Y - rw / 2, zc - rh / 2, OX0 + rd, USB_Y + rw / 2, zc + rh / 2, 1.5, axis="X"))
    # Kabelkerben J4 (rechts) und J6 (oben), nach oben offen
    z0 = Z_TOP + CABLE_Z0
    cuts.append(box(PCB_W, J4_Y[0], z0, OX1 + 1, J4_Y[1], Z_LID + 1))
    cuts.append(box(J6_X[0], PCB_H, z0, J6_X[1], OY1 + 1, Z_LID + 1))
    # Kanten der Kerben unten etwas verrunden wäre nett, ist aber nicht nötig
    for c in cuts:
        tub = tub.cut(c)
    return tub.removeSplitter()


# ---------------------------------------------------------------- Deckel
def tongue_boxes(x, y, d):
    """Liefert (Zunge, U-Schlitz-Hüllbox) in XY."""
    w2 = TONGUE_W / 2
    if d == "+Y":
        t = (x - w2, y - TONGUE_TIP, x + w2, y + TONGUE_L)
        u = (t[0] - SLOT, t[1] - SLOT, t[2] + SLOT, t[3])
    elif d == "-Y":
        t = (x - w2, y - TONGUE_L, x + w2, y + TONGUE_TIP)
        u = (t[0] - SLOT, t[1], t[2] + SLOT, t[3] + SLOT)
    elif d == "+X":
        t = (x - TONGUE_TIP, y - w2, x + TONGUE_L, y + w2)
        u = (t[0] - SLOT, t[1] - SLOT, t[2], t[3] + SLOT)
    else:  # -X
        t = (x - TONGUE_L, y - w2, x + TONGUE_TIP, y + w2)
        u = (t[0], t[1] - SLOT, t[2] + SLOT, t[3] + SLOT)
    return t, u


def make_lid():
    z0, z1 = Z_LID, Z_LID + LID_T
    lid = rbox(OX0, OY0, z0, OX1, OY1, z1, R_OUT)

    adds = []
    # Säulen auf die Platine
    for x, y in HOLES:
        adds.append(cyl(x, y, Z_TOP, z0 + 0.01, BOSS_D))
    # Zungen, die die Kabelkerben oben verschließen
    zp = Z_TOP + CABLE_Z0 + CABLE_OPEN_H
    adds.append(box(IX1, J4_Y[0] + PLUG_CLEAR, zp, OX1, J4_Y[1] - PLUG_CLEAR, z0 + 0.01))
    adds.append(box(J6_X[0] + PLUG_CLEAR, IY1, zp, J6_X[1] - PLUG_CLEAR, OY1, z0 + 0.01))
    # Stößel
    zs = Z_TOP + BTN_H + BTN_GAP
    for _, x, y, _d in BUTTONS:
        adds.append(cyl(x, y, zs, z0 + 0.01, PLUNGER_D))
    lid = fuse([lid] + adds)

    cuts = []
    for x, y in HOLES:
        cuts.append(cyl(x, y, Z_TOP - 1, Z_TOP + PILOT_DEPTH, SCREW_PILOT))
    for _, x, y, d in BUTTONS:
        t, u = tongue_boxes(x, y, d)
        slot = box(u[0], u[1], z0 - 0.01, u[2], u[3], z1 + 0.01).cut(
            box(t[0], t[1], z0 - 1, t[2], t[3], z1 + 1))
        cuts.append(slot)
    cuts.append(cyl(LED[0], LED[1], z0 - 1, z1 + 1, LED_D))
    for x0, x1, y0, y1 in VENTS:
        y = y0
        while y + VENT_W <= y1 + 1e-6:
            cuts.append(rbox(x0, y, z0 - 1, x1, y + VENT_W, z1 + 1, VENT_W / 2 - 0.01))
            y += VENT_PITCH
    for c in cuts:
        lid = lid.cut(c)

    if ENGRAVE and os.path.exists(FONT):
        labels = [("RESET", 12.0, 17.0, 3.0)]
        for name, x, y, d in BUTTONS[1:]:
            if name == "ON":
                labels.append(("ON", 51.0, 8.6, 3.0))
            else:
                labels.append((name, x, 17.0, 3.0))
        labels.append(("SK6812 LED Controller", 40.0, 25.0, 4.0))
        for text, x, y, size in labels:
            try:
                wires = Part.makeWireString(text, FONT, size, 0.0)
            except Exception as ex:  # Font-Problem -> ohne Gravur weiter
                print("Gravur übersprungen:", ex)
                break
            faces = []
            for ch in wires:
                if not ch:
                    continue
                f = Part.Face(ch, "Part::FaceMakerBullseye")
                faces.append(f)
            if not faces:
                continue
            txt = faces[0].fuse(faces[1:]) if len(faces) > 1 else faces[0]
            bb = txt.BoundBox
            txt.translate(V(x - (bb.XMin + bb.XMax) / 2, y - (bb.YMin + bb.YMax) / 2, z1 - ENGRAVE_DEPTH))
            lid = lid.cut(txt.extrude(V(0, 0, ENGRAVE_DEPTH + 0.1)))
    return lid.removeSplitter()


def export_stl(shape, path):
    import MeshPart
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.02, AngularDeflection=0.2, Relative=False)
    m.write(path)


def main():
    tub = make_tub()
    lid = make_lid()
    for n, s in (("Wanne", tub), ("Deckel", lid)):
        print(n, "gültig:", s.isValid(), "Volumen %.1f cm³" % (s.Volume / 1000),
              "BB %.1f x %.1f x %.1f" % (s.BoundBox.XLength, s.BoundBox.YLength, s.BoundBox.ZLength))

    doc = App.newDocument("Gehaeuse")
    o1 = doc.addObject("Part::Feature", "Wanne"); o1.Shape = tub
    o2 = doc.addObject("Part::Feature", "Deckel"); o2.Shape = lid

    board = os.path.join(HERE, "platine.step")
    if os.path.exists(board):
        pcb = Part.read(board)
        bb = pcb.BoundBox
        # KiCad-Export mit --drill-origin: Platinenunterseite bei z = 0
        pcb.translate(V(0, 0, Z_PCB - 0.0))
        o3 = doc.addObject("Part::Feature", "Platine"); o3.Shape = pcb
        # Kollisionsprüfung (Platine/Bauteile gegen Gehäuse)
        for n, s in (("Wanne", tub), ("Deckel", lid)):
            hits = []
            for i, sol in enumerate(pcb.Solids):
                c = sol.common(s)
                if c.Volume > 0.01:
                    b = sol.BoundBox
                    hits.append("solid %d (%.1f..%.1f, %.1f..%.1f, %.1f..%.1f) %.2f mm³" % (
                        i, b.XMin, b.XMax, b.YMin, b.YMax, b.ZMin, b.ZMax, c.Volume))
            print("Kollisionen", n, ":", len(hits))
            for h in hits:
                print("   ", h)
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "gehaeuse.FCStd"))

    tub.exportStep(os.path.join(OUT, "gehaeuse-wanne.step"))
    lid.exportStep(os.path.join(OUT, "gehaeuse-deckel.step"))
    export_stl(tub, os.path.join(OUT, "gehaeuse-wanne.stl"))
    # Deckel zum Drucken umdrehen (Oberseite aufs Bett)
    lp = lid.copy()
    lp.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    lp.translate(V(0, 0, -lp.BoundBox.ZMin))
    export_stl(lp, os.path.join(OUT, "gehaeuse-deckel.stl"))
    print("Z: Platine unten %.1f, oben %.1f, Deckel %.1f..%.1f" % (Z_PCB, Z_TOP, Z_LID, Z_LID + LID_T))


main()
