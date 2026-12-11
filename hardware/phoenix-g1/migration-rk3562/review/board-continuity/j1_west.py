"""Reproduce the rejected western launch on a disposable board."""
from math import dist,sqrt
from uuid import NAMESPACE_URL,uuid5
from merge_u8 import *
from dm import vec
from drc_objects import markers, details
from measure_return import stroke
PREFIX='phoenix/board-continuity/j1-tx2/'
def key(name):return str(uuid5(NAMESPACE_URL,PREFIX+name))
P='USB_TX2_P';N='USB_TX2_N'
VP=(5.14,25.92);VN=(5.0,24.90)
R0=[(10.05,25.6),(9.5,26.05),(9.5,27.52),(9.62,27.64)]
def length(route):return sum(dist(a,z) for a,z in zip(route,route[1:]))
N_CY=round(25.6-(length(R0)-.5*(sqrt(2)-1))-.48,6)
R1=[(10.55,25.6),(10.55,N_CY+.98),(11.05,N_CY+.48)]
ROUTES=[
 ('P-front',P,'F.Cu',[(6.24,22.25),(5.90,22.25),(5.54,22.61),(5.54,25.52),VP]),
 ('N-front',N,'F.Cu',[(6.24,21.75),(5.78,21.75),(5.0,22.53),VN]),
 ('P-back',P,'B.Cu',[VP,(6.6,25.72),(9.4,25.64),(10.05,25.60)]),
 ('N-back',N,'B.Cu',[VN,(6.4,25.25),(8.04,25.25),(8.99,24.30),(9.50,24.30),(10.4,25.12),(10.50,25.32),(10.50,25.56)]),
 ('P-cap',P,'B.Cu',R0),('N-cap',N,'B.Cu',R1)]
def build():
    before=W/'mux-tx1'/NAME
    assert sha(before)=='edc0da717c9d5770853a6d48c06a2b5a45e0127861edf16855f24ccd0a58a834'
    path=project('j1-tx2');b=load(before)
    original=[t for t in b.GetTracks() if t.GetNetname() in (P,N)]
    assert len(original)==3 and all(t.GetLayer()==pcb.B_Cu for t in original)
    for t in original:b.Delete(t)
    for ref,at,deg in [('C603',(10.1,27.64),180),('C604',(11.05,N_CY),-90)]:
        cap=b.FindFootprintByReference(ref)
        cap.SetOrientationDegrees(deg);cap.SetPosition(vec(at))
    for label,net,layer,pts in ROUTES:
        for i,(a,z) in enumerate(zip(pts,pts[1:])):
            t=pcb.PCB_TRACK(b);t.SetLayer(b.GetLayerID(layer));t.SetWidth(200000)
            t.SetStart(vec(a));t.SetEnd(vec(z));t.SetNet(b.FindNet(net))
            t.SetUuid(pcb.KIID(key(f'{label}-{i}')));b.Add(t)
    for name,net,at in [('vp',P,VP),('vn',N,VN)]:
        t=pcb.PCB_VIA(b);t.SetViaType(pcb.VIATYPE_THROUGH);t.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
        t.SetWidth(500000);t.SetDrill(200000);t.SetPosition(vec(at));t.SetNet(b.FindNet(net));t.SetUuid(pcb.KIID(key(name)));b.Add(t)
    pcb.ZONE_FILLER(b).Fill(b.Zones());pcb.SaveBoard(str(path),b)
    return path


def main():
    before=W/'mux-tx1'/NAME;path=build()
    a,b=load(before),load(path)
    joins=[('J1.B2','U8.1'),('J1.B3','U8.2')]
    assert islands(b)==with_joins(islands(a),a,joins)
    old=read(before.with_suffix('.drc.json'));new=drc(path)
    extra=markers(new,'violations')-markers(old,'violations')
    fixed_losses={}
    for layer,sigs in [(pcb.In1_Cu,[pcb.F_Cu,pcb.In2_Cu]),(pcb.In4_Cu,[pcb.B_Cu,pcb.In3_Cu])]:
        of,nf=reference(a,layer),reference(b,layer)
        lost=pcb.SHAPE_POLY_SET(of);lost.BooleanSubtract(nf)
        for t in a.GetTracks():
            if isinstance(t,pcb.PCB_VIA) or t.GetLayer() not in sigs or t.GetNetname() in (P,N):continue
            s=stroke(t);s.BooleanIntersection(lost)
            if s.Area():fixed_losses[uid(t)]={'net':t.GetNetname(),'layer':t.GetLayerName(),'lost_reference_um2':s.Area()/1e6}
    assert [v['net'] for v in fixed_losses.values()]==['USB_SHIELD']
    counts=Counter(r['type'] for r in new['violations'])
    assert counts=={'via_dangling':121,'items_not_allowed':4,'clearance':2,'shorting_items':1}
    gap=dist((7.10,21.64),(7.164,20.750))-.45
    report=dict(status='respinto',parent_sha256=sha(before),trial_sha256=sha(path),opens=len(new['unconnected_items']),joins=joins,violations_added=details(extra),violations_removed=details(markers(old,'violations')-markers(new,'violations')),fixed_losses=fixed_losses,front_keepout=dict(component='J1',uuid='8d7af7aa-0eed-440e-8f83-52f34269749a',bounds_mm=[0,16.3,5.63,23.7]),east_alternative_mm=dict(n_site=[7.1,21.64],cc2_site=[7.164,20.750],land_diameter=.45,land_to_land=gap,vbus_width=.3,clearance_each=.2,shortfall=.7-gap))
    assert report['opens']==275
    (W/'j1-west-rejected.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':main()
