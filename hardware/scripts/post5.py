# v0.5: power zones, fixed power tracks/vias, edge keepouts, silkscreen, origin
import pcbnew,os,math,sys
PHASE=sys.argv[1] if len(sys.argv)>1 else 'pre'   # pre: before Freerouting, post: copper inside the (keepout) zones after import
B=os.environ.get('BOARD',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sk6812-led-controller.kicad_pcb'))
b=pcbnew.LoadBoard(B); F=pcbnew.FromMM; T=pcbnew.ToMM
SW='Net-(C12-Pad1)'
def net(n):
    x=b.FindNet(n); assert x is not None,n; return x
def P(x,y): return pcbnew.VECTOR2I(F(x),F(y))
def TL(pts,n,w,layer=pcbnew.F_Cu):
    for a,c in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetWidth(F(w)); t.SetLayer(layer); t.SetNet(net(n)); t.SetLocked(True); b.Add(t)
def V(x,y,n,d=0.6,dr=0.3):
    v=pcbnew.PCB_VIA(b); v.SetPosition(P(x,y)); v.SetDrill(F(dr)); v.SetWidth(F(d)); v.SetNet(net(n)); v.SetLocked(True); b.Add(v); return v
def Z(n,pts,prio=2,layer=pcbnew.F_Cu,name=''):
    z=pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(net(n)); z.SetLocalClearance(F(0.3)); z.SetMinThickness(F(0.25)); z.SetAssignedPriority(prio)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    if name: z.SetZoneName(name)
    o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(F(x),F(y))
    b.Add(z); return pts
FC,BC=pcbnew.F_Cu,pcbnew.B_Cu
FC,BC=pcbnew.F_Cu,pcbnew.B_Cu
PV=[(106.2,110.6),(111.8,110.6),(111.8,115.25),(118.3,115.25),(118.3,117.05),(117.7,117.05),(117.7,126.6),(114.4,126.6),(114.4,126.0),(109.2,126.0),(109.2,122.3),(106.2,122.3)]
P5=[(124.2,100.6),(144.4,100.6),(144.4,102.3),(142.4,102.3),(142.4,104.9),(146.8,104.9),(146.8,106.6),(150.0,106.6),(150.0,116.8),(144.9,116.8),(144.9,111.4),(124.2,111.4)]   # wide +5V up to and below the Q2 source
PL=[(148.6,100.6),(165.9,100.6),(165.9,108.2),(179.4,108.2),(179.4,117.4),(150.6,117.4),(150.6,102.8),(148.6,102.8)]
P5B1=[(129.0,100.6),(136.6,100.6),(136.6,108.4),(129.0,108.4)]; P5B2=[(140.0,100.6),(146.5,100.6),(146.5,104.6),(149.9,104.6),(149.9,116.8),(144.9,116.8),(144.9,108.4),(140.0,108.4)]   # B.Cu +5V continues under the Q2 source
PLB=[(150.6,100.6),(165.6,100.6),(165.6,111.0),(150.6,111.0)]
JX=-1.1   # J3 moved 1.1 mm to the left (USB-C front 0.4 mm over the board edge); its fixed copper below is shifted by JX
UY=0.4   # U1 moved down so that the antenna edge is flush with the board edge
if PHASE=='pre':
    Z('/VBUS',PV,name='VBUS')
    Z(SW,[(114.6,102.8),(119.2,102.8),(119.2,114.7),(114.6,114.7)],name='SW')
    Z('+5V',P5,name='5V'); Z('/+5V_LED',PL,name='5V_LED')
    # GND sub-zones F.Cu (solid connection for hot loop / output caps)
    Z('GND',[(100.6,100.6),(114.3,100.6),(114.3,114.9),(112.4,114.9),(112.4,110.2),(105.8,110.2),(105.8,122.3),(100.6,122.3)],1,name='GND_IN')
    Z('GND',[(118.75,117.5),(121.0,117.5),(121.0,126.6),(118.75,126.6)],1,name='GND_HOTLOOP')
    # U6 HotRod: EP + GND pins 7/8 (and 18/13 via their stubs) as one solid F.Cu GND area that runs into GND_HOTLOOP
    Z('GND',[(118.75,115.2),(120.3,115.2),(120.3,116.75),(119.75,116.75),(119.75,117.7),(118.75,117.7)],3,name='GND_U6')
    [q for q in b.Zones() if q.GetZoneName()=='GND_U6'][0].SetLocalClearance(F(0.2))
    Z('GND',[(129.4,111.9),(144.4,111.9),(144.4,114.8),(129.4,114.8)],1,name='GND_OUTCAP')
    # B.Cu copies of the high-current paths
    Z('+5V',P5B1,2,BC,'5V_B1'); Z('+5V',P5B2,2,BC,'5V_B2'); Z('/+5V_LED',PLB,2,BC,'5V_LED_B')
    # ---- fixed copper outside the keepout areas (Freerouting sees it) ----
    TL([(107.34,124.75),(106.43,123.68)],'GND',0.4); TL([(107.34,131.25),(106.43,132.32)],'GND',0.4)   # J3 GND pins -> shell
    # VBUS bridge A4/B9 <-> A9/B4: vias beside the pads (tented, no via-in-pad), on B.Cu under the connector body, not under the USB pair
    V(108.8,125.55,'/VBUS'); V(108.8,130.45,'/VBUS'); TL([(107.34,125.55),(108.8,125.55)],'/VBUS',0.6); TL([(107.34,130.45),(108.8,130.45)],'/VBUS',0.6)
    TL([(108.8,125.55),(108.3,126.0),(106.2,126.0),(104.3,126.0),(104.3,130.15)],'/VBUS',0.5,BC)
    TL([(104.3,130.15),(108.3,130.15),(108.8,130.45)],'/VBUS',0.3,BC)   # 0.3 between NPTH peg and pair keepout (only the lower pin pair's share)
    # CC1 sits above the pair at J3: leave on F.Cu under the connector body and around the lower shield pin to D6
    TL([(108.8,130.45),(108.5,130.75),(108.5,135.78)],'/VBUS',0.4,BC); V(108.5,135.78,'/VBUS')   # VBUS -> R12 / TP1 (below the pair)
    TL([(108.5,135.78),(111.0,135.78)],'/VBUS',0.4); TL([(108.5,135.78),(108.5,139.6),(110.2,140.2)],'/VBUS',0.3)
    TL([(126.9,138.72),(126.0,139.3)],'GND',0.3); V(126.0,139.3,'GND')   # C19 GND (pair keepout blocks the automatic fan-out)
    TL([(110.3,134.3),(111.6,134.3)],'/CC1',0.2); V(111.6,134.3,'/CC1'); TL([(111.6,134.3),(114.6,137.3),(114.6,138.1)],'/CC1',0.2,BC); V(114.6,138.1,'/CC1'); TL([(114.6,138.1),(115.55,138.1)],'/CC1',0.2)   # D6 -> U5
    V(148.5,116.2,'+5V'); TL([(148.5,116.2),(148.5,119.4),(152.0,122.9)],'+5V',0.4,BC); V(152.0,122.9,'+5V'); TL([(152.0,122.9),(156.5,127.4),(164.225,127.4)],'+5V',0.4)   # +5V tap towards U3/C6 below the Q2 corridor (fixed: C6 pad 1)
    TL([(164.225,127.4),(165.628,125.997)],'+5V',0.4); V(165.838,125.997,'+5V'); TL([(165.628,125.997),(165.838,125.997)],'+5V',0.4)   # +5V C6 -> U3 pin 5
    TL([(165.838,125.997),(165.838,123.087),(165.15,122.399)],'+5V',0.4,BC); V(165.15,122.399,'+5V'); TL([(165.15,122.399),(165.487,122.399),(166.138,123.05)],'+5V',0.4)
    # +5V C6 -> U2/C2 (LDO input next to the buttons): fixed, B.Cu down the right side
    TL([(164.225,127.4),(164.225,128.6)],'+5V',0.4); V(164.225,128.6,'+5V'); TL([(164.225,128.6),(164.344,128.72),(164.344,143.043)],'+5V',0.4,BC); V(164.344,143.043,'+5V')
    TL([(164.344,143.043),(162.2,143.043),(160.1,145.143),(160.1,145.175),(157.8,145.175)],'+5V',0.4)
    TL([(157.8,145.175),(155.9,145.175)],'+5V',0.4); TL([(155.738,143.45),(156.75,143.45),(156.75,145.175)],'+5V',0.3)   # U2 VIN (1) + EN (3) around GND (2)
    TL([(106.9,126.75),(105,126.75),(105,134.3),(110.3,134.3),(110.95,133.65),(110.95,133.4)],'/CC1',0.2)
    # ---- USB D+/D- as a fixed pair on F.Cu (no vias): J3 -> U4 (pass-through) -> U1 ----
    DN,DP='/USB_DN','/USB_DP'
    TL([(106.9,127.25),(106.25,127.25),(106.25,128.25),(106.9,128.25)],DN,0.2)          # B7 <-> A7 around A6 (left)
    TL([(107.34,127.75),(108.55,127.75),(108.55,128.75),(107.34,128.75)],DP,0.2)        # A6 <-> B6 around A7 (right)
    TL([(107.34,127.25),(113.9,127.25),(114.1,127.45),(116.36,127.45)],DN,0.2)
    TL([(108.55,128.75),(110.2,128.75),(110.9,129.45),(111.3,129.45),(112.0,128.75),(112.3,128.75),(113.0,129.45),(113.4,129.45),(114.1,128.75),(114.4,128.75),(115.0,129.35),(116.36,129.35)],DP,0.2)   # length matching bumps
    TL([(118.64,127.45),(120.85,127.45),(120.85,130.646),(130.18,139.976),(130.45,139.0+UY),(131.25,139.0+UY)],DN,0.2)
    TL([(118.64,129.35),(120.35,129.35),(120.35,130.854),(129.82,140.324),(130.09,140.5+UY),(131.25,140.5+UY)],DP,0.2)
    TL([(116.36,127.45),(118.64,127.45)],DN,0.2); TL([(116.36,129.35),(118.64,129.35)],DP,0.2)   # pass-through under U4
    TL([(118.64,128.4),(119.65,128.4)],'GND',0.3); V(119.65,128.4,'GND')                 # U4 GND
    # U4 VBUS reference pin (+5V) lies between the pair by package pinout: one short perpendicular B.Cu crossing
    TL([(116.36,128.4),(115.3,128.4),(115.0,128.1)],'+5V',0.3); V(115.0,128.1,'+5V')   # via as close to D- as clearance allows
    # B.Cu keepout (tracks/vias) under the pair: continuous GND reference
    def KO(pts):
        k=pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowZoneFills(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
        k.SetLayer(BC); k.SetZoneName('USB_PAIR_GND'); o=k.Outline(); o.NewOutline()
        for x,y in pts: o.Append(F(x),F(y))
        b.Add(k)
    KO([(105.9,126.95),(114.6,126.95),(114.6,129.9),(107.9,129.9),(107.9,129.3),(105.9,129.3)]); KO([(115.4,127.1),(119.2,127.1),(119.2,129.75),(115.4,129.75)])
    KO([(120.1,127.1),(121.15,127.1),(121.15,130.0),(130.0,138.85),(130.0,141.1),(129.3,141.1),(120.1,131.9)])
    TL([(116.95,118.05),(116.95,113.7)],SW,0.5,BC)                                      # U6 pin 6 (SW) -> B.Cu -> SW zone
    TL([(115.8,114.625),(116.3,115.1),(118.06,115.1)],'Net-(U6-BST)',0.25)
    # U6 small-signal fan-out (FB short and away from SW/L1)
    TL([(119.5,114.56),(119.5,115.75)],'GND',0.2); TL([(120.94,116.0),(119.7,116.0)],'GND',0.2)     # GND18 / AGND13 -> EP
    TL([(119.95,114.56),(119.95,112.0),(121.775,112.0)],'Net-(U6-VCC)',0.25); TL([(121.9,112.475),(122.6,113.175)],'Net-(U6-VCC)',0.25)
    # U6 NC pins 10/16 are GND (TI: better thermal); pin 17 (VCC) / pin 9 (PGOOD) block a direct F.Cu link to 18 / 7-8 -> each gets its own GND via
    TL([(120.4,114.56),(120.4,113.7),(120.75,113.35)],'GND',0.2); V(120.75,113.35,'GND'); V(121.15,118.2,'GND')
    TL([(120.94,115.1),(122.6,115.1)],'Net-(U6-MODE)',0.2); TL([(122.6,115.225),(124.075,115.225)],'Net-(U6-MODE)',0.2)
    TL([(120.94,115.55),(121.6,115.55),(122.1,116.05),(123.175,116.05),(123.175,117.0)],'Net-(U6-FB)',0.2); TL([(123.175,117.0),(123.175,118.8)],'Net-(U6-FB)',0.2); TL([(123.175,118.8),(123.175,120.6)],'Net-(U6-FB)',0.2)
    TL([(124.825,118.8),(124.825,120.6)],'+5V',0.3)
    TL([(120.94,116.45),(121.6,116.45),(121.8,116.65),(121.8,121.9),(122.3,122.4),(122.775,122.4)],'Net-(D4-K)',0.2); TL([(122.775,122.4),(122.775,124.2)],'Net-(D4-K)',0.2); TL([(122.775,124.2),(122.55,124.6),(122.55,126.2)],'Net-(D4-K)',0.2)
    for (px,py),(vx,vy) in [((124.825,117.0),(125.9,117.0)),((125.725,115.225),(126.75,115.225)),((124.425,122.4),(125.5,122.4)),((125.85,126.2),(127.3,125.75)),((123.425,112.0),(123.425,110.9))]:
        TL([(px,py),(vx,vy)],'GND',0.3); V(vx,vy,'GND')
    TL([(121.3,119.85),(121.3,124.9),(121.75,125.35),(121.75,127.3),(129.6,127.3)],'/PGOOD',0.2); V(129.6,127.3,'/PGOOD')   # PGOOD above the USB pair
    V(117.5,126.0,'/VBUS'); TL([(117.5,126.0),(124.6,125.9),(125.4,125.1),(125.4,124.2)],'/VBUS',0.3,BC); V(125.4,124.2,'/VBUS'); TL([(124.425,124.2),(125.4,124.2)],'/VBUS',0.3)   # R16 high side
    V(148.46,112.6,'+5V'); V(127.8,112.2,'+5V')
    TL([(148.75,140.5+UY),(150.6,140.9),(151.0,140.5),(151.175,140.5)],'/PGOOD',0.25)
    for py,vy in ((131.4,131.75),(133.4,133.6)): TL([(113.05,py),(114.1,vy)],'GND',0.3); V(114.1,vy,'GND')    # D7/D6 GND
    TL([(127.8,112.2),(127.8,117.8),(126.8,118.8),(124.825,118.8)],'+5V',0.3)                       # +5V -> FB divider / C14
    TL([(127.8,112.2),(128.4,112.8),(128.4,126.75),(115.0,126.75),(115.0,128.1)],'+5V',0.4,BC)   # +5V -> U4
    V(111.9,141.3,'/VBUS'); TL([(110.8,140.2),(111.9,141.3)],'/VBUS',0.3); TL([(111.9,141.3),(122.6,141.3),(123.4,141.0)],'/VBUS',0.3,BC); V(123.4,141.0,'/VBUS'); TL([(123.4,139.825),(123.4,141.0)],'/VBUS',0.3)   # VBUS -> R22                                          # taps for the router
    # Q2 source: via group to the B.Cu +5V copy (14 x 0.3/0.6)
    for x,y in [(146.0,108.5),(146.0,109.5),(146.0,110.5),(147.0,107.5),(148.0,107.5),(149.0,107.5)]+[(x,y) for x in (146.0,147.0,148.0,149.0) for y in (111.8,112.8)]:
        if (x,y)!=(148.0,112.8): V(x,y,'+5V')
    # Q1-C leaves the Q2 gate pocket on B.Cu in the corridor between the +5V and +5V_LED copies
    TL([(145.43,103.4),(145.93,103.9),(147.06,103.9)],'Net-(Q1-C)',0.2); V(147.06,103.9,'Net-(Q1-C)')
    TL([(147.06,103.9),(150.3,103.9),(150.3,118.2)],'Net-(Q1-C)',0.2,BC); V(150.3,118.2,'Net-(Q1-C)')
    # no drills < 0.3 mm: replace the 0.2 mm thermal-via pads of U1 / U6 by 0.3/0.6 vias
    for r in ('U1','U6'):
        mm=[q for q in b.GetFootprints() if q.GetReference()==r][0]
        for p in list(mm.Pads()):
            if p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH and p.GetDrillSize().x<F(0.3): mm.Remove(p)
        ep=max([p for p in mm.Pads() if p.GetNetname()=='GND'],key=lambda p:p.GetSize().x*p.GetSize().y)
        ex,ey=T(ep.GetPosition().x),T(ep.GetPosition().y)
        if r=='U1':
            for dx in (-1,0,1):
                for dy in (-1,0,1): V(ex+dx,ey+dy,'GND')
        else:
            V(ex,ey,'GND')
    for x,y in [(101.5,118.6),(101.5,120.6),(103.45,121.9),(102.5,110.2),(104.2,110.2),(102.5,113.8),(104.2,113.8),(113.97,111.4)]: V(x,y,'GND')
    # high-current / plane GND pins: solid connection instead of thermal spokes (strip return current through J4/J6)
    for mm in b.GetFootprints():
        for p in mm.Pads():
            if (mm.GetReference(),p.GetNumber()) in {('J4','3'),('J6','2'),('C7','2'),('J5','4'),('J3','SH')}: p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    # GND fan-out: every GND SMD pad outside the GND sub-zones gets its own via to the bottom plane (GND itself is not autorouted)
    PGI=[(100.6,100.6),(114.3,100.6),(114.3,114.9),(112.4,114.9),(112.4,110.2),(105.8,110.2),(105.8,122.3),(100.6,122.3)]
    PGH=[(118.75,117.5),(121.0,117.5),(121.0,126.6),(118.75,126.6)]; PGO=[(129.4,111.9),(144.4,111.9),(144.4,114.8),(129.4,114.8)]
    PSW=[(114.6,102.8),(119.2,102.8),(119.2,114.7),(114.6,114.7)]
    ANT=[(125.5,147.4+UY),(154.5,147.4+UY),(154.5,154),(125.5,154)]
    def pin(poly,x,y):
        c=False
        for i in range(len(poly)):
            (x1,y1),(x2,y2)=poly[i],poly[(i+1)%len(poly)]
            if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
        return c
    allpads=[p for mm in b.GetFootprints() for p in mm.Pads()]
    gcode=net('GND').GetNetCode()
    smd=[q for q in allpads if q.GetAttribute()==pcbnew.PAD_ATTRIB_SMD]
    def free(item,ign):
        if item.GetClass()=='PCB_VIA' and any(item.GetEffectiveShape(FC).Collide(q.GetEffectiveShape(FC),F(0.05)) for q in smd if q.IsOnLayer(FC)): return False   # no via-in-pad
        for it in allpads+list(b.GetTracks()):
            if it.m_Uuid==ign.m_Uuid or it.GetNetCode()==gcode: continue
            for L in (FC,BC):
                if it.IsOnLayer(L) and item.IsOnLayer(L) and item.GetEffectiveShape(L).Collide(it.GetEffectiveShape(L),F(0.25)): return False
        return True
    def okpos(x,y):
        if not (101.0<x<179.0 and 101.0<y<153.0): return False
        if any(pin(pp,x,y) for pp in (PV,P5,PL,PSW,P5B1,P5B2,PLB,ANT)): return False
        if any(k.GetIsRuleArea() and k.GetDoNotAllowVias() and k.Outline().Collide(P(x,y),F(0.4)) for k in b.Zones()): return False
        return all(math.hypot(x-T(v.GetPosition().x),y-T(v.GetPosition().y))>0.7 for v in b.GetTracks() if v.GetClass()=='PCB_VIA')
    nf=0
    for mm in b.GetFootprints():
        for p in mm.Pads():
            if p.GetNetCode()!=gcode or p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD or not p.IsOnLayer(FC): continue
            px,py=T(p.GetPosition().x),T(p.GetPosition().y)
            if any(pin(pp,px,py) for pp in (PGI,PGH,PGO)) or mm.GetReference() in ('U6','U1','U4') and p.GetNumber()!='9': continue
            if False:
                for dy in (-0.6,0.6): V(px,py+dy,'GND')
                nf+=2; continue
            done=False
            for r in (0.9,1.2,1.5,1.9,2.4):
                for k in range(16):
                    a=k*math.pi/8; x=px+r*math.cos(a); y=py+r*math.sin(a)
                    if not okpos(x,y): continue
                    v=pcbnew.PCB_VIA(b); v.SetPosition(P(x,y)); v.SetDrill(F(0.3)); v.SetWidth(F(0.6)); v.SetNet(net('GND'))
                    t=pcbnew.PCB_TRACK(b); t.SetStart(p.GetPosition()); t.SetEnd(P(x,y)); t.SetWidth(F(0.3)); t.SetLayer(FC); t.SetNet(net('GND'))
                    if free(v,p) and free(t,p):
                        v.SetLocked(True); t.SetLocked(True); b.Add(v); b.Add(t); nf+=1; done=True; break
                if done: break
            if not done: print('no GND fan-out via for',mm.GetReference(),p.GetNumber())
    print('GND fan-out vias',nf)
else:
    # the USB pair is fixed copper: drop redundant router copies running on/next to it (no parallel stubs at the U4 crossing)
    def dseg(p,a,c):
        dx,dy=c.x-a.x,c.y-a.y; L=dx*dx+dy*dy; s=0 if L==0 else max(0,min(1,((p.x-a.x)*dx+(p.y-a.y)*dy)/L))
        return math.hypot(p.x-a.x-s*dx,p.y-a.y-s*dy)
    trk=[t for t in b.GetTracks() if t.GetNetname() in ('/USB_DP','/USB_DN') and t.GetClass()=='PCB_TRACK']
    red=[]
    for t in trk:
        if t.IsLocked(): continue
        lk=[k for k in trk if k.IsLocked() and k.GetNetCode()==t.GetNetCode()]
        m=pcbnew.VECTOR2I((t.GetStart().x+t.GetEnd().x)//2,(t.GetStart().y+t.GetEnd().y)//2)
        if all(min(dseg(q,k.GetStart(),k.GetEnd()) for k in lk)<=F(0.21) for q in (t.GetStart(),t.GetEnd(),m)): red.append(t)
    for t in red: b.Remove(t)
    print('redundant USB pair copies removed',len(red))
    def touches(q,t):   # endpoint q of t connected to other same-net copper
        for o in b.GetTracks():
            if o.m_Uuid!=t.m_Uuid and o.GetNetCode()==t.GetNetCode() and o.IsOnLayer(t.GetLayer()) and o.GetEffectiveShape(t.GetLayer()).Collide(q,F(0.01)): return True
        return any(p.GetNetCode()==t.GetNetCode() and p.IsOnLayer(t.GetLayer()) and p.GetEffectiveShape(t.GetLayer()).Collide(q,F(0.01)) for mm in b.GetFootprints() for p in mm.Pads())
    while True:
        dang=[t for t in b.GetTracks() if t.GetNetname() in ('/USB_DP','/USB_DN') and t.GetClass()=='PCB_TRACK' and not t.IsLocked() and not (touches(t.GetStart(),t) and touches(t.GetEnd(),t))]
        if not dang: break
        for t in dang: b.Remove(t)
    TL([(107.34,125.55),(113.9,125.55)],'/VBUS',0.6)
    TL([(118.6,117.44),(118.6,117.8),(116.95,118.05)],SW,0.25); V(116.95,118.05,SW); V(116.95,113.7,SW)
    TL([(119.95,117.44),(119.95,118.4),(120.4,118.85),(120.85,118.85),(121.3,119.3),(121.3,119.85)],'/PGOOD',0.2)   # tight around the pin-10 GND via: frees the GND below pins 7/8
    TL([(120.4,117.44),(120.4,117.95),(120.85,118.2),(121.15,118.2)],'GND',0.25)   # pin 10 -> GND via + GND_HOTLOOP
    TL([(148.46,110.28),(148.46,112.6)],'+5V',0.6); TL([(127.8,110.9),(127.8,112.2)],'+5V',0.5)
    # U4 +5V crossing: GND stitching on both sides (F.Cu GND below D+); added after routing, first free candidate per side
    for cands in ([(114.3,130.3),(114.0,130.6),(114.6,130.6),(113.7,130.3)],[(115.7,130.3),(116.0,130.6),(115.4,130.6),(116.3,130.3)]):
        for x,y in cands:
            v=pcbnew.PCB_VIA(b); v.SetPosition(P(x,y)); v.SetDrill(F(0.3)); v.SetWidth(F(0.6)); v.SetNet(net('GND'))
            ok=True
            for it in list(b.GetTracks())+[p for mm in b.GetFootprints() for p in mm.Pads()]:
                if it.GetNetname()=='GND' and it.GetClass()!='PCB_VIA': continue
                for Ly in (FC,BC):
                    if it.IsOnLayer(Ly) and it.GetEffectiveShape(Ly).Collide(v.GetEffectiveShape(Ly),F(0.21 if it.GetNetname()!='GND' else 0.0)): ok=False
                if it.GetClass()=='PCB_VIA' and (it.GetPosition()-v.GetPosition()).EuclideanNorm()<F(0.6+0.26): ok=False
            if ok: v.SetLocked(True); b.Add(v); break
    for vy in (116.1,117.7): TL([(113.975,116.9),(115.35,vy)],'GND',0.5); V(115.35,vy,'GND')     # C22 GND
    for x,y in [(119.32,118.3),(120.65,119.8),(120.65,120.7),(120.65,122.5),(120.65,124.1),(120.65,125.9),(120.65,121.6),(120.65,123.3),(120.65,125.0),(119.5,119.92),(119.5,123.275)]+[(x,114.1) for x in (131.0,132.7,134.4,136.1,137.8,139.4,141.0,142.7)]:
        V(x,y,'GND')
pads=[p for m in b.GetFootprints() for p in m.Pads()]
def inside(poly,x,y,m):
    n=len(poly); c=False
    for i in range(n):
        (x1,y1),(x2,y2)=poly[i],poly[(i+1)%n]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    if not c: return False
    for i in range(n):
        (x1,y1),(x2,y2)=poly[i],poly[(i+1)%n]
        dx,dy=x2-x1,y2-y1; t=max(0,min(1,((x-x1)*dx+(y-y1)*dy)/(dx*dx+dy*dy)))
        if math.hypot(x-x1-t*dx,y-y1-t*dy)<m: return False
    return True
def clear(x,y,r):
    for p in pads:
        bb=p.GetBoundingBox(); 
        if T(bb.GetLeft())-r<x<T(bb.GetRight())+r and T(bb.GetTop())-r<y<T(bb.GetBottom())+r: return False
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':
            if math.hypot(T(t.GetPosition().x)-x,T(t.GetPosition().y)-y)<1.2: return False
        else:
            a,c=t.GetStart(),t.GetEnd(); x1,y1,x2,y2=T(a.x),T(a.y),T(c.x),T(c.y); dx,dy=x2-x1,y2-y1
            L=dx*dx+dy*dy; s=0 if L==0 else max(0,min(1,((x-x1)*dx+(y-y1)*dy)/L))
            if math.hypot(x-x1-s*dx,y-y1-s*dy)<r+T(t.GetWidth())/2+0.3: return False
    return True
if PHASE=='post':
    cnt={}
    for n,fz,bzs in [('+5V',P5,[P5B1,P5B2]),('/+5V_LED',PL,[PLB])]:
        for bz in bzs:
            y=101.3
            while y<119:
                x=124.0
                while x<180:
                    if inside(fz,x,y,0.75) and inside(bz,x,y,0.75) and clear(x,y,0.75) and not any(k.GetIsRuleArea() and k.GetDoNotAllowVias() and k.Outline().Collide(P(x,y),F(0.5)) for k in b.Zones()):
                        V(x,y,n,0.8,0.4); cnt[n]=cnt.get(n,0)+1
                    x+=1.4
                y+=1.4
    print('power vias',cnt)
    
if PHASE=='pre':
    # ---- edge keepouts for tracks/vias ----
    for pts in [[(100,100),(180,100),(180,100.5),(100,100.5)],[(100,153.5),(180,153.5),(180,154),(100,154)],[(100,100),(100.5,100),(100.5,154),(100,154)],[(179.5,100),(180,100),(180,154),(179.5,154)]]:
        k=pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowZoneFills(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
        ls=pcbnew.LSET(); ls.AddLayer(FC); ls.AddLayer(BC); k.SetLayerSet(ls)
        o=k.Outline(); o.NewOutline()
        for x,y in pts: o.Append(F(x),F(y))
        b.Add(k)
    # ---- enclosure: M3 mounting holes H1-H4 (keepout D7) and cable-tie holes H5-H8 (keepout D4), board-only ----
    FPD='/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/'
    def CIRC(x,y,r,n=32): return [(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n)) for i in range(n)]
    def RULE(pts,name,vias=True,tracks=True,fills=True):
        k=pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowTracks(tracks); k.SetDoNotAllowVias(vias); k.SetDoNotAllowZoneFills(fills); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
        ls=pcbnew.LSET(); ls.AddLayer(FC); ls.AddLayer(BC); k.SetLayerSet(ls); k.SetZoneName(name)
        o=k.Outline(); o.NewOutline()
        for x,y in pts: o.Append(F(x),F(y))
        b.Add(k)
    LOC=os.path.join(os.path.dirname(os.path.abspath(B)),'sk6812.pretty')
    # H5: cable-tie slot left of J6 (outside the J6 current path), H6/H7: cable-tie holes below J4 at the right edge
    HOLES=[('H1',104.0,104.0,'MountingHole','MountingHole_3.2mm_M3',7.0),('H2',176.0,104.0,'MountingHole','MountingHole_3.2mm_M3',7.0),('H3',104.0,150.0,'MountingHole','MountingHole_3.2mm_M3',7.0),('H4',176.0,147.5,'MountingHole','MountingHole_3.2mm_M3',7.0),
           ('H5',155.0,102.4,'sk6812','NPTH_Slot_2.5x4mm',0),('H6',177.0,131.0,'MountingHole','MountingHole_2.5mm',4.0),('H7',177.0,137.5,'MountingHole','MountingHole_2.5mm',4.0)]
    for ref,x,y,lib,name,d in HOLES:
        m=pcbnew.FootprintLoad(LOC if lib=='sk6812' else FPD+lib+'.pretty',name); m.SetFPID(pcbnew.LIB_ID(lib,name)); m.SetReference(ref)
        m.SetPosition(P(x,y)); m.SetBoardOnly(True); m.SetExcludedFromPosFiles(True); m.SetExcludedFromBOM(True); m.Reference().SetVisible(False); b.Add(m)
        if d: RULE(CIRC(x,y,d/2),'KEEPOUT_'+ref)
        else: RULE([(x-0.75+2.0*math.cos(a),y+2.0*math.sin(a)) for a in [math.pi/2+i*math.pi/16 for i in range(17)]]+[(x+0.75+2.0*math.cos(a),y+2.0*math.sin(a)) for a in [-math.pi/2+i*math.pi/16 for i in range(17)]],'KEEPOUT_'+ref)   # slot + 0.75 mm
    # title block in the middle: no vias under the silkscreen
    TB=(136.3,122.2); RULE([(127.0,119.0),(145.6,119.0),(145.6,125.3),(127.0,125.3)],'TITLE_NO_VIAS',True,False,False)
    # ---- silkscreen ----
    def TX(s,x,y,h=0.8,rot=0,layer=pcbnew.F_SilkS,just=0):
        t=pcbnew.PCB_TEXT(b); t.SetText(s); t.SetPosition(P(x,y)); t.SetLayer(layer); t.SetTextSize(P(h,h)); t.SetTextThickness(F(max(0.1,h*0.15)))
        t.SetTextAngleDegrees(rot)
        if just<0: t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        if just>0: t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
        b.Add(t)
    # symbol fields/attributes from the netlist (schematic parity)
    import re
    NETFILE=os.environ['NETFILE']; ns=open(NETFILE).read()
    for blk in re.split(r'\(comp\s',ns[ns.index('(components'):ns.index('(libparts') if '(libparts' in ns else None])[1:]:
        ref=re.search(r'\(ref "([^"]+)"\)',blk).group(1)
        ms=[m for m in b.GetFootprints() if m.GetReference()==ref]
        if not ms: continue
        m=ms[0]
        fl=blk[blk.index('(fields'):blk.index('(libsource')] if '(fields' in blk else ''
        for k,v in re.findall(r'\(name "([^"]+)"\)\s*"([^"]*)"',fl):
            if k in ('Footprint','Reference','Value'): continue
            if m.HasField(k): m.GetField(k).SetText(v)
            else: m.SetField(k,v)
            if m.HasField(k): m.GetField(k).SetVisible(False)
        for k in ('datasheet','description'):
            mm=re.search(r'^\s*\(%s "([^"]*)"\)'%k,blk,re.M)
            if mm and m.HasField(k.capitalize()): m.GetField(k.capitalize()).SetText(mm.group(1))
        props=re.findall(r'\(property\s*\(name "([^"]+)"\)',blk)
        m.SetDNP('dnp' in props); m.SetExcludedFromBOM('exclude_from_bom' in props); m.SetExcludedFromPosFiles('dnp' in props)
    for g in [m for m in b.GetFootprints() if m.GetReference()=='U1'][0].GraphicalItems():   # module silk ends at the board edge
        if g.GetLayer()==pcbnew.F_SilkS and g.GetClass()=='PCB_SHAPE':
            for get,set_ in ((g.GetStart,g.SetStart),(g.GetEnd,g.SetEnd)):
                q=get()
                if q.y>F(153.3): set_(pcbnew.VECTOR2I(q.x,F(153.3)))
    for m in b.GetFootprints():
        r=m.Reference(); r.SetTextSize(P(0.8,0.8)); r.SetTextThickness(F(0.12))
    for i,s in enumerate(["3V3","RX","TX","GND"]): TX(s,119.3,142.6+2.54*i,0.8,just=1)
    TX('UART J5',116.4,146.4,0.8,rot=90)
    TX('J6: OUT – keine Einspeisung',158.5,112.45,0.8)
    TX('+5V',161.0,110.95,0.8); TX('GND',168.08,110.95,0.8)
    for txt,x in (('RESET',112.0),('ON/BOOT',158.3),('OFF',168.3)): TX(txt,x,146.9,0.9)
    TX('WiFi',163.3,143.5,0.9)
    for i,txt in enumerate(['SK6812 LED Controller','Rev 0.5 (2026-10)','Dr. Joachim Wilke','Smarthome? Aber sicher!']): TX(txt,TB[0],TB[1]-2.55+1.7*i,1.1)
    def fp(r): return [m for m in b.GetFootprints() if m.GetReference()==r][0]
    for r,mark,pin in [('D1','K','1'),('D3','K','1'),('D4','K','1')]:   # C7/C23/D5-D7: polarity mark of the footprint
        m=fp(r); c=m.GetPosition(); p=[q for q in m.Pads() if q.GetNumber()==pin][0]; q=p.GetPosition()
        dx,dy=T(q.x-c.x),T(q.y-c.y); L=math.hypot(dx,dy) or 1
        bb=p.GetBoundingBox(); ext=max(T(bb.GetWidth()),T(bb.GetHeight()))/2
        TX(mark,T(q.x)+dx/L*(ext+0.6),T(q.y)+dy/L*(ext+0.6),0.8)
    # reference designators: first free spot around the courtyard (no pads, no other silk, inside the board)
    def R_(bb,m=0.0): return (T(bb.GetLeft())-m,T(bb.GetTop())-m,T(bb.GetRight())+m,T(bb.GetBottom())+m)
    def hit(a,c): return a[0]<c[2] and c[0]<a[2] and a[1]<c[3] and c[1]<a[3]
    obst=[R_(p.GetBoundingBox(),0.2) for mm in b.GetFootprints() for p in mm.Pads()]
    for mm in b.GetFootprints():
        for g in mm.GraphicalItems():
            if g.GetLayer()==pcbnew.F_SilkS and g.GetClass()!='PCB_TEXT': obst.append(R_(g.GetBoundingBox(),0.1))
    for d in b.GetDrawings():
        if d.GetLayer()==pcbnew.F_SilkS: obst.append(R_(d.GetBoundingBox(),0.1))
    order=sorted(b.GetFootprints(),key=lambda mm:R_(mm.GetBoundingBox(False,False))[2]-R_(mm.GetBoundingBox(False,False))[0])
    for mm in order:
        r=mm.Reference(); r.SetTextAngleDegrees(0)
        cy=mm.GetCourtyard(pcbnew.F_CrtYd); cb=R_(cy.BBox()) if cy.OutlineCount() else R_(mm.GetBoundingBox(False,False))
        cx,cyy=(cb[0]+cb[2])/2,(cb[1]+cb[3])/2
        best=None
        for ang in (0,90):
            r.SetTextAngleDegrees(ang); r.SetPosition(P(0,0)); tb=R_(r.GetBoundingBox()); w,h=tb[2]-tb[0],tb[3]-tb[1]
            cand=[]
            for d in (0.15,0.6,1.2,1.8,2.5):
                cand+=[(cx,cb[1]-h/2-d),(cx,cb[3]+h/2+d),(cb[2]+w/2+d,cyy),(cb[0]-w/2-d,cyy),(cb[2]+w/2+d,cb[1]-h/2),(cb[0]-w/2-d,cb[1]-h/2),(cb[2]+w/2+d,cb[3]+h/2),(cb[0]-w/2-d,cb[3]+h/2)]
            for x,y in cand+[(cx,cyy)]:
                box=(x-w/2,y-h/2,x+w/2,y+h/2)
                if box[0]<100.4 or box[1]<100.4 or box[2]>179.6 or box[3]>153.6: continue
                if any(hit(box,o) for o in obst): continue
                best=(ang,x,y,box); break
            if best: break
        if best:
            ang,x,y,box=best; r.SetTextAngleDegrees(ang); r.SetPosition(P(x,y)); obst.append(box)
        else:
            r.SetTextAngleDegrees(0); r.SetVisible(False); print('ref hidden (no space):',mm.GetReference())
    
ds=b.GetDesignSettings(); ds.m_TrackMinWidth=F(0.15); ds.m_MinThroughDrill=F(0.3); ds.m_ViasMinSize=F(0.45)
ds.SetAuxOrigin(P(100,154)); ds.SetGridOrigin(P(100,154))
b.BuildConnectivity(); pcbnew.SaveBoard(B,b); print('ok')
