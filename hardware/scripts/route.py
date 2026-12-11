import pcbnew,sys
import os
B=os.environ.get('BOARD',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sk6812-led-controller.kicad_pcb'))
b=pcbnew.LoadBoard(B)
if sys.argv[1]=='export':
    print(pcbnew.ExportSpecctraDSN(b,sys.argv[2]))
else:
    print(pcbnew.ImportSpecctraSES(b,sys.argv[2]))
    # widen
    for t in b.GetTracks():
        if t.GetClass()=='PCB_TRACK' and t.GetWidth()<pcbnew.FromMM(0.15): t.SetWidth(pcbnew.FromMM(0.15))
    f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
    pcbnew.SaveBoard(B,b); print('saved')
