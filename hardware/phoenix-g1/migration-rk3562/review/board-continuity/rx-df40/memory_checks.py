"""Reopen the DDR, eMMC, switch and bypass branches independently of the edit list."""
from check_c1643_banco import *
edit=read(W/'route.json')
r=read(ROOT/edit['source']/'route.json')
src=ROOT/r['source']/NAME
dst=ROOT/edit['stage']/NAME
assert sha(ROOT/edit['source']/NAME)==edit['sha256']
assert r['source']=='p14-divisore' and r['stage']==edit['source']=='npu-sotto-emmc'
assert edit['joins']==[['U1.Y25','J3.26']]
a,b=load(src),load(dst)
layers=[pcb.F_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu,pcb.B_Cu]
def via(t):return isinstance(t,pcb.PCB_VIA)
def flashes(t):return [i for i,l in enumerate(layers) if t.FlashLayer(l)]
def spec(t):
    if via(t):return (tuple(t.GetPosition()),t.GetWidth(pcb.F_Cu),t.GetDrillValue(),flashes(t))
    return (t.GetWidth(),layers.index(t.GetLayer()),tuple(t.GetStart()),tuple(t.GetEnd()))
def pads(br):return {p.GetParentFootprint().GetReference()+'.'+p.GetNumber():p for p in br.GetPads()}
pa,pb=pads(a),pads(b)
old,now=[{uid(t):t for t in br.GetTracks()} for br in (a,b)]
def lengths(table,net):
    return [math.fsum(t.GetLength()/1000 for t in table.values() if t.GetNetname()==net and not via(t) and t.GetLayer()==l) for l in layers]
assert sha(src)==r['sha256']
assert sha(dst)==read(dst.parent/'verifica.json')['sha256']
c=load(ROOT/'overlay'/NAME)
def one(table,key):
    t,=[v for i,v in table.items() if i.startswith(key)]
    return t
def subset(table,condition):
    return {i:spec(t) for i,t in table.items() if condition(t)}
def position(p):return tuple(p.GetPosition())
def line(net):
    return lambda t:t.GetNetname()==net
pairs=[['U8001.A3','R8001.2'],['U8001.A3','U1.J25'],['U8001.M6','R8004.2'],
    ['U1.M25','R8004.1'],['U8001.M5','R8002.2'],['U8001.H5','R8005.1'],
    ['U8001.K5','R8003.2'],['U2.J2','U1.A10'],['U2.U12','L405.2'],['U1.L1','R1801.1'],
    ['C445.1','L405.2'],['C468.1','U4.6'],['U4.4','U4.10'],['U4.4','U4.11'],
    ['U4.9','L402.1'],['C445.2','C468.2']]
for board in a,b,c:
    assert native_pairs(board,pairs)==len(pairs)
    group=islands(board)
    assert not any(uid(pb['U8001.M5']) in g and uid(pb['U1.M26']) in g for g in group)
assert pa.keys()==pb.keys()
transparent={'4c5b1e0f':[0,1,4,5],'3ef459e2':[0,5]}
unflashed={}
for key,ls in transparent.items():
    u,v=one(old,key),one(now,key)
    assert uid(u)==uid(v) and spec(u)[:-1]==spec(v)[:-1]
    assert flashes(u)==list(range(6)) and flashes(v)==ls
    assert v.Padstack().UnconnectedLayerMode()==pcb.UNCONNECTED_LAYER_MODE_REMOVE_EXCEPT_START_AND_END
    unflashed[uid(u)]=dict(net=v.GetNetname(),at_nm=position(u),before=flashes(u),after=flashes(v))
def ddr(t):
    return t.GetNetname().startswith('LPDDR4_') and t.GetNetname()!='LPDDR4_A1_A' and not uid(t).startswith('3ef459e2')
other=subset(old,ddr)
assert other==subset(now,ddr) and len(other)>100
a1='LPDDR4_A1_A'
fixed=lambda t:line(a1)(t) and (via(t) or t.GetLayer()!=pcb.In3_Cu)
assert subset(old,fixed)==subset(now,fixed) and len(subset(old,fixed))==4
def check_chain(table,net,layer,first,last):
    idx={i:t for i,t in table.items() if not via(t) and t.GetNetname()==net and t.GetLayer()==layers[layer]}
    start=position(one(table,first))
    end=position(one(table,last))
    count=0
    while idx:
        part,=[t for t in idx.values() if start in (tuple(t.GetStart()),tuple(t.GetEnd()))]
        assert part.GetWidth()==200000 and part.GetLength()>0
        start=tuple(part.GetEnd()) if tuple(part.GetStart())==start else tuple(part.GetStart())
        del idx[uid(part)]
        count+=1
    assert start==end
    return count
for table in old,now:
    assert check_chain(table,a1,3,'35abb989','1bb9eb94')>10
    assert check_chain(table,'EMMC_D0',2,'d7baf347','8574f52a')>2
    assert check_chain(table,'EMMC_D0',3,'d7baf347','d68483ba')>2
nets=[a1,'EMMC_CLK','SOC_EMMC_CLK','EMMC_D0','EMMC_CMD','EMMC_STRB','EMMC_RESET_N',
      'PMIC_SW2','RESET_N','+3V3_SYS','+1V1_LPDDR4','VCCA1V8_IMAGE','VCCA_1V8','+1V8_SYS']
metrics={}
for n in nets:
    before,after=lengths(old,n),lengths(now,n)
    metrics[n]=dict(before=before,after=after,delta=[y-x for x,y in zip(before,after)],total_delta=math.fsum(after)-math.fsum(before))
