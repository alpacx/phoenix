"""Add the common U9-side ground return and check its clearances after native refill."""
from math import dist
from uuid import NAMESPACE_URL, uuid5

from check_board import *
from dm import vec
from finish import metrology

SITE=(8.510,15.135)
VIA=str(uuid5(NAMESPACE_URL,'phoenix/board-continuity/u9-DP-DM-ground'))
PINS={'U9 D+':(8.65,16.05),'U9 D-':(9.3,17),'J1 A7':(8.635,20.26),'J1 B7':(7.05,19.435)}

def nearest(b):
    grounds=[(uid(t),t.GetPosition()) for t in b.GetTracks()
             if isinstance(t,pcb.PCB_VIA) and t.GetNetname()=='GND']
    return {name:min(((vec(q)-pos).EuclideanNorm()/1e6,k) for k,pos in grounds)
            for name,q in PINS.items()}

def main():
    before=W/'dm'/NAME
    assert sha(before)=='d0706ff3ea9b8eedcbc9512b5572f25ea6cea1a458a3424b5653d2228261a399'
    path=project('ritorno')
    board=load(before)
    t=pcb.PCB_VIA(board)
    t.SetViaType(pcb.VIATYPE_THROUGH)
    t.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
    t.SetPosition(vec(SITE))
    t.SetWidth(450000)
    t.SetDrill(200000)
    t.SetNet(board.FindNet('GND'))
    t.SetUuid(pcb.KIID(VIA))
    board.Add(t)
    pcb.ZONE_FILLER(board).Fill(board.Zones())
    pcb.SaveBoard(str(path),board)
    a,b=load(before),load(path)
    assert islands(b)==islands(a)
    old,new=[records(f.read_text()) for f in (before,path)]
    assert {k for k in old.keys()|new.keys() if old.get(k)!=new.get(k)}=={VIA}
    trace={uid(t):t for t in b.GetTracks()}[VIA]
    result={}
    planes={}
    for l in (pcb.In1_Cu,pcb.In4_Cu):
        assert edges(a,l)==edges(b,l)
        fill=reference(b,l)
        copper=pcb.SHAPE_POLY_SET()
        trace.TransformShapeToPolygon(copper,l,0,25,pcb.ERROR_OUTSIDE)
        copper.BooleanSubtract(fill)
        assert not copper.Area()
        planes[b.GetLayerName(l)]=dict(changed_edges=0,via_land_outside_ground_um2=0)
    conn=b.GetConnectivity()
    connected={uid(obj) for obj in conn.GetConnectedItems(trace)}
    assert uid(b.FindFootprintByReference('U9').FindPadByNumber('3')) in connected
    sig=Counter(map(signature,read(before.with_suffix('.drc.json'))['violations']))
    result=check_joins(drc(path),sig,281)
    result['geometry']=metrology(before,path,b,[],[(VIA,None,SITE,'GND')])
    # Preserve the copper and the 0.20 mm clearance of the Mac In3 riser window.
    guard=.225+.200
    assert SITE[0]+guard<8.95
    result['mac_window_gap_after_clearance_mm']=8.95-SITE[0]-guard
    result['return_pth_before']=nearest(a)
    result['return_pth_after']=nearest(b)
    for pin in ('U9 D+','U9 D-'):
        assert result['return_pth_after'][pin][1]==VIA
        assert result['return_pth_after'][pin][0]<result['return_pth_before'][pin][0]
    prev=read(P/'layout-c1612-r1503.json')['verified_pairs']
    inherited=sum([read(W/(n+'.json'))['joins'] for n in ('combined','b6','dm')],[])
    selector=project('selector')
    write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,path,S/NAME,selector)
    check_connectivity(load(selector),prev+inherited)
    result['selector']=dict(**check_joins(drc(selector),sig,281),previous=len(prev),private_pairs=len(inherited),selector_pairs=4,sha256=sha(selector))
    for ext in ('.kicad_dru','.kicad_pro'):
        assert sha(path.with_suffix(ext))==sha(before.with_suffix(ext))==sha(selector.with_suffix(ext))
    result.update(parent_sha256=sha(before),pcb_sha256=sha(path),planes=planes,groups=len(islands(b)),
                  native_layout_pairs=native_pairs(b,prev),native_private_pairs=native_pairs(b,inherited),
                  via_record=new[VIA])
    (W/'ritorno.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')

if __name__=='__main__':
    main()
