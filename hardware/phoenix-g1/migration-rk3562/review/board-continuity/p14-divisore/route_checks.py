"""Measure the P14 chain from the reloaded file. Exercise every new conductor."""
from check_c1643_banco import *
from itertools import product
r=read(W/'route.json')
src=ROOT/r['source']/NAME
dst=ROOT/r['stage']/NAME
assert sha(src)==r['sha256']
assert sha(dst)==read(dst.parent/'verifica.json')['sha256']
a,b=load(src),load(dst)
before,after=islands(a),islands(b)
signal='SOC_VBUS_DET'
assert r['joins']==[['U1.1P14','R1506.1']] and with_joins(before,a,r['joins'])==after
def pads(br):
    return {p.GetParentFootprint().GetReference()+'.'+p.GetNumber():p for p in br.GetPads()}
pa,pb=pads(a),pads(b)
bom={'R1505':'100k 1%','R1506':'1M 1%','C1503':'100n'}
for ref,value in bom.items():
    for board in [a,b]:
        assert board.FindFootprintByReference(ref).GetValue()==value
expected={'U1.1P14':signal,'R1506.1':signal,'R1505.2':signal,'C1503.1':signal,
          'R1505.1':'+3V3_IO','C1503.2':'GND','R1506.2':'GND'}
for k,n in expected.items():
    assert pa[k].GetNetname()==pb[k].GetNetname()==n
    assert pa[k].GetPosition()==pb[k].GetPosition() and uid(pa[k])==uid(pb[k])
assert {k for k,p in pb.items() if p.GetNetname()==signal}=={k for k,v in expected.items() if v==signal}
old={uid(t):t for t in a.GetTracks() if t.GetNetname()==signal}
now={uid(t):t for t in b.GetTracks() if t.GetNetname()==signal}
assert len(old)==2 and old.keys()<=now.keys()
def ends(t):return tuple(t.GetStart()),tuple(t.GetEnd())
for k,t in old.items():
    assert t.GetWidth()==now[k].GetWidth()==200000 and ends(t)==ends(now[k])
    assert t.GetLayer()==now[k].GetLayer()==pcb.F_Cu
# Traverse edges by exact coordinates and physical layer, independent of the action list.
layers=[pcb.F_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu,pcb.B_Cu]
def endpoints(t):
    if isinstance(t,pcb.PCB_VIA):
        assert t.GetWidth(pcb.F_Cu)==450000 and t.GetDrillValue()==200000
        return [(i,tuple(t.GetPosition())) for i,l in enumerate(layers) if t.FlashLayer(l)]
    assert t.GetWidth()==200000
    return [(layers.index(t.GetLayer()),xy) for xy in ends(t)]
edges={k:endpoints(t) for k,t in now.items() if k not in old}
assert len(edges)==56 and all(len(e)==2 for e in edges.values())
start=(0,tuple(pb['U1.1P14'].GetPosition()))
end=(0,tuple(pb['R1506.1'].GetPosition()))
assert Counter(pt for e in edges.values() for pt in e)=={p:(1 if p in (start,end) else 2) for e in edges.values() for p in e}
order=[]
lengths=Counter()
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
        assert length>0
        lengths[s[0]]+=length
        row=dict(uuid=k,layer=s[0],start_nm=s[1],end_nm=e[1],length_um=length)
    current=e
    order.append(row)
assert current==end and vialayers==[[0,3],[3,5],[5,0]]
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
        assert obs==after and 'via' not in row, (k,len(obs))
        row['interrupted']='still_joined'
    b.Add(t)
    assert islands(b)==after
assert {k for cut in r['cuts'] for k in cut}<=breaks
b.BuildConnectivity()
assert islands(b)==after
assert {uid(t) for t in b.GetTracks() if t.GetNetname()==signal}==now.keys()
# Sensitivity only, using the local VBUS-DET-THRESHOLD-WINDOW hypotheses.
# Extreme levels and highest Rth are deliberately combined independently.
def screen(leak_uA):
    corners=list(product([98350,101650],[983500,1016500],[-leak_uA*1e-6,leak_uA*1e-6]))
    def span(rails):
        levels=[v*y/(x+y)-i*x*y/(x+y) for x,y,i in corners for v in rails]
        return min(levels),max(levels)
    hi=span([3.135,3.465])
    lo=span([0])
    rth=max(x*y/(x+y) for x,y,i in corners)
    res=dict(leak_uA=leak_uA,upper_margin_mV=1000*(hi[0]-2.7),lower_margin_mV=1000*(.8-lo[1]),
             high_V=hi,low_V=lo,max_Rth_ohm=rth,clamped_at_0V_max_uA=3.465e6/98350)
    if hi[0]<=2.7 or lo[1]>=.8:return dict(res,crosses_both=False)
    rise=rth*math.log((hi[0]-lo[0])/(hi[0]-2.7))
    fall=rth*math.log((hi[1]-lo[1])/(.8-lo[1]))
    data=[dict(added_pF=c,rise_us=rise*(126520+c)*1e-6,fall_us=fall*(126520+c)*1e-6) for c in [0,5,50]]
    budgets=[dict(window_ms=t,added_pF=t*1e9/max(rise,fall)-126520) for t in [20,50,100]]
    return dict(res,crosses_both=True,step=data,budget=budgets)
models=[screen(i) for i in [0,1,5]]
assert models[1]['budget'][0]['added_pF']<0<models[1]['budget'][1]['added_pF'] and not models[2]['crosses_both']
result=dict(sha256=sha(dst),parent=sha(src),ordered_path=order,length_um_by_layer=dict(lengths),
            length_um=sum(lengths.values()),width_um=200,via_diameter_and_drill_um=[450,200],
            single_interruptions_restore_parent=len(breaks),still_joined=len(order)-len(breaks),all_restored=True,
            pad_nets=expected,values=bom,original_tracks=sorted(old),conditional_step_model=models,
            assumed_VIH_V=2.7,assumed_VIL_V=.8,max_C1503_nF=126.5,fixed_pF=20,
            model_only=True,parasitics_extracted=False)
save(dst.parent/'percorso.json',result)
print('P14',lengths,len(breaks),len(order),models[1],flush=True)
