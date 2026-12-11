"""Recenter and widen the two through-hole ground lands of the rear TX2 clamp."""
from math import dist
import copper_plot as plot
from dm import vec
from finish import metrology
from merge_u8 import *
from measure_return import stroke

RETURNS=(
    ('3','693c6fad-3cf2-49e0-8879-e65612ed276b','4fae7e37-00d3-54f4-9dec-1b48f24b3add',(11.2,24.8),(11.2,24.85)),
    ('8','5280365d-6213-4488-9480-bce1f95cb2b1','591e3915-dbe3-5e05-aacb-72723dfbdc37',(11.27,27.14),(11.05,27.06)),
)
def main():
    before=W/'mux-tx1'/NAME
    assert sha(before)=='edc0da717c9d5770853a6d48c06a2b5a45e0127861edf16855f24ccd0a58a834'
    path=project('u8-returns')
    board=load(before)
    tracks={uid(t):t for t in board.GetTracks()}
    for pin,via,branch,at,to in RETURNS:
        v,t=tracks[via],tracks[branch]
        p=board.FindFootprintByReference('U8').FindPadByNumber(pin)
        assert v.GetViaType()==pcb.VIATYPE_THROUGH and v.GetWidth(pcb.F_Cu)==450000 and v.GetDrillValue()==200000
        assert t.GetStart()==p.GetPosition() and v.GetPosition()==t.GetEnd()==vec(at)
        assert t.GetLayer()==pcb.B_Cu and t.GetWidth()==200000 and v.GetNetname()==t.GetNetname()=='GND'
        v.SetPosition(vec(to));v.SetWidth(550000)
        t.SetEnd(vec(to))
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    pcb.SaveBoard(str(path),board)
    a,b=load(before),load(path)
    inherited_pairs=inherited()+read(W/'u8-tx2/verifica.json')['joins']+read(before.parent/'verifica.json')['joins']
    report=verify_stage(before,path,[],inherited_pairs)
    old,new=[records(f.read_text()) for f in (before,path)]
    delta={k for k in old.keys()|new.keys() if old.get(k)!=new.get(k)}
    assert delta=={k for _,via,branch,_,_ in RETURNS for k in (via,branch)}
    report['changed_objects']={k:{'before':old[k],'after':new[k]} for k in sorted(delta)}
    now={uid(t):t for t in b.GetTracks()}
    report['planes']={}
    for layer in (pcb.In1_Cu,pcb.In4_Cu):
        assert edges(a,layer)==edges(b,layer)
        plane=reference(b,layer)
        for pin,via,branch,at,to in RETURNS:
            v=now[via];s=pcb.SHAPE_POLY_SET()
            v.TransformShapeToPolygon(s,layer,0,25,pcb.ERROR_OUTSIDE)
            s.BooleanSubtract(plane)
            assert not s.Area()
            if layer==pcb.In4_Cu:
                s=stroke(now[branch]);s.BooleanSubtract(plane);assert not s.Area()
        report['planes'][b.GetLayerName(layer)]={'changed_edges':0,'uncovered_land_um2':0}
    segments=[(branch,'GND','B.Cu',.2,xy(now[branch].GetStart()),to) for _,_,branch,_,to in RETURNS]
    barrels=[(via,at,to,'GND') for _,via,_,at,to in RETURNS]
    report['geometry']=metrology(before,path,b,segments,barrels,barrel_uuids=True)
    prior_layers={l:plot.parse(before.parent/'gerber'/f'phy-joint-{l}_Cu.gbr') for l in ('F','In1','In2','In3','In4','B')}
    report['returns']={}
    conn=b.GetConnectivity()
    for pin,via,branch,at,to in RETURNS:
        v,t=now[via],now[branch]
        p=b.FindFootprintByReference('U8').FindPadByNumber(pin)
        assert t.GetEnd()==v.GetPosition()==vec(to) and t.GetStart()==p.GetPosition()
        assert uid(p) in {uid(item) for item in conn.GetConnectedItems(v)}
        lands=report['geometry']['barrels'][via]['layers']
        old_gap=min(plot.nearest(art,'GND',at,at,.225)['gap_um'] for art in prior_layers.values())
        new_gap=min(row['foreign_copper_um'] for row in lands.values())
        start=xy(p.GetPosition())
        assert dist(start,to)<dist(start,at) and new_gap>240
        report['returns'][pin]=dict(length_before_mm=dist(start,at),length_after_mm=dist(start,to),minimum_copper_before_um=old_gap,minimum_copper_after_um=new_gap,nominal_ring_before_um=125,nominal_ring_after_um=175,ring_at_25um_offset_um=150)
    report['native_u8_ground_pairs']=native_pairs(b,[('U8.3','U4.69'),('U8.8','U4.69')])
    (path.parent/'verifica.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':main()
