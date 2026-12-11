#!/bin/bash
# v0.5 fabrication outputs: Gerber, Excellon + map, KiCad POS, CPL (Designator/Mid X/Mid Y/Layer/Rotation). fab5.sh [board]
set -e
HERE=$(cd "$(dirname "$0")" && pwd); HW=$(cd "$HERE/.." && pwd)
K=${KICAD_CLI:-kicad-cli}; B=${1:-$HW/sk6812-led-controller.kicad_pcb}; O=$HW/fab; G=$O/gerber
rm -rf "$G"; mkdir -p "$G"
$K pcb export gerbers -l F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask --use-drill-file-origin -o "$G/" "$B" >/dev/null
$K pcb export drill --format excellon --excellon-separate-th --drill-origin plot --generate-map --map-format gerberx2 --excellon-units mm -o "$G/" "$B" >/dev/null
$K pcb export pos --format csv --units mm --side both --use-drill-file-origin --exclude-dnp -o "$O/sk6812-led-controller-pos.csv" "$B" >/dev/null
python3 - "$O" <<'PY'
import csv,sys
o=sys.argv[1]; r=list(csv.DictReader(open(o+'/sk6812-led-controller-pos.csv')))
with open(o+'/sk6812-led-controller-cpl.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Designator','Mid X','Mid Y','Layer','Rotation'])
    for x in r: w.writerow([x['Ref'],'%.6fmm'%float(x['PosX']),'%.6fmm'%float(x['PosY']),'Top' if x['Side']=='top' else 'Bottom','%g'%float(x['Rot'])])
PY
ls "$G" | wc -l
