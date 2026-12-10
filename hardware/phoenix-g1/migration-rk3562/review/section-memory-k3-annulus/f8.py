"""Private F8 rail first. Try restoring each disconnected GND pad with actual land/drill rules."""
import sys
import uuid
from pathlib import Path
import pcbnew as p
from coupons import ROOT,BASE,save,record
from replay import vector,compressed
from verify import island,load,pads,read,uid
from ground import connections
import ground

ids=['707d526f-dfaf-4b4e-a23b-177d139edee1','936cb2ad-90ea-4aec-843c-0a4072789945',
     'c5d613e3-c889-4d8f-b44c-3e4ce07a92d3','d821ba18-93ae-4e1b-ac2d-71129d869e52']
ground.WIN=(28850000,5180000,31720000,7360000)
def box(bounds):
    a,b,c,d=bounds
    return p.BOX2I(p.VECTOR2I(a,b),p.VECTOR2I(c-a,d-b))
area=box(ground.WIN)
assert all(not area.Intersects(box(r)) for r in ground.RESERVES.values())
def route(board,path,net,key,width):
    result=[]
    for i,(a,z) in enumerate(zip(path,path[1:])):
        item=p.PCB_TRACK(board)
        if a[2]!=z[2]:
            assert a[:2]==z[:2]
            item=p.PCB_VIA(board)
            item.SetPosition(vector(a[:2]))
            item.SetLayerPair(p.F_Cu,p.B_Cu)
            item.SetViaType(p.VIATYPE_THROUGH)
            item.SetWidth(450000)
            item.SetDrill(200000)
            assert area.Contains(item.GetBoundingBox())
        else:
            assert a[2]=='F.Cu'
            item.SetLayer(p.F_Cu)
            item.SetStart(vector(a[:2]))
            item.SetEnd(vector(z[:2]))
            item.SetWidth(width)
            assert area.Contains(item.GetBoundingBox())
        item.SetUuid(p.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL,'phoenix/memory-annulus/f8/'+key+'/'+str(i)))))
        item.SetNetCode(board.FindNet(net).GetNetCode())
        board.Add(item)
        result.append(uid(item))
    board.BuildConnectivity()
    return result

def analyze(name):
    dst=ROOT/name
    board=load(BASE)
    parts=pads(board)
    tracks={uid(t):t for t in board.GetTracks()}
    objs=[*tracks.values(),*board.GetPads()]
    before=island(board,parts['U4.69'])
    assert all(tracks[i].GetNetname()=='GND' and area.Contains(tracks[i].GetBoundingBox()) for i in ids)
    def snapshot():
        return sorted((record(board,t) for t in [*board.GetTracks(),*board.GetPads()] if area.Intersects(t.GetBoundingBox())),key=lambda t:t['uuid'])
    save(dst/'cut-plan.json',dict(window_nm=ground.WIN,removed=ids,objects_before=snapshot()))
    for i in ids:
        board.Remove(tracks[i])
    board.BuildConnectivity()
    def missing():
        lost=before-island(board,parts['U4.69'])
        return sorted(n for n,t in parts.items() if uid(t) in lost)
    lost=missing()
    rows=[]
    def find(pin,net,supply,quadrant=None):
        for guard in (25000,0):
            r=connections(board,parts[pin],200000,6250,guard,supply=supply,quadrant=quadrant)
            r['path']=compressed(r['path']) if r['path'] else []
            rows.append(dict(pad=pin,guard_nm=guard,**r))
            if r['path'] and (net=='GND' or r['contact'] is not None):
                save(dst/f'{pin}-repair-plan.json',dict(objects_before=snapshot(),path=r['path'],net=net,width_mm=0.2))
                route(board,r['path'],net,pin,200000)
                p.ZONE_FILLER(board).Fill(board.Zones())
                board.BuildConnectivity()
                break
    if name.startswith('f8-ground'):
        quadrant = name.split('-')[-1] if name.count('-')==2 else None
        find('U2.G8','GND','U4.69',quadrant)
        if not missing():
            find('U2.F8','+1V1_LPDDR4','L403.2')
    else:
        rail=read(ROOT/'north.json')['results']['U2.F8'][1]['path']
        save(dst/'rail-plan.json',dict(path=rail,net='+1V1_LPDDR4',width_mm=0.2,objects_before=snapshot()))
        route(board,rail,'+1V1_LPDDR4','rail',200000)
        assert uid(parts['U2.F8']) in island(board,parts['L403.2'])
        for pin in lost:
            find(pin,'GND','U4.69')
    p.ZONE_FILLER(board).Fill(board.Zones())
    file=dst/'phy-joint.kicad_pcb'
    p.SaveBoard(str(file),board)
    board=load(file)
    parts=pads(board)
    final=missing()
    save(dst/'f8.json',dict(cut_pad_groups=lost,after_reload_missing=final,
        f8_to_L403_2=uid(parts['U2.F8']) in island(board,parts['L403.2']),search=rows,
        lost_original_ground_objects_excluding_removed=sorted(before-set(ids)-island(board,parts['U4.69']))))
if __name__ == "__main__":
    for name in sys.argv[2:]:
        analyze(name)
