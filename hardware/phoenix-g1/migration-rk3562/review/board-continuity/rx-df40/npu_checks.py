"""Measure the actual NPU branch. Cut every element and bound the series-resistance model."""
import json
from check_c1643_banco import *
edit=read(W/'route.json')
r=read(ROOT/edit['source']/'route.json')
src=ROOT/r['source']/NAME
dst=ROOT/edit['stage']/NAME
assert sha(ROOT/edit['source']/NAME)==edit['sha256']
assert r['source']=='p14-divisore' and r['stage']==edit['source']=='npu-sotto-emmc'
assert edit['joins']==[['U1.Y25','J3.26']]
assert sha(src)==r['sha256']
assert sha(dst)==read(dst.parent/'verifica.json')['sha256']
a,b=load(src),load(dst)
before,after=islands(a),islands(b)
# This second branch is connected on both sides of the NPU fault experiment.
before=with_joins(before,a,edit['joins'])
signal='VDD_NPU'
assert r['joins']==[['L404.2','U1.1G3']] and r['taps']==[['C434.1','C1623.1']]
assert with_joins(before,a,r['joins'])==after==with_joins(before,a,r['taps'])
def pads(br):
    return {p.GetParentFootprint().GetReference()+'.'+p.GetNumber():p for p in br.GetPads()}
pa,pb=pads(a),pads(b)
assert pa.keys()==pb.keys()
source=['L404.2','C434.1','C444.1']
load_pads=['C1621.1','C1622.1','C1623.1','C1624.1','C454.1','R424.1',
           'U1.1G3','U1.1G4','U1.1G5','U1.1H3','U1.1H4']
assert {k for k,p in pb.items() if p.GetNetname()==signal}==set(source+load_pads)
pairs=[[x,y] for x in source for y in load_pads]
assert native_pairs(b,pairs)==len(pairs)
assert native_pairs(load(ROOT/'overlay'/NAME),pairs)==len(pairs)
for k in source+load_pads+['U4.64','C454.2','R424.2','L404.1','U4.69']:
    assert pa[k].GetPosition()==pb[k].GetPosition() and uid(pa[k])==uid(pb[k])
    assert pa[k].GetNetname()==pb[k].GetNetname()
def separated(groups,x,y):
    return not any(uid(pb[x]) in g and uid(pb[y]) in g for g in groups)
for grp in before,after:
    assert separated(grp,'U4.64','R424.2') and not separated(grp,'R424.2','C454.2')
    assert all(pb[k].GetNetname()=='VDD_NPU_COM' for k in ['U4.64','R424.2','C454.2'])
old={uid(t):t for t in a.GetTracks() if t.GetNetname()==signal}
now={uid(t):t for t in b.GetTracks() if t.GetNetname()==signal}
assert old.keys()<=now.keys()
def ends(t):return tuple(t.GetStart()),tuple(t.GetEnd())
layers=[pcb.F_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu,pcb.B_Cu]
def via(t):return isinstance(t,pcb.PCB_VIA)
def flashes(t):return [i for i,l in enumerate(layers) if t.FlashLayer(l)]
def spec(t):
    if via(t):return (tuple(t.GetPosition()),t.GetWidth(pcb.F_Cu),t.GetDrillValue(),flashes(t))
    return (t.GetWidth(),t.GetLayer(),ends(t))
for k,t in old.items():assert spec(t)==spec(now[k])
def endpoints(t):
    if via(t):
        assert t.GetWidth(pcb.F_Cu)==450000 and t.GetDrillValue()==200000
        return [(i,tuple(t.GetPosition())) for i in flashes(t)]
    assert 350000<=t.GetWidth()<=800000
    return [(layers.index(t.GetLayer()),xy) for xy in ends(t)]
edges={k:endpoints(t) for k,t in now.items() if k not in old}
assert all(len(e)==2 for e in edges.values())
start=(5,tuple(pb['C434.1'].GetPosition()))
end=(5,tuple(pb['C1623.1'].GetPosition()))
assert Counter(pt for e in edges.values() for pt in e)=={p:(1 if p in (start,end) else 2) for e in edges.values() for p in e}
order=[]
lengths=Counter()
squares=Counter()
vialayers=[]
current=start
while edges:
    k,=[i for i,e in edges.items() if current in e]
    s,e=edges.pop(k)
    if s!=current:s,e=e,s
    if s[0]!=e[0]:
        assert s[1]==e[1]
        vialayers.append([s[0],e[0]])
        row=dict(uuid=k,at_nm=s[1],via=[s[0],e[0]])
    else:
        length=math.dist(s[1],e[1])/1000
        width=now[k].GetWidth()/1000
        assert length>0
        lengths[s[0]]+=length
        squares[s[0]]+=length/width
        row=dict(uuid=k,layer=s[0],start_nm=s[1],end_nm=e[1],width_um=width,length_um=length)
    current=e
    order.append(row)
