# v0.5: Power net class for Freerouting, drop full-board F.Cu GND plane, B.Cu GND plane without the B.Cu power copies
import re,sys
f=sys.argv[1] if len(sys.argv)>1 else 'b.dsn'
s=open(f).read()
i=s.index('(class kicad_default'); j=s.index('(wiring')
blk=s[i:j]
power=['+3V3','+5V','/+5V_LED','/VBUS','"Net-(C12-Pad1)"']
for n in power: blk=blk.replace(' '+n+' ',' ',1) if (' '+n+' ') in blk else blk.replace(' '+n+'\n','\n',1)
pc='(class Power '+' '.join(power)+'\n      (circuit\n        (use_via "Via[0-1]_600:300_um")\n      )\n      (rule\n        (width 400)\n        (clearance 200)\n      )\n    )\n    '
blk=blk.replace('(clearance 200)','(clearance 220)')
s=s[:i]+pc.replace('(clearance 200)','(clearance 220)')+blk+s[j:]
s=re.sub(r'\(plane GND \(polygon F\.Cu 0\s+100300 -100300[^)]*\)\s*\)','',s,count=1)
pts=[(100300,-100300),(128700,-100300),(128700,-111300),(166000,-111300),(166000,-100300),(179700,-100300),(179700,-153700),(100300,-153700),(100300,-100300)]
s=re.sub(r'\(plane GND \(polygon B\.Cu 0\s+100300 -100300[^)]*\)\s*\)','(plane GND (polygon B.Cu 0 '+' '.join('%d %d'%p for p in pts)+'))',s,count=1)
# copy every remaining plane except GND_IN as keepout so that Freerouting does not cut through the copper areas
ko=[]
for m in re.finditer(r'\(plane (\S+) \(polygon ([FB])\.Cu 0\s+([-\d\s]+)\)\)',s):
    n,l,c=m.groups(); xy=c.split()
    if n=='GND' and (xy[:2]==['100600','-100600'] or xy[:2]==['100300','-100300']): continue
    ko.append('    (keepout "" (polygon %s.Cu 0 %s))\n'%(l,' '.join(xy)))
k=s.index('    (keepout')
s=s[:k]+''.join(ko)+s[k:]
print('keepouts',len(ko))
# GND is not routed by Freerouting: pours on both layers + stitching/fan-out vias (gndfix5.py) connect it
i=s.index('(network'); j=s.index('(net GND',i); k=s.index(')',s.index('(pins',j))
s=s[:s.index('(pins',j)]+'(pins J4-3'+s[k:]
open(f,'w').write(s)
s=s.replace('(clearance 200)','(clearance 220)')
open(f,'w').write(s)
print('dsnfix5 ok', s.count('(plane GND'))
