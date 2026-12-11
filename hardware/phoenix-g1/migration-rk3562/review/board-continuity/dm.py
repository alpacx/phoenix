from check_board import *
from uuid import uuid5,NAMESPACE_URL
def vec(q):return pcb.VECTOR2I(*[round(v*1e6) for v in q])
def trace(board,net,layer,points):
    for i,(a,z) in enumerate(zip(points,points[1:])):
        t=pcb.PCB_TRACK(board)
        t.SetStart(vec(a));t.SetEnd(vec(z))
        t.SetLayer(board.GetLayerID(layer));t.SetWidth(200000)
        t.SetNet(board.FindNet(net));t.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,f'phoenix/board-continuity/dm/{net}/{layer}/{points[0]}/{i}'))))
        board.Add(t)
def build():
    path=project('dm')
    assert sha(W/'b6'/NAME)=='bdfa4b3ac6facf4172798f2316e354218f6d4f8e8ae7be25246fdc03830a218a'
    board=load(W/'b6'/NAME)
    for t in list(board.GetTracks()):
        if t.GetNetname()!='USB_CC1':continue
        if uid(t)=='d5d839da-4629-4e4a-ad53-45b094688677':
            t.SetNet(board.FindNet('USB_DM'))
        elif not isinstance(t,pcb.PCB_VIA) and ((t.GetLayer()==pcb.B_Cu and min(t.GetStart().x,t.GetEnd().x)<11600000) or uid(t) in {'4589f97e-0a7b-5825-b3a4-64e7bec28668','6d6df82e-f596-44c9-bd0a-1609c84a659f'}):
            board.Delete(t)
    trace(board,'USB_DM','F.Cu',[(9.3,17),(9.75,16.55),(10.42,16.55)])
    trace(board,'USB_DM','B.Cu',[(7.05,19.435),(7.05,19.09),(8.39,17.75),(8.92,17.22),(9.3,17)])
    site=(11.30,21.50)
    trace(board,'USB_CC1','F.Cu',[(10,18.4),(10.07,18.41),(10.65,18.99),(12.225,18.99),(12.425,19.185),(12.425,20.8),(12.225,21.0),(11.675,21.0),site])
    trace(board,'USB_CC1','B.Cu',[site,(11.6,20.85)])
    via=pcb.PCB_VIA(board)
    via.SetViaType(pcb.VIATYPE_THROUGH);via.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
    via.SetPosition(vec(site));via.SetWidth(450000);via.SetDrill(200000)
    via.SetNet(board.FindNet('USB_CC1'));via.SetUuid(pcb.KIID(str(uuid5(NAMESPACE_URL,'phoenix/board-continuity/new-cc1'))))
    board.Add(via)
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    pcb.SaveBoard(str(path),board)
    return path