assert current==end and vialayers==[[5,3],[3,2],[2,0],[0,3],[3,5]]
assert 30000<sum(lengths.values())<30400
assert sum(squares.values())<59
assert set(lengths)=={0,2,3,5}
# Independently verify the adjacent fixed power copper, the principal
# outer connections and the physical take-off at the existing feedback leg.
def part(key):
    t,=[v for i,v in now.items() if i.startswith(key)]
    return t
def span(k,l,w):
    t=part(k)
    assert not via(t) and t.GetWidth()==w*1000 and t.GetLayer()==layers[l]
    return math.dist(*ends(t))/1000
feed=span('630064a8',5,800)
assert ends(part('630064a8'))==(tuple(pb['L404.2'].GetPosition()),start[1])
rear=span('41af15b8',5,500)
u,v=ends(part('41af15b8'))
assert pb['C1623.1'].HitTest(pcb.VECTOR2I(*u)) and v==tuple(part('487d86a6').GetPosition())
assert part('487d86a6').GetDrillValue()==300000 and part('5a65c0e8').GetDrillValue()==200000
trunk='1353e987 3c3e9f42 ab43fc55 47ba8720 4c8d13f9 706e0ab6 78d7f23a 2b4a31a8 087bb679 3079fe5c 66433213'.split()
inner=sum(span(k,2,500) for k in trunk)
for k in trunk:
    e1,e2=ends(part(k))
    assert e2==v
    v=e1
barrel=tuple(part('5a65c0e8').GetPosition())
assert math.dist(v,barrel)<225000
last=span('41c94aa7',0,250)
assert ends(part('41c94aa7'))[1]==barrel
assert span('21b6765d',0,500)==650 and ends(part('21b6765d'))[0]==tuple(pb['U1.1G3'].GetPosition())
assert math.dist(ends(part('41c94aa7'))[0],ends(part('21b6765d'))[0])==325000
# Model uses ideal rectangles, tabulated 35 and 15.2 um copper and a
# concentric shell. The 1.6 mm full length deliberately bounds each
# connected portion in the via scenario. No current rating is implied.
def copper(sq,temp=20,factor=1):
    return sum(count*17.24/((35 if layer in (0,5) else 15.2)*factor) for layer,count in sq.items())*(1+.00393*(temp-20))
def metal(drill,thickness,length=1600):
    area=math.pi*thickness*(drill+thickness)
    return 17.24*length/area
def losses(temp,factor,plating):
    # The internal portion of the old via lies close to the track end.
    # Pad spreading and contact resistance are outside this model.
    cu=copper(squares,temp,factor)
    pth=metal(200,plating)*(1+.00393*(temp-20))
    outside=copper({5:feed/800+rear/500,2:inner/500,0:last/250+325/500},temp,factor)
    links=metal(300,plating)*(1+.00393*(temp-20))+pth
    nominal=cu+5*pth
    total=nominal+outside+links
    return dict(temperature_C=temp,width_factor=factor,plating_um=plating,
        new_strokes_mohm=cu,added_PTH_mohm=5*pth,fixed_strokes_mohm=outside,fixed_PTH_mohm=links,
        new_branch_mohm=nominal,modelled_path_mohm=total,
        cases=[dict(A=i,new_mV=i*nominal,new_mW=i*i*nominal,path_mV=i*total,path_mW=i*i*total)
               for i in (.25,.5,1.,1.5,2.)])
# Disconnect each new primitive on its own and then reinstate the original board.
breaks=set()
for row in order:
    k=row['uuid']
    t=now[k]
    b.Remove(t)
    b.BuildConnectivity()
    obs=islands(b)
    if obs==before:
        breaks.add(k)
        row['interrupted']='parent'
    else:
        assert obs==after and 'via' not in row,(k,len(obs))
        row['interrupted']='still_joined'
    b.Add(t)
    assert islands(b)==after
assert {k for cut in r['cuts'] for k in cut}<=breaks
b.BuildConnectivity()
assert islands(b)==after
assert {uid(t) for t in b.GetTracks() if t.GetNetname()==signal}==now.keys()
result=dict(sha256=sha(dst),parent=sha(src),ordered_path=order,length_um_by_layer=dict(lengths),
            length_um=sum(lengths.values()),squares_by_layer=dict(squares),width_floor_um=350,
            via_diameter_and_drill_um=[450,200],current_screen=[losses(20,1,20),losses(85,1,20),losses(85,.8,15)],
            assumed_resistivity_nohm_m=17.24,assumed_alpha_C=.00393,assumed_track_um=[35,15.2],
            via_effective_um=1600,model_only=True,assumed_full_current=True,
            single_interruptions_restore_parent=len(breaks),still_joined=len(order)-len(breaks),all_restored=True,
            old_copper=sorted(old),retained_trunk_mm=inner/1000,source_load_pairs=pairs,
            feedback_tap_fixed=True,feedback_closed=False)
prior=read(ROOT/edit['source']/'percorso.json')
assert prior['sha256']==edit['sha256']
assert json.loads(json.dumps(result))==dict(prior,sha256=sha(dst))
save(dst.parent/'npu.json',result)
print('NPU',len(breaks),len(order),sum(lengths.values()),sum(squares.values()),flush=True)
