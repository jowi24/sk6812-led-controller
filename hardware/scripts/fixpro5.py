# v0.5: project rules / net classes. pcbnew.SaveBoard() rewrites the .kicad_pro without the schematic/ERC
# sections, so with a second argument the original file is restored and only board rules + net classes are taken over.
import json,copy,sys
p=sys.argv[1]; d=json.load(open(p))
if len(sys.argv)>2:
    o=json.load(open(sys.argv[2]))
    pat=o['net_settings'].get('netclass_patterns'); o['board']['design_settings']=d['board']['design_settings']; o['net_settings']=d['net_settings']; o['net_settings']['netclass_patterns']=pat; d=o
r=d['board']['design_settings']['rules']; r['min_track_width']=0.15; r['min_through_hole_diameter']=0.3; r['min_via_diameter']=0.5
r['min_text_height']=0.8
# U1/U6 use the project footprints sk6812:*_NoThermalVias (EP vias 0.3/0.6 are board vias) -> library check stays at the KiCad default
d['board']['design_settings'].setdefault('rule_severities',{})['lib_footprint_mismatch']='warning'
ns=d['net_settings']; dflt=[c for c in ns['classes'] if c['name']=='Default'][0]; dflt['track_width']=0.2
if not any(c['name']=='Power' for c in ns['classes']):
    pw=copy.deepcopy(dflt); pw.update(name='Power',track_width=0.6,clearance=0.2,via_diameter=0.8,via_drill=0.4,priority=0); ns['classes'].append(pw)
for c in ns['classes']:
    if c['name']=='Power': c.update(track_width=0.6,via_diameter=0.8,via_drill=0.4)
if len(sys.argv)<=2: ns['netclass_patterns']=[{"netclass":"Power","pattern":n} for n in ['+5V','+3V3','/+5V_LED','/VBUS','Net-(C12-Pad1)']]
open(p,'w').write(json.dumps(d,indent=2)+'\n')
