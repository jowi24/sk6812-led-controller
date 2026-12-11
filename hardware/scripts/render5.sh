#!/bin/bash
# render F and B side of the board as PNG: render5.sh <board> <outdir(absolute)>
K=${KICAD_CLI:-kicad-cli}
B=$1; O=$2; mkdir -p "$O"; rm -f "$O/top.png" "$O/bottom.png"
$K pcb export svg --mode-single --fit-page-to-board --exclude-drawing-sheet -l F.Cu,F.Silkscreen,Edge.Cuts -o "$O/top.svg" "$B" >/dev/null
$K pcb export svg --mode-single --fit-page-to-board --exclude-drawing-sheet -m -l B.Cu,B.Silkscreen,Edge.Cuts -o "$O/bottom.svg" "$B" >/dev/null
for s in top bottom; do inkscape "$O/$s.svg" --export-type=png --export-dpi=300 --export-background=white --export-filename="$O/$s.png" >/dev/null 2>&1; done
for s in top bottom; do for i in 1 2 3 4 5 6 7 8 9 10; do [ -s "$O/$s.png" ] && break; sleep 1; done; done
rm -f "$O/top.svg" "$O/bottom.svg"
