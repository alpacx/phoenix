"""Measure the front-side TX1 routing, capacitor lands and nearby courtyards after reload."""
import copper_plot as plot
from mux_tx1 import *
from check_board import *
from finish import metrology
from measure_return import stroke

def court_edges(poly):
    contour=poly.COutline(0)
    pts=[xy(contour.CPoint(i)) for i in range(contour.PointCount())]
    return list(zip(pts,pts[1:]+pts[:1]))

def main():
    before=W/'u8-tx2'/NAME
    path=build()
    a,b=load(before),load(path)
    joins=[('U6.17','C601.1'),('U6.16','C602.1')]
    report=verify_stage(before,path,joins,inherited()+read(before.parent/'verifica.json')['joins'])
    rec,after=[records(p.read_text()) for p in (before,path)]
    delta={k for k in rec.keys()|after.keys() if rec.get(k)!=after.get(k)}
    changed_caps=[b.FindFootprintByReference(s) for s in ('C601','C602')]
    segments=[(key(net,i),net,'F.Cu',.2,start,end) for net,route in ROUTES.items() for i,(start,end) in enumerate(zip(route,route[1:]))]
    assert delta=={uid(f) for f in changed_caps}|{r[0] for r in segments}|{ORIGINAL,'7df0a791-056f-4fb6-b22d-e89f6aa37a48','846ce3d1-d3bc-40eb-a60d-56b5180becea'}
    report['geometry']=metrology(before,path,b,segments,[])
    report['planes']={}
    for layer in (pcb.In1_Cu,pcb.In4_Cu):
        assert edges(a,layer)==edges(b,layer)
        report['planes'][b.GetLayerName(layer)]={'changed_edges':0}
    ground=reference(b,pcb.In1_Cu)
    for t in b.GetTracks():
        if uid(t) in delta:
            s=stroke(t);s.BooleanSubtract(ground)
            assert not s.Area(),(uid(t),s.Area())
    report['added_tracks_outside_In1_um2']=0
    arts=plot.parse(path.parent/'gerber/phy-joint-F_Cu.gbr')
    drill=holes(path.parent)
    caps={}
    for cap in changed_caps:
        court=cap.GetCourtyard(pcb.F_Cu)
        fixed=[]
        for f in b.GetFootprints():
            if f.GetLayer()!=pcb.F_Cu or uid(f)==uid(cap) or dist(xy(f.GetPosition()),xy(cap.GetPosition()))>10:continue
            other=f.GetCourtyard(pcb.F_Cu)
            if not other.OutlineCount():continue
            v=pcb.SHAPE_POLY_SET(court);v.BooleanIntersection(other)
            assert not v.Area()
            gap=min(plot.segment_distance(k,l,m,n) for k,l in court_edges(court) for m,n in court_edges(other))
            fixed.append((gap,f.GetReference()))
        capdata={'position_mm':xy(cap.GetPosition()),'nearest_courtyard_mm_ref':min(fixed),'pads':{}}
        for p in cap.Pads():
            net=p.GetNetname()
            s=pcb.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(s,pcb.F_Cu,0,25,pcb.ERROR_OUTSIDE)
            s.BooleanSubtract(ground)
            assert not s.Area()
            at=xy(p.GetPosition())
            flash,=[f for f in arts if f.net==net and f.kind=='SMDPad' and plot.distance((at[0],-at[1]),(at[0],-at[1]),f)<=0]
            outline=list(zip(flash.vertices,flash.vertices[1:]+flash.vertices[:1]))
            foreign=min((plot.distance(k,l,f)-flash.radius,f.net or '',f.kind) for k,l in outline for f in arts if f.net!=net)
            hole=min((plot.distance(k,l,flash)-rad,k,l) for k,l,rad,_ in drill)
            assert foreign[0]>=.199999 and hole[0]>=.249999,(foreign,hole)
            capdata['pads'][p.GetNumber()]=dict(net=net,xy_mm=at,minimum_copper_mm_net_kind=foreign,nearest_hole_gap_mm=hole[0],reference_outside_um2=0)
        caps[cap.GetReference()]=capdata
    report['capacitors']=caps
    lengths={n:sum(dist(p,q) for p,q in zip(route,route[1:])) for n,route in ROUTES.items()}
    report['lengths_mm']=lengths
    report['length_difference_mm']=abs(lengths['MUX_TX1_P']-lengths['MUX_TX1_N'])
    assert report['length_difference_mm']<.000001
    # A cut on the live connectivity graph must undo exactly the two new joins.
    for net in ('MUX_TX1_P','MUX_TX1_N'):
        keys={key(net,i) for i in range(len(ROUTES[net])-1)}
        for t in list(b.GetTracks()):
            if uid(t) in keys: b.Remove(t)
    b.BuildConnectivity()
    assert islands(b)==islands(a)
    report['cut_recovers_parent_partitions']=True
    report['copper_delta']={k:{'before':rec.get(k),'after':after.get(k)} for k in sorted(delta) if k not in {uid(f) for f in changed_caps}}
    report['footprint_ids']={f.GetReference():uid(f) for f in changed_caps}
    (path.parent/'verifica.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':main()
