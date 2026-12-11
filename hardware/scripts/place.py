import pcbnew,net,sys,json,os
B=os.environ.get('BOARD',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sk6812-led-controller.kicad_pcb'))
NETFILE=os.environ['NETFILE']
import re
TS=dict(re.findall(r'\(comp\s+\(ref "([^"]+)"\).*?\(tstamps "([^"]+)"\)',open(NETFILE).read(),re.S))
comps,nets=net.parse(NETFILE)
POS=json.load(open(sys.argv[1]))
W,H=POS.pop('_size')
FP='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
LOCAL=os.path.join(os.path.dirname(os.path.abspath(B)),'sk6812.pretty')   # project library (fp-lib-table: ${KIPRJMOD}/sk6812.pretty)
b=pcbnew.BOARD()
ds=b.GetDesignSettings()
ds.SetCopperLayerCount(2)
netobj={}
for n in nets:
    ni=pcbnew.NETINFO_ITEM(b,n); b.Add(ni); netobj[n]=ni
padnet={}
for n,pins in nets.items():
    for r,p in pins: padnet[(r,p)]=n
X0,Y0=100,100
for ref,(val,fp) in comps.items():
    if ref.startswith('#'): continue
    lib,name=fp.split(':')
    m=pcbnew.FootprintLoad((LOCAL if lib=='sk6812' else FP+lib+'.pretty'),name)
    m.SetReference(ref); m.SetValue(val); m.SetFPID(pcbnew.LIB_ID(lib,name)); m.SetPath(pcbnew.KIID_PATH('/'+TS[ref]))
    b.Add(m)
    x,y,r=POS.get(ref,[X0+W+20,Y0,0])[:3]
    side=POS.get(ref,[0,0,0,'F'])[3] if len(POS.get(ref,[]))>3 else 'F'
    m.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
    if side=='B': m.Flip(m.GetPosition(),False)
    m.SetOrientationDegrees(r)
    for p in m.Pads():
        n=padnet.get((ref,p.GetNumber()))
        if n: p.SetNet(netobj[n])
        # thermal/EP pads of U1 numbered 19 already; unnamed pads stay unconnected
# outline
def seg(a,c):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1]))); s.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(c[0]),pcbnew.FromMM(c[1]))); s.SetWidth(pcbnew.FromMM(0.1)); b.Add(s)
pts=[(X0,Y0),(X0+W,Y0),(X0+W,Y0+H),(X0,Y0+H),(X0,Y0)]
for a,c in zip(pts,pts[1:]): seg(a,c)
pcbnew.SaveBoard(B,b)
print('saved')
