#!/bin/bash
# v0.5 layout pipeline: netlist -> placement -> power zones -> GND pours -> Freerouting -> stitching -> DRC
set -e
HERE=$(cd "$(dirname "$0")" && pwd); HW=$(cd "$HERE/.." && pwd)
WORK=${WORK:-${TMPDIR:-/tmp}/sk6812-pcb5}; mkdir -p "$WORK"; cd "$WORK"
P=${KICAD_PYTHON:-/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3}
K=${KICAD_CLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
JAVA=${JAVA:-java}; FR=${FREEROUTING_JAR:?set FREEROUTING_JAR to the path of freerouting.jar}
export BOARD=$HW/sk6812-led-controller.kicad_pcb NETFILE=$WORK/board.net PYTHONPATH=$HERE
F="assert|swig|^True|^saved"
PRO=$HW/sk6812-led-controller.kicad_pro; PRL=$HW/sk6812-led-controller.kicad_prl
[ -f pro.orig ] || cp "$PRO" pro.orig; [ -f prl.orig ] || [ ! -f "$PRL" ] || cp "$PRL" prl.orig
$K sch export netlist -o "$NETFILE" "$HW/sk6812-led-controller.kicad_sch" >/dev/null
( $P "$HERE/place.py" "$HERE/pos5.json" && $P "$HERE/post5.py" && $P "$HERE/zones5.py" && $P "$HERE/fill.py" ) 2>&1 | grep -vE "$F" || true
python3 "$HERE/dsnfix5.py" b.dsn; cp "$BOARD" base.kicad_pcb
python3 "$HERE/fixpro5.py" "$HW/sk6812-led-controller.kicad_pro"
set +e
for mp in ${PASSES:-100 100 150 150 200 200}; do   # Freerouting is not deterministic: retry until clean
  cp base.kicad_pcb "$BOARD"; rm -f b.ses
  $JAVA -jar $FR -de b.dsn -do b.ses -mp $mp --gui.enabled=false > fr.log 2>&1
  $P "$HERE/route.py" import b.ses 2>&1 | grep -vE "$F"
  # second Freerouting run on the routed board: only the remaining connections
  $P "$HERE/route.py" export b2.dsn 2>&1 | grep -vE "$F"; python3 "$HERE/dsnfix5.py" b2.dsn >/dev/null
  rm -f b2.ses; $JAVA -jar $FR -de b2.dsn -do b2.ses -mp $mp --gui.enabled=false > fr2.log 2>&1
  [ -s b2.ses ] && $P "$HERE/route.py" import b2.ses 2>&1 | grep -vE "$F"
  $P "$HERE/post5.py" post 2>&1 | grep -vE "$F|^ok"
  $P "$HERE/stitch5.py" 2>&1 | grep -vE "$F|islands"
  for i in 1 2; do $P "$HERE/gndfix5.py" 2>&1 | grep -vE "$F"; done
  $K pcb drc --severity-all --schematic-parity -o drc.rpt "$BOARD" >/dev/null
  u=$(grep -o "Found [0-9]* unconnected" drc.rpt | grep -o "[0-9]*"); e=$(grep -cE "^\[(footprint_symbol|missing_footprint|extra_footprint|net_conflict|clearance|shorting_items|track_width|copper_edge_clearance|courtyards_overlap|hole_clearance|starved_thermal|via_dangling|track_dangling)" drc.rpt)
  echo "mp=$mp unconnected=$u errors=$e"
  [ "$u" = 0 ] && [ "$e" = 0 ] && break
done
# restore schematic/ERC part of the project file (SaveBoard drops it), keep board rules + net classes
python3 "$HERE/fixpro5.py" "$PRO" pro.orig; [ ! -f prl.orig ] || cp prl.orig "$PRL"
$K pcb drc --severity-all --schematic-parity -o drc.rpt "$BOARD" >/dev/null
grep -E "^(\[|Found)" drc.rpt | sort | uniq -c | sort -rn