assert abs(metrics[a1]['total_delta'])<.0001
for n in ['EMMC_CLK','SOC_EMMC_CLK','EMMC_D1','EMMC_D2','EMMC_D3','EMMC_D4','EMMC_D5','EMMC_D6','EMMC_D7','EMMC_VDDI']:
    assert subset(old,line(n))==subset(now,line(n)),n
for key in 'R8004.1 R8004.2 R8001.2 U1.J25 U1.M25 U1.M26 U1.A10 U2.J2'.split():
    assert position(pa[key])==position(pb[key])
keys=sorted(k for k in pb if k.startswith('U8001.'))
assert len(keys)==153 and len({uid(pb[k]) for k in keys})==153
for k in keys:
    assert uid(pa[k])==uid(pb[k]) and pa[k].GetNetname()==pb[k].GetNetname()
    assert pa[k].GetSize()==pb[k].GetSize() and pb[k].GetSize().x==pb[k].GetSize().y==250000
    assert all(p.IsOnLayer(pcb.B_Cu) and not p.IsOnLayer(pcb.F_Cu) for p in (pa[k],pb[k]))
    assert pa[k].GetShape()==pb[k].GetShape()==pcb.PAD_SHAPE_CIRCLE
f=b.FindFootprintByReference('U8001')
assert abs(f.GetOrientationDegrees()+1.2)<1e-8 and position(f)==(37952715,9000813)
assert position(pa['U8001.M6'])==(37250000,6750000) and position(pb['U8001.M6'])==(37250000,6735600)
window=read(dst.parent/'margini.json')['returns']['M6_window']['minimum_um']
assert window>2
def entry(table,pm,k):
    obj=pm[k]
    pt=position(obj)
    n=obj.GetNetname()
    ds=sorted((math.dist(pt,tuple(q))/1000,i,tuple(q),t.GetWidth()/1000)
        for i,t in table.items() if not via(t) and t.GetNetname()==n and obj.IsOnLayer(t.GetLayer())
        for q in (t.GetStart(),t.GetEnd()))
    d,i,q,w=ds[0]
    assert obj.HitTest(pcb.VECTOR2I(*q)),(k,d,i)
    return dict(pad_center_nm=pt,end_nm=q,distance_um=d,stroke=i,width_um=w,
                radial_margin_to_center_um=min(obj.GetSize().x,obj.GetSize().y)/2000-d)
contacts={k:[entry(old,pa,k),entry(now,pb,k)] for k in
          'U8001.A3 U8001.M5 U8001.M6 U8001.H5 U8001.K5 C445.1 C445.2 C468.1 C468.2'.split()}
assert contacts['U8001.M6'][1]['radial_margin_to_center_um']>=110.5
assert pb['C445.1'].IsOnLayer(pcb.B_Cu) and pb['C468.1'].IsOnLayer(pcb.F_Cu)
d0=metrics['EMMC_D0']['delta']
assert d0[0]==0 and 521<d0[2]<522 and -59<d0[3]<-58 and -7<d0[5]<-6
assert spec(one(now,'c5e62fcb'))==spec(one(old,'c5e62fcb'))
assert all(spec(one(old,k))==spec(one(now,k)) for k in ('8574f52a','d68483ba'))
assert sum(via(t) and t.GetNetname()=='EMMC_D0' for t in now.values())==3
assert {t.GetWidth() for t in now.values() if not via(t) and t.GetNetname()=='EMMC_D0'}=={200000}
sw2=metrics['PMIC_SW2']['total_delta']
assert 46<sw2<47 and metrics['RESET_N']['total_delta']<0
def widths(table,n):
    return sorted(set(t.GetWidth()/1000 for t in table.values() if not via(t) and t.GetNetname()==n))
assert widths(now,'PMIC_SW2')==widths(old,'PMIC_SW2')
for i,t in now.items():
    if t.GetNetname() in ['PMIC_SW2','+3V3_SYS'] and not via(t) and i not in old:assert t.GetWidth()>=200000
t,v=one(now,'21c5ea38'),one(now,'f7b8a71e')
assert t.GetNetname()==v.GetNetname()=='+1V1_LPDDR4' and t.GetWidth()==600000 and v.GetWidth(pcb.F_Cu)==450000
cover=(t.GetWidth()-v.GetWidth(pcb.F_Cu))/2000-math.dist(tuple(t.GetEnd()),position(v))/1000
assert cover==31
for k in ('7cf78ba6','b9a55964'):assert spec(one(now,k))==spec(one(old,k))
report=dict(sha256=sha(dst),parent=sha(src),confirmed_pairs=pairs,also_on_USB=True,
    other_fixed_DDR_items=len(other),unchanged_A1_vias_and_front=sorted(subset(old,fixed)),
    layer_order=[b.GetLayerName(l) for l in layers],lengths_um=metrics,unused_inner_lands=unflashed,
    memory_balls=len(keys),U8001_angle_deg=f.GetOrientationDegrees(),U8001_center_nm=position(f),
    M6_window_minimum_um=window,contacts=contacts,EMMC_CMD_host_open=True,
    D0_data_strokes_delta_um=d0[3]+d0[5],D0_pullup_strokes_delta_um=d0[2],clock_unchanged=True,
    PMIC_SW2_widths_um=widths(now,'PMIC_SW2'),plus1V1_radial_surplus_um=cover)
save(dst.parent/'memoria.json',report)
print('U8001',len(keys),'A1',metrics[a1]['total_delta'],'D0',d0,'SW2',sw2,flush=True)
