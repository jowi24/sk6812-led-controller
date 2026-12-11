# v0.5: connect GND pads that the pours did not reach (GND is not routed by Freerouting) with a short stub + via
import pcbnew,os,re,sys,math
B=os.environ['BOARD']
b=pcbnew.LoadBoard(B); F=pcbnew.FromMM; T=pcbnew.ToMM
gnd=b.FindNet('GND')
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.BuildConnectivity(); conn=b.GetConnectivity()
ref=[p for m in b.GetFootprints() if m.GetReference()=='J4' for p in m.Pads() if p.GetNumber()=='3'][0]
main=set(str(i.m_Uuid.AsString()) for i in conn.GetConnectedItems(ref))
want=set()
for m in b.GetFootprints():
    for p in m.Pads():
        if p.GetNetCode()==gnd.GetNetCode() and p.m_Uuid.AsString()!=ref.m_Uuid.AsString() and str(p.m_Uuid.AsString()) not in main: want.add((m.GetReference(),p.GetNumber()))
print('isolated GND pads',sorted(want))
items=[]
for m in b.GetFootprints():
    for p in m.Pads(): items.append(p)
items+= [t for t in b.GetTracks()]
keep=[z for z in b.Zones() if z.GetIsRuleArea()]
bb=b.GetBoardEdgesBoundingBox()
def free(shape_item,ignore):
    if shape_item.GetClass()=='PCB_VIA' and any(p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD and p.IsOnLayer(pcbnew.F_Cu) and shape_item.GetEffectiveShape(pcbnew.F_Cu).Collide(p.GetEffectiveShape(pcbnew.F_Cu),F(0.05)) for p in items if p.GetClass()=='PAD'): return False
    for it in items:
        if it is ignore or it.GetNetCode()==gnd.GetNetCode(): continue
        for L in (pcbnew.F_Cu,pcbnew.B_Cu):
            if not (it.IsOnLayer(L) and shape_item.IsOnLayer(L)): continue
            if shape_item.GetEffectiveShape(L).Collide(it.GetEffectiveShape(L),F(0.22)): return False
    pos=shape_item.GetPosition() if shape_item.GetClass()=='PCB_VIA' else shape_item.GetEnd()
    for z in keep:
        if (z.GetDoNotAllowVias() or z.GetDoNotAllowTracks()) and z.Outline().Collide(pos,F(0.4)): return False
        if shape_item.GetClass()=='PCB_VIA' and z.GetDoNotAllowVias() and z.Outline().Collide(shape_item.GetPosition(),F(0.35)): return False
    return True
bzs=[z for z in b.Zones() if z.GetZoneName()=='GND_B']
bfl=bzs[0].GetFilledPolysList(pcbnew.B_Cu)
big=[bfl.Outline(i) for i in range(bfl.OutlineCount()) if bfl.Outline(i).Area()>F(100)*F(100)]
def inmain(x,y):
    p=pcbnew.VECTOR2I(int(x),int(y))
    for o in big:
        if o.PointInside(p) and all(bfl.Contains(pcbnew.VECTOR2I(int(x+F(0.35)*math.cos(a)),int(y+F(0.35)*math.sin(a)))) for a in [k*math.pi/4 for k in range(8)]):
            for i in range(bfl.OutlineCount()):
                if bfl.Outline(i) is o: pass
            return True
    return False
n=0
for m in b.GetFootprints():
    for p in m.Pads():
        if (m.GetReference(),p.GetNumber())!=(None,None) and (m.GetReference(),p.GetNumber()) in want:
            c=p.GetPosition(); done=False
            for r in [0.9,1.2,1.5,1.9,2.4,3.0,3.6]:
                for k in range(16):
                    a=k*math.pi/8; x=c.x+F(r*math.cos(a)); y=c.y+F(r*math.sin(a))
                    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(int(x),int(y))); v.SetDrill(F(0.3)); v.SetWidth(F(0.6)); v.SetNet(gnd)
                    t=pcbnew.PCB_TRACK(b); t.SetStart(c); t.SetEnd(pcbnew.VECTOR2I(int(x),int(y))); t.SetWidth(F(0.3)); t.SetLayer(pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu); t.SetNet(gnd)
                    if inmain(x,y) and free(v,p) and free(t,p):
                        b.Add(v); b.Add(t); items.extend([v,t]); n+=1; done=True; break
                if done: break
            if not done: print('no via for',m.GetReference(),p.GetNumber())
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(B,b); print('gnd vias',n)
