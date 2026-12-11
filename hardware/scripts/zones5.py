# v0.5: GND pours both layers + antenna keepout (ESP32-C3-WROOM-02 at board edge)
import pcbnew,os
B=os.environ.get('BOARD',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sk6812-led-controller.kicad_pcb'))
b=pcbnew.LoadBoard(B); F=pcbnew.FromMM
def poly(z,pts):
    o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(F(x),F(y))
u1=[m for m in b.GetFootprints() if m.GetReference()=='U1'][0]; ux=pcbnew.ToMM(u1.GetPosition().x); uy=pcbnew.ToMM(u1.GetPosition().y)
k=pcbnew.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowZoneFills(True); k.SetDoNotAllowPads(True); k.SetDoNotAllowFootprints(False)   # U1 itself overlaps; other footprints are kept out by placement
ls=pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); k.SetLayerSet(ls)
poly(k,[(ux-14.5,uy+6.9),(ux+14.5,uy+6.9),(ux+14.5,154),(ux-14.5,154)])   # whole antenna (module end flush with the edge) + 5.5 mm each side
k.SetZoneName('ANTENNA_KEEPOUT'); b.Add(k)
for L in (pcbnew.F_Cu,pcbnew.B_Cu):
    z=pcbnew.ZONE(b); z.SetLayer(L); z.SetNet(b.FindNet('GND')); z.SetLocalClearance(F(0.3)); z.SetMinThickness(F(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL); z.SetThermalReliefGap(F(0.3)); z.SetThermalReliefSpokeWidth(F(0.5))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    poly(z,[(100.3,100.3),(179.7,100.3),(179.7,153.7),(100.3,153.7)]); z.SetAssignedPriority(0); z.SetZoneName('GND_'+('F' if L==pcbnew.F_Cu else 'B')); b.Add(z)
pcbnew.SaveBoard(B,b); print('zones ok')
