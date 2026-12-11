# v0.5: GND stitching vias wherever both GND pours overlap (dense grid), keeps distance to other vias
import pcbnew,math,os
B=os.environ['BOARD']
b=pcbnew.LoadBoard(B); F=pcbnew.FromMM; T=pcbnew.ToMM
g=b.FindNet('GND')
# remove Freerouting leftovers: unlocked vias that connect on one layer only, then unlocked track stubs with a free end
def endpoints_at(pt,net,layer,skip,tol):
    for t in b.GetTracks():
        if t.m_Uuid==skip.m_Uuid or t.GetNetCode()!=net: continue
        if t.GetClass()=='PCB_VIA':
            if (t.GetPosition()-pt).EuclideanNorm()<=t.GetWidth(layer)//2+tol: return True
        elif t.GetLayer()==layer and t.HitTest(pt,tol): return True
    for m in b.GetFootprints():
        for p in m.Pads():
            if p.GetNetCode()==net and p.IsOnLayer(layer) and p.HitTest(pt,tol): return True
    for z in b.Zones():
        if not z.GetIsRuleArea() and z.GetNetCode()==net and z.IsOnLayer(layer) and z.GetFilledPolysList(layer).Collide(pt,tol): return True
    return False
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
for it in range(4):
    rm=[]
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':
            r=t.GetWidth(pcbnew.F_Cu)//2
            if not (endpoints_at(t.GetPosition(),t.GetNetCode(),pcbnew.F_Cu,t,r) and endpoints_at(t.GetPosition(),t.GetNetCode(),pcbnew.B_Cu,t,r)): rm.append(t)
        else:
            r=t.GetWidth()//2
            if not (endpoints_at(t.GetStart(),t.GetNetCode(),t.GetLayer(),t,r) and endpoints_at(t.GetEnd(),t.GetNetCode(),t.GetLayer(),t,r)): rm.append(t)
    b.BuildConnectivity(); conn=b.GetConnectivity()
    for t in b.GetTracks():
        if t.GetClass()=='PCB_TRACK' and conn.TestTrackEndpointDangling(t,False) and all(t.m_Uuid!=u.m_Uuid for u in rm): rm.append(t)
    for t in rm: b.Delete(t)
    if rm: pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    print('removed dangling',len(rm))
    if not rm: break
# islands are kept for this pass (vias go into them as well), removed at the very end
for z in b.Zones():
    if not z.GetIsRuleArea(): z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
gz=[z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetCode()==g.GetNetCode()]
fp=[z.GetFilledPolysList(pcbnew.F_Cu) for z in gz if z.IsOnLayer(pcbnew.F_Cu)]
bp=[z.GetFilledPolysList(pcbnew.B_Cu) for z in gz if z.IsOnLayer(pcbnew.B_Cu)]
keep=[z for z in b.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowVias()]
def inany(polys,x,y): return any(p.Contains(pcbnew.VECTOR2I(F(x),F(y))) for p in polys)
SMD=[p for m in b.GetFootprints() for p in m.Pads() if p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD and p.IsOnLayer(pcbnew.F_Cu)]
def ok(x,y,r=0.36):
    c=pcbnew.SHAPE_CIRCLE(pcbnew.VECTOR2I(F(x),F(y)),F(0.3))
    if any(p.GetEffectiveShape(pcbnew.F_Cu).Collide(c,F(0.05)) for p in SMD): return False   # no via-in-pad
    pts=[(x,y)]+[(x+r*math.cos(a),y+r*math.sin(a)) for a in [i*math.pi/4 for i in range(8)]]
    if any(k.Outline().Collide(pcbnew.VECTOR2I(F(x),F(y)),F(0.35)) for k in keep): return False
    return all(inany(fp,px,py) and inany(bp,px,py) for px,py in pts)
vias=[(T(t.GetPosition().x),T(t.GetPosition().y)) for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
pads=[(T(p.GetPosition().x),T(p.GetPosition().y)) for m in b.GetFootprints() for p in m.Pads() if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH or p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH]
n=0; y=101.0
while y<153.5:
    x=101.0
    while x<179.5:
        if ok(x,y) and all(math.hypot(x-a,y-c)>2.4 for a,c in vias) and all(math.hypot(x-a,y-c)>1.6 for a,c in pads):
            v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(F(x),F(y))); v.SetDrill(F(0.3)); v.SetWidth(F(0.6)); v.SetNet(g); b.Add(v); vias.append((x,y)); n+=1
        x+=0.8
    y+=0.8
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
# every GND pour piece >= 4 mm2 (incl. islands enclosed by tracks) gets >= 2 vias/THT pads, grid like above
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
m2=0
fp=[q.GetFilledPolysList(pcbnew.F_Cu) for q in gz if q.IsOnLayer(pcbnew.F_Cu)]; bp=[q.GetFilledPolysList(pcbnew.B_Cu) for q in gz if q.IsOnLayer(pcbnew.B_Cu)]
for z in gz:
    L=pcbnew.F_Cu if z.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
    fl=z.GetFilledPolysList(L)
    for i in range(fl.OutlineCount()):
        o=fl.Outline(i); bb=o.BBox()
        if o.Area()/1e12<4.0: continue
        have=sum(o.PointInside(pcbnew.VECTOR2I(F(a),F(c))) for a,c in vias+pads)
        for step,dmin in ((0.4,2.4),(0.2,1.2),(0.1,0.9)):
            yy=T(bb.GetTop())+0.2
            while yy<T(bb.GetBottom()) and have<2:
                xx=T(bb.GetLeft())+0.2
                while xx<T(bb.GetRight()) and have<2:
                    if o.PointInside(pcbnew.VECTOR2I(F(xx),F(yy))) and ok(xx,yy,0.32) and all(math.hypot(xx-a,yy-c)>dmin for a,c in vias) and all(math.hypot(xx-a,yy-c)>1.0 for a,c in pads):
                        v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I(F(xx),F(yy))); v.SetDrill(F(0.3)); v.SetWidth(F(0.6)); v.SetNet(g); b.Add(v); vias.append((xx,yy)); m2+=1; have+=1
                    xx+=step
                yy+=step
            if have>=2: break
for z in b.Zones():
    if not z.GetIsRuleArea(): z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
# vias that only joined two islands (e.g. corner pieces beside the mounting holes) lost their copper: remove them
for it in range(3):
    dead=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetCode()==g.GetNetCode() and not t.IsLocked()
          and not all(any(z.GetFilledPolysList(L).Contains(t.GetPosition()) for z in gz if z.IsOnLayer(L)) for L in (pcbnew.F_Cu,pcbnew.B_Cu))
          and not any(p.GetNetCode()==g.GetNetCode() and p.HitTest(t.GetPosition()) for m in b.GetFootprints() for p in m.Pads())]
    for t in dead: b.Delete(t)
    if not dead: break
    n-=len(dead); b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(B,b); print('stitch vias',n,'island vias',m2)
