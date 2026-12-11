import pcbnew
import os
B=os.environ.get('BOARD',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sk6812-led-controller.kicad_pcb'))
b=pcbnew.LoadBoard(B); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(B,b); print(pcbnew.ExportSpecctraDSN(b,'b.dsn'))
