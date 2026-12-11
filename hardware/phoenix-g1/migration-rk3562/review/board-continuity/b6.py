from check_board import *
from uuid import uuid5,NAMESPACE_URL
from math import dist
import re
routes=[
 ('USB_CC1','B.Cu',.2,['b7d9244b-cf38-446e-8704-6217e7e16ac8','1d3ff7a1-86c3-48fc-9abb-3ede403dc049'],[(6.5,20.8),(6.5,20.88),(6.925,21.305),(7.51,21.305),(7.715,21.1),(8.5,21.1)]),
 ('VBUS_RAW','F.Cu',.3,['7934d715-92b5-46e7-b3c1-8f6f658e23cb','e51d1f4a-4548-40b6-92db-7e493e9f487c'],[(6.24,21.25),(6.79,21.25),(7.04,21.5),(7.2,21.5)]),
 ('VBUS_RAW','In2.Cu',1.5,['c8c26003-9970-4491-a347-0b7b5d5de7f3'],[(9.1,21.8),(8.2,21.8),(8.06,21.94),(6.25,21.94),(6.11,21.8),(3.8,21.8)]),
 ('GND','F.Cu',.2,[],[(7.15,23),(7.15,23.17)]),
 ('USB_CC2','F.Cu',.2,['0cd03017-7a47-435c-809c-0932accb433d'],[(6.85,20.75),(7.164,20.750)]),
 ('USB_CC2','B.Cu',.2,['7f372472-26a8-5026-ba29-97e7bb422b01'],[(7.164,20.750),(7.2,20.55)]),
 ('USB_DP','F.Cu',.2,[],[(6.39,20.25),(6.77,20.18),(6.96,20.02),(7.26,19.93),(7.38,19.86),(7.94,19.5)]),
]
vias=[('4b352c41-58d4-4276-a34f-6cade39070fc',(7.05,20.55),(7.164,20.750)),('2dd1fceb-ac7c-44af-b335-8b19cb59b017',(7.15,23),(7.15,23.17))]
def point(q):
    return pcb.VECTOR2I(*[round(v*1e6) for v in q])
def new_id(net,layer,i):
    return str(uuid5(NAMESPACE_URL,f'phoenix/board-continuity/b6/{net}/{layer}/{i}'))
def build():
    path=project('b6')
    b=load(W/'combined'/NAME)
    ts={uid(t):t for t in b.GetTracks()}
    for key,at,to in vias:
        t=ts[key]
        assert t.GetPosition()==point(at)
        t.SetPosition(point(to))
    for net,layer,width,remove,points in routes:
        for key in remove:
            t=ts[key]
            assert t.GetNetname()==net and t.GetWidth()==round(width*1e6) and t.GetLayerName()==layer
            b.Delete(t)
        for i,(a,z) in enumerate(zip(points,points[1:])):
            t=pcb.PCB_TRACK(b)
            t.SetStart(point(a)); t.SetEnd(point(z))
            t.SetLayer(b.GetLayerID(layer)); t.SetWidth(round(width*1e6))
            t.SetNet(b.FindNet(net)); t.SetUuid(pcb.KIID(new_id(net,layer,i)))
            b.Add(t)
    pcb.ZONE_FILLER(b).Fill(b.Zones())
    pcb.SaveBoard(str(path),b)
    return path
if __name__=='__main__':
    path=build()
    report=drc(path)
    sig0=Counter(map(signature,read((W/'combined'/NAME).with_suffix('.drc.json'))['violations']))
    print([x['description']+' '+str([i['description'] for i in x['items']]) for x in report['violations'] if signature(x) not in sig0])
    print("open",len(report['unconnected_items']))
