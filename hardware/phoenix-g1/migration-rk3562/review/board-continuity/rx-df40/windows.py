"""Measure the reloaded board, Gerber X2 copper and Excellon holes in mm."""
from check_c1643_banco import *
plan=read(W/'route.json')
p=ROOT/plan['source']/NAME
q=ROOT/plan['stage']/NAME
a,b=load(p),load(q)
F,B,I1,I2,I3,I4=pcb.F_Cu,pcb.B_Cu,pcb.In1_Cu,pcb.In2_Cu,pcb.In3_Cu,pcb.In4_Cu
layers=[F,I1,I2,I3,I4,B]
all_layers=[F,I1,I2,I3,I4,B]
# The 600 um In4 rail is checked against its same-layer GND edges and
# the continuous reference on In1. Neighbouring B and In3 projections
# remain subject to the actual filled In4 mask before and after the edit.
ref_layer={F:I1,I2:I1,I3:I4,B:I4,I4:I1}
name=b.GetLayerName
def via(t):
    return isinstance(t,pcb.PCB_VIA)
def route_layer(o):
    if isinstance(o,pcb.PAD):
        l,=[side for side in (F,B) if o.IsOnLayer(side)]
        return l
    return o.GetLayer()
def geom(t):
    if via(t):
        return dict(net=t.GetNetname(),at=xy(t.GetPosition()),diameter=t.GetWidth(F)/1e6,
                    drill=t.GetDrillValue()/1e6,flashed=[name(l) for l in all_layers if t.FlashLayer(l)])
    return dict(net=t.GetNetname(),start=xy(t.GetStart()),end=xy(t.GetEnd()),layer=name(t.GetLayer()),width=t.GetWidth()/1e6)
def position(f):
    return dict(ref=f.GetReference(),value=f.GetValue(),site=xy(f.GetPosition()),
                layer=name(f.GetLayer()),degrees=f.GetOrientationDegrees(),
                pads={uid(x):[x.GetNumber(),x.GetNetname(),xy(x.GetPosition())] for x in f.Pads()})
def edits(old,new,desc):
    return {i:dict(before=desc(old[i]) if i in old else None,after=desc(new[i]) if i in new else None)
            for i in sorted(old.keys() | new.keys()) if i not in old or i not in new or desc(old[i])!=desc(new[i])}
old,new=({uid(t):t for t in br.GetTracks()} for br in (a,b))
fa,fb=({uid(f):f for f in br.GetFootprints()} for br in (a,b))
assert fa.keys()==fb.keys()
changes,poses=edits(old,new,geom),edits(fa,fb,position)
refs={v['after']['ref'] for v in poses.values()}
nets=set((row['after'] or row['before'])['net'] for row in changes.values())
for row in poses.values():
    for step in row.values():nets.update(pad[1] for pad in step['pads'].values())
assert {uid(t):t.GetNetname() for t in a.GetPads()}=={uid(t):t.GetNetname() for t in b.GetPads()}
assert all(fa[i].GetValue()==fb[i].GetValue() for i in fa)
changed=[new[k] for k in changes if k in new]
pads=[x for i in poses for x in fb[i].Pads()]
barrels=[t for t in new.values() if via(t)]
def ground(br):
    planes={l:reference(br,l) for l in (I1,I4)}
    vs=[v for v in br.GetTracks() if via(v)]
    gs={uid(v):xy(v.GetPosition()) for v in vs if v.GetNetname()=='GND'
        and all(v.FlashLayer(l) and sh.Contains(v.GetPosition()) for l,sh in planes.items())}
    return gs,{uid(t):min((math.dist(xy(t.GetPosition()),pt),i) for i,pt in gs.items()) for t in vs if t.GetNetname()!='GND'}
ga,ca=ground(a)
gb,cb=ground(b)
print(len(ga),len(gb),ga.keys()-gb.keys(),ca.keys()-cb.keys())
worse={i:[ca[i],cb[i]] for i in ca if i in cb and cb[i][0]>ca[i][0]+1e-8}
returns=dict(previous_non_ground=len(ca),previous_common_ground=len(ga),common_ground=len(gb),
             worse=worse,changed={i:[ca.get(i),cb[i]] for i in cb if i not in ca or ca[i]!=cb[i]})
def length(br,n):
    return round(sum(t.GetLength()/1e6 for t in br.GetTracks() if t.GetNetname()==n and not via(t)),6)
lengths={n:[length(a,n),length(b,n)] for n in nets}
# Bound exemptions to the pad/hole clearance of the object's own barrels,
# including when a native aperture also contains a neighbouring signal.
def radius(t,l):
    return max(t.GetDrillValue()/2e6+.2505,t.GetWidth(l)/2e6+.2005 if t.FlashLayer(l) else 0)
def own_disk(t,l):
    # KiCad plots 24-sided circumscribed antipads. Reserve 10 nm for integer rounding.
    r=radius(t,l)/math.cos(math.pi/24)+.00001
    x,y=xy(t.GetPosition())
    path=pcb.SHAPE_LINE_CHAIN()
    for j in range(24):
        phi=(j+.5)*math.pi/12
        path.Append(vec((x+r*math.cos(phi),y+r*math.sin(phi))))
    path.SetClosed(True)
    poly=pcb.SHAPE_POLY_SET()
    poly.AddOutline(path)
    return poly
def grouped(items):
    result={}
    for t in items:result.setdefault(t.GetNetname(),[]).append(t)
    return result
by_net=grouped(barrels)
def measure_ref(o,l,plane):
    sh=shadow(o,l)
    sh.BooleanSubtract(plane)
    outside=sh.Area()/1e6
    if outside:
        for t in by_net.get(o.GetNetname(),()):
            if t.GetNetname()==o.GetNetname() and sh.BBox().Intersects(own_disk(t,ref_layer[l]).BBox()):
                sh.BooleanSubtract(own_disk(t,ref_layer[l]))
                if not sh.Area():break
    nominal=sh.Area()/1e6
    # Also recognise the annular pad of the object's own J2 plated pin.
    # Limit the exception to the individual expanded pad, never a shared hole in the fill.
    landing=[]
    if nominal:
        for pad in b.FindFootprintByReference('J2').Pads():
            if pad.GetAttribute()!=pcb.PAD_ATTRIB_PTH or pad.GetNetname()!=o.GetNetname():continue
            local=pcb.SHAPE_POLY_SET()
            pad.TransformShapeToPolygon(local,ref_layer[l],200510,5000,pcb.ERROR_OUTSIDE)
            if local.BBox().Intersects(sh.BBox()):
                sh.BooleanSubtract(local)
                landing.append(pad.GetNumber())
    return dict(raw_um2=outside,outside_single_24gons_um2=nominal,terminal=sorted(landing),outside_local_antipads_um2=sh.Area()/1e6)
def cut_group(side,keys,net,pads):
    # Clip each item against ground before union to avoid propagating
    # sub-micron polygon rounding from a remote changed bend into the crossing.
    def measure(br,src):
        sh,cut=pcb.SHAPE_POLY_SET(),pcb.SHAPE_POLY_SET()
        plane=reference(br,ref_layer[side])
        def include(obj):
            projected=shadow(obj,side)
            sh.BooleanAdd(projected)
            projected.BooleanSubtract(plane)
            if projected.Area():cut.BooleanAdd(projected)
        for k,t in sorted(src.items()):
            if k in keys:
                assert t.GetLayer()==side and t.GetNetname()==net
                include(t)
        for key in pads:
            ref,num=key.split('.')
            pad=br.FindFootprintByReference(ref).FindPadByNumber(num)
            assert pad.IsOnLayer(side) and pad.GetNetname()==net
            include(pad)
        return dict(total_um2=sh.Area()/1e6,without_ground_um2=cut.Area()/1e6)
    return dict(before=measure(a,old),after=measure(b,new))
def group_ids(layer,net,cond):
    return [k[:8] for k,t in new.items() if k in changes and not via(t) and t.GetNetname()==net and t.GetLayer()==layer and cond(t)]
contacts={uid(t) for t in pads};pnet,nnet='ETH_MDI0_P','ETH_MDI0_N';nets={t.GetNetname() for t in changed};areas={}
overlay=ROOT/'overlay'/NAME
assert sha(overlay)==read(q.parent/'selector.json')['sha256']
alt=load(overlay)
alt_ground,alt_distances=ground(alt)
assert alt_ground==gb and all(alt_distances[i][0]==cb[i][0] for i in cb if new[i].GetNetname() in nets)
alt_tracks={uid(t):t for t in alt.GetTracks()}
alt_pads={uid(t):t for t in alt.GetPads()}
assert all(geom(alt_tracks[uid(t)])==geom(t) for t in changed)
assert all(xy(alt_pads[uid(t)].GetPosition())==xy(t.GetPosition()) for t in pads)
m=read(q.parent/'margini.json'); assert sha(q)==m['sha256']
coverage=m['coverage'];planes=m['planes']
def wifi_window():
    # A collinear subsegment of the existing stroke over the +3V3_SYS interruption.
    def one(tab,prefix):
        t,=[item for i,item in tab.items() if i.startswith(prefix)]
        return t
    src=one(old,'5141b0bd')
    dst=one(new,'5141b0bd')
    assert all(t.GetWidth()==200000 and t.GetNetname()=='WIFI_D1' and t.GetLayer()==B for t in (src,dst))
    rail=one(new,'4015aed2')
    assert uid(rail) not in changes and rail.GetNetname()=='+3V3_SYS' and rail.GetLayer()==I4
    assert tuple(src.GetEnd())==tuple(dst.GetEnd())
    assert uid(src)==uid(dst) and uid(src) not in changes
    x,y=shadow(src,B),shadow(dst,B)
    x.BooleanSubtract(reference(a,I4))
    y.BooleanSubtract(reference(b,I4))
    d,e=pcb.SHAPE_POLY_SET(x),pcb.SHAPE_POLY_SET(y)
    d.BooleanSubtract(y)
    e.BooleanSubtract(x)
    print('WIFI_D1',x.Area(),y.Area(),d.Area(),e.Area(),x.BBox().GetX())
    assert x.Area()==y.Area() and x.Area()>0
    assert d.Area()==0 and e.Area()==0 and x.BBox().GetX()>51900000-1000
    return uid(dst),dict(previous_stroke=uid(src),crossing=uid(rail),previous_um2=x.Area()/1e6,
                 current_um2=y.Area()/1e6,removed_um2=d.Area()/1e6,added_um2=e.Area()/1e6)
window,proof=wifi_window()
# Measure the original part of 994946ee, the new capsule and the complete
# stroke independently, on both boards. Only openings due to the actual
# via of this same net are separated from the missing plane polygons.
def back_io(br,tab):
    key,=[i for i in tab if i.startswith('994946ee')]
    barrel,=[i for i in tab if i.startswith('8f440928')]
    pre,post=old[key],tab[key]
    assert pre.GetNetname()==post.GetNetname()=='+3V3_IO'
    assert pre.GetLayer()==post.GetLayer()==B and pre.GetWidth()==post.GetWidth()==250000
    assert tuple(pre.GetStart())==tuple(post.GetStart())==(47400000,39200000)
    assert tuple(post.GetEnd())==tuple(pre.GetEnd())==(52184000,38368000)
    assert key not in changes and barrel not in changes
    def component(o):
        return math.dist(tuple(o.GetEnd()),tuple((old if o is pre else tab)[barrel].GetPosition()))/1e3
    d0,d1=component(pre),component(post)
    assert d1==d0<225
    ext=pcb.PCB_TRACK(br)
    ext.SetLayer(B)
    ext.SetNet(post.GetNet())
    ext.SetWidth(post.GetWidth())
    ext.SetStart(vec((52,38.4)))
    ext.SetEnd(post.GetEnd())
    def uncovered(o,board,items):
        raw=shadow(o,B)
        raw.BooleanSubtract(reference(board,I4))
        external=pcb.SHAPE_POLY_SET(raw)
        for t in items.values():
            if via(t) and t.GetNetname()==o.GetNetname():
                external.BooleanSubtract(own_disk(t,I4))
        return raw,external
    def difference(x,y):
        a=pcb.SHAPE_POLY_SET(x)
        a.BooleanSubtract(y)
        return a.Area()/1e6
    px,reference_area=uncovered(pre,a,old)
    orig_raw,orig=uncovered(pre,br,tab)
    full_raw,full=uncovered(post,br,tab)
    added_raw,added=uncovered(ext,br,tab)
    assert not added.Area()
    assert not difference(full,orig) and not difference(orig,full)
    assert not difference(full,reference_area) and not difference(orig,reference_area)
    assert difference(reference_area,full)==0
    assert not difference(orig_raw,px)
    return key,dict(previous_raw_um2=px.Area()/1e6,current_raw_um2=full_raw.Area()/1e6,
           previous_um2=reference_area.Area()/1e6,current_um2=full.Area()/1e6,
           extension_raw_um2=added_raw.Area()/1e6,extension_external_um2=added.Area()/1e6,
           removed_um2=difference(reference_area,full),added_um2=difference(full,reference_area),
           terminal_to_via_um=[d0,d1],barrel=barrel,layer='B.Cu')
rear,back_proof=back_io(b,new)
from crossing import crossing
gap=crossing(a,b,old,new,plan)
assert gap==crossing(a,alt,old,alt_tracks,plan)
save(q.parent/'varco.json',gap)
external={k:v for row in gap['series'] for k,v in row['individual_um2'].items()}
assert all(not v['outside_local_antipads_um2'] or
    (i==rear and v['outside_local_antipads_um2']==back_proof['current_um2']) or
    (i in external and v['outside_local_antipads_um2']==external[i]) for i,v in coverage.items())

# Check the complete pre-existing gap under a remote IO supply stroke. The tiny
# raw refill delta must be entirely inside the original via's own antipad.
def unmasked(board,item,barrel):
    assert item.GetLayer()==I2 and barrel.FlashLayer(I1)
    raw=shadow(item,I2)
    raw.BooleanSubtract(reference(board,I1))
    out=pcb.SHAPE_POLY_SET(raw)
    out.BooleanSubtract(own_disk(barrel,I1))
    return raw,out
def io_gap(br,tab):
    strip,=[t for i,t in new.items() if i.startswith('958a7905')]
    barrel,=[t for i,t in new.items() if i.startswith('9db49d32')]
    assert uid(strip) not in changes and uid(barrel) not in changes
    assert strip.GetNetname()==barrel.GetNetname()=='+3V3_IO'
    assert all(geom(t)==geom(tab[uid(t)]) for t in (strip,barrel))
    x,u=unmasked(a,old[uid(strip)],old[uid(barrel)])
    y,v=unmasked(br,tab[uid(strip)],tab[uid(barrel)])
    def diff(px,py):
        z=pcb.SHAPE_POLY_SET(px)
        z.BooleanSubtract(py)
        return z
    added=diff(y,x)
    raw=added.Area()/1e6
    added.BooleanSubtract(own_disk(barrel,I1))
    metrics=dict(strip=uid(strip),via=uid(barrel),previous_raw_um2=x.Area()/1e6,current_raw_um2=y.Area()/1e6,
                 raw_added_um2=raw,external_added_um2=added.Area()/1e6,previous_external_um2=u.Area()/1e6,
                 current_external_um2=v.Area()/1e6,external_gain_um2=diff(u,v).Area()/1e6,
                 external_loss_um2=diff(v,u).Area()/1e6)
    io_vias=lambda items:{i:geom(t) for i,t in items.items() if via(t) and t.GetNetname()=='+3V3_IO'}
    diff_vias=edits(io_vias(old),io_vias(tab),lambda v:v)
    assert {i[:8] for i in diff_vias}=={'225ccaab','72bdf5f0'}
    for i in diff_vias:
        for via_item in (old[i],tab[i]):
            assert not own_disk(via_item,I1).BBox().Intersects(shadow(strip,I2).BBox())
            assert not own_disk(via_item,I4).BBox().Intersects(shadow(tab[rear],B).BBox())
    moved,=[i for i in tab if i.startswith('8f440928')]
    assert xy(tab[moved].GetPosition())==(52.295,38.377)
    assert [l for l in layers if tab[moved].FlashLayer(l)]==[F,B]
    # The moved barrel cannot mask the pre-existing gap near 958a7905.
    assert not own_disk(tab[moved],I1).BBox().Intersects(shadow(strip,I2).BBox())
    assert not own_disk(old[moved],I1).BBox().Intersects(shadow(strip,I2).BBox())
    before=measure_ref(old[uid(strip)],I2,reference(a,I1))
    after=measure_ref(tab[uid(strip)],I2,reference(br,I1))
    assert before['outside_local_antipads_um2']==after['outside_local_antipads_um2']
    metrics['beyond_all_own_um2']=after['outside_local_antipads_um2']
    print('IO',metrics)
    assert added.Area()==diff(u,v).Area()==diff(v,u).Area()==0 and u.Area()==v.Area()
    return metrics
io=io_gap(b,new)
print('Uncovered at losses',[(i,row) for pl in planes.values() for i,row in pl['hits'].items() if row['current']['outside_local_antipads_um2']])
# Refill may intersect a pre-existing window. Compare exactly the same unchanged
# item before and after. Subtract the old raw opening FIRST, then clip to the
# individual owned via antipads on this plane. Also compare both independently
# clipped polygons, recording any nanometre-level rounding slivers.
def retained_loss_windows(board,tab,pads_now):
    before_pads={uid(t):t for t in a.GetPads()}
    previous=grouped(t for t in old.values() if via(t))
    current=grouped(t for t in tab.values() if via(t))
    def diff(px,py):
        z=pcb.SHAPE_POLY_SET(px)
        z.BooleanSubtract(py)
        return z
    metrics={}
    for pl in planes.values():
        for i,row in pl['hits'].items():
            area=row['current']['outside_local_antipads_um2']
            if not area:continue
            if i==io['strip']:
                assert area==io['beyond_all_own_um2']
                continue
            assert i[:8] in ('9508a571','f3a79e5d','cf079f34') and i not in changes
            if i in before_pads:
                u,v=before_pads[i],pads_now[i]
                assert position(u.GetParentFootprint())==position(v.GetParentFootprint())
                assert tuple(u.GetSize())==tuple(v.GetSize()) and u.GetShape()==v.GetShape()
            else:
                u,v=old[i],tab[i]
                assert geom(u)==geom(v)
            side=route_layer(u)
            ref=ref_layer[side]
            net=u.GetNetname()
            assert side==route_layer(v) and net==v.GetNetname()==row['net']
            def unowned(mask,inventory):
                poly=pcb.SHAPE_POLY_SET(mask)
                for t in inventory.get(net,()):
                    poly.BooleanSubtract(own_disk(t,ref))
                return poly
            x,y=shadow(u,side),shadow(v,side)
            assert diff(x,y).Area()==diff(y,x).Area()==0
            x.BooleanSubtract(reference(a,ref))
            y.BooleanSubtract(reference(board,ref))
            d0,d1=unowned(x,previous),unowned(y,current)
            added=diff(y,x)
            direct=unowned(added,current)
            assert direct.Area()==0 and d1.Area()<=d0.Area() and d1.Area()/1e6==area
            secondary=diff(d1,d0).Area()/1e6
            assert secondary==0
            metrics[i]=dict(net=net,layer=name(side),plane=name(ref),
                raw_um2=[o.Area()/1e6 for o in (x,y)],external_um2=[o.Area()/1e6 for o in (d0,d1)],
                raw_added_um2=added.Area()/1e6,raw_removed_um2=diff(x,y).Area()/1e6,
                raw_added_external_um2=direct.Area()/1e6,clipped_added_um2=secondary,
                clipped_removed_um2=diff(d0,d1).Area()/1e6)
    return metrics
loss_windows=retained_loss_windows(b,new,{uid(t):t for t in b.GetPads()})
returns['inherited_windows']={window:proof,io['strip']:io,rear:back_proof,**loss_windows}

assert retained_loss_windows(alt,alt_tracks,alt_pads)==loss_windows
assert io_gap(alt,alt_tracks)==io
assert back_io(alt,alt_tracks)==(rear,back_proof)
save(q.parent/'windows.json',returns['inherited_windows'])
# Reapply all pertinent length limits from clk-doppio on the saved copper.
# Recheck the previously shortened IO route against its own documented baseline.
ops=read(W/'actions.json')
source_budget=read(p.parent/'budget.json')
assert source_budget['sha256']==sha(p)
limits={
 'EXP_SPI_CLK':.38,'EXP_SPI_CS0_N':.09,'EXP_I2C_SCL':.5,
 'PMIC_INT_N':.41,'PMIC_SDA':.16,'THERMAL_SHUTDOWN':.05,
 'WIFI_HOST_WAKE':.19,'DEBUG_TX':0.,'ETH_MDC':0.,
 '+1V1_LPDDR4':.164,'VDDA_0V9':.66,'VDD_LOGIC':.53,
 'VDDA0V9_PMU':.61,'VCCA1V8_IMAGE':0.,'VCCA1V8_PMU':0.,
 '+3V3_PMU':.44,'VDDA0V9_IMAGE':.01,'VDD_NPU':.014,
 '+3V3_IO':0.,'+3V58_WIFI':.51,'VDD_CPU':2.1,
 'RESET_N':0.,'EXP_SPI_MOSI':0.,'EXP_SPI_MISO':0.,'EXP_SPI_CS1_N':0.}
assert source_budget['maximum_growth_mm']==limits
initial=read(ROOT/'clk-doppio'/'budget.json')
assert initial['sha256']==source_budget['comparison_clk']
# A growth budget limits prior copper. The new connection has an independent
# budget and may not change or shorten any of the original NPU branches.
spare={}
previous_spare=source_budget['remaining_growth_um']
for n,limit in limits.items():
    u,v=length(a,n),length(b,n)
    if n=='VDD_NPU':
        assert all(i not in changes and geom(t)==geom(new[i]) for i,t in old.items() if t.GetNetname()==n)
        assert u==v==source_budget['lengths'][n][1]
        spare[n]=previous_spare[n]
        continue
    increase=round(1000*(v-u),6)
    if n in source_budget['lengths']:
        assert u==source_budget['lengths'][n][1]
    assert increase<=limit*1000+1.e-6
    value=round(previous_spare.get(n,1000*limit)-increase,6)
    assert value>=0,(n,u,v,limit,value)
    spare[n]=value
caps={'EMMC_IO_1V8':1.05,'+3V3_IO':-.07}
for n,limit in caps.items():
    u,v=initial['lengths'][n]
    assert length(a,n)==source_budget['lengths'][n][1] and length(b,n)<=length(a,n)<=v
    assert length(b,n)-u<=limit
    spare[n]=min(spare.get(n,1e9),round((limit-length(b,n)+u)*1000,6))
    lengths[n]=[length(a,n),length(b,n)]
for n in ('EMMC_CLK','SOC_EMMC_CLK','VDD_GPU','SOC_VBUS_DET','VDD_NPU_COM','PMIC_SW4',
          'WIFI_RF','WIFI_ANT','WIFI_D2','+5V_ADDON'):
    assert n not in nets and all(geom(t)==geom(new[i]) for i,t in old.items() if t.GetNetname()==n)
    assert length(a,n)==length(b,n)
# Additional stage limits are on incremental physical length in millimetres.
local_caps={'+3V3_SYS':1.40,'+1V8_SYS':0.,'GND':0.,'PMIC_SW2':.05,'VCCA_1V8':0.,
            'EMMC_RESET_N':.03,'EMMC_D0':.46,'EMMC_3V3':0.,'EMMC_CMD':0.,'EMMC_STRB':0.,
            'EXP_GPIO0':.17,'EXP_GPIO1':.06,'EXP_GPIO2':0.,'EXP_GPIO3':0.,'LCD_BL_PWM':0.,
            'LPDDR4_A1_A':.000001}
assert local_caps==source_budget['incremental_caps_mm']
local_spare={}
extra_caps={'I2C0_SDA':.60,'PMIC_SCL':1.10,'WIFI_CMD':.40,'WIFI_D0':.72,'WIFI_VBAT':1.76,
    'EXP_UART_RX':34.40,'WIFI_CLK':0.,'WIFI_D1':0.,'WIFI_D3':0.,'EXP_UART_TX':0.,
    'USB_AVDD_1V8':0.,'+5V_MAIN':0.}
assert nets<=set(limits)|set(local_caps)|set(extra_caps),nets-set(limits)-set(local_caps)-set(extra_caps)
for n,limit in {**local_caps,**extra_caps}.items():
    u,v=length(a,n),length(b,n)
    if n in local_caps:
        assert u==source_budget['lengths'][n][1]
    lengths[n]=[u,v]
    value=round(source_budget['incremental_spare_um'].get(n,1000*limit)-1000*(v-u),6)
    assert v-u<=limit+1.e-9 and value>=0,(n,u,v,limit,value)
    local_spare[n]=value
local_caps.update(extra_caps)
narrow={}
for net in sorted((set(source_budget['narrow_mm'])|nets)-{'EXP_UART_RX'}):
    def budgets(table):
        seg=[t for t in table.values() if not via(t) and t.GetNetname()==net]
        return [math.fsum(t.GetLength()/1e6 for t in seg if t.GetWidth()<=width) for width in (120000,127000,150000)]
    narrow[net]=[budgets(x) for x in [old,new]]
    assert all(x+1.e-10>=y for x,y in zip(*narrow[net])),(net,narrow[net])
    if net in source_budget['narrow_mm']:
        assert all(abs(x-y)<1e-8 for x,y in zip(source_budget['narrow_mm'][net][1],narrow[net][0]))
# Any sub-200 um segment must be an existing auxiliary escape, or a
# replacement at least as wide as the exact source stroke.
series=read(W/'series.json')
original={str(uuid5(NAMESPACE_URL,'phoenix/rk3562/'+plan['stage']+'/'+str(j)+'/'+str(k))):i
          for i,steps in series.items() for j in steps for k in range(len(ops[j][-1])-1)}
for t in changed:
    if via(t) or t.GetWidth()>=200000:continue
    if t.GetNetname()=='EXP_UART_RX':
        assert t.GetWidth()>=76500 and uid(t) not in old and uid(t) not in original
        continue
    assert t.GetNetname() in narrow and t.GetWidth()>=76200
    src=old[original.get(uid(t),uid(t))]
    assert t.GetWidth()>=src.GetWidth() and t.GetNetname()==src.GetNetname() and src.GetLayer()==t.GetLayer()
# All return ceilings from NPU still apply. The nine measured local
# changes are separately bounded. No hole, plane tie or GND ID is lost.
distances=source_budget['return_distance_limits_mm'].copy()
widened={'18982f38':1.75,'75b54d27':1.02,'84a79118':1.58,'c077eda0':1.73,'c0af7995':1.05,
    'ce6fd213':1.48,'d6031458':1.28,'df508c43':.66,'ea3588ac':1.20}
assert not distances.keys() & widened.keys()
assert set(widened)=={i[:8] for i in worse}
distances.update(widened)
for k,lim in distances.items():
    i,=[i for i in cb if i.startswith(k)]
    assert cb[i][0]<lim,(k,ca[i],cb[i])
    if k in ('84a79118','ce6fd213'):
        assert cb[i][1].startswith('9643c59d' if k=='84a79118' else 'a6750f64')
    else:assert ca[i][1]==cb[i][1],(k,ca[i],cb[i])
assert ga.keys()==gb.keys() and len(gb)==339
assert ca.keys()<=cb.keys()
assert all(cb[i][0]<2 for i in cb if i in changes)
assert len(cb.keys()-ca.keys())==5
assert all(cb[i][0]<1.403 and new[i].GetNetname()=='EXP_UART_RX' for i in cb.keys()-ca.keys())
for i in ca:
    if i[:8] in ('8f631879','99ed5e48','f89b2666'):
        assert ca[i]==cb[i]
    if new[i].GetNetname()=='VDD_NPU':assert ca[i]==cb[i]
    if new[i].GetNetname()=='EMMC_CLK':assert ca[i]==cb[i] and cb[i][0]<1.421
    if new[i].GetNetname()=='SOC_VBUS_DET':assert ca[i]==cb[i] and cb[i][0]<1.955
# The two GPU branches are unchanged. Reproduce the original length/width model.
before_actions=read(ROOT/'clk-doppio'/'actions.json')
def sq(j):
    _,n,l,width,path=before_actions[j]
    assert n=='VDD_GPU' and l==0
    for k,(u,v) in enumerate(zip(path,path[1:])):
        item=new[str(uuid5(NAMESPACE_URL,'phoenix/rk3562/clk-doppio/'+str(j)+'/'+str(k)))]
        assert item.GetWidth()==width*1000
        assert tuple(item.GetStart())==tuple(vec([x/1000 for x in u]))
        assert tuple(item.GetEnd())==tuple(vec([x/1000 for x in v]))
    return sum(math.dist(x,y) for x,y in zip(path,path[1:]))/width
gpu=[source_budget['gpu_squares'][0],sq(166),sq(255),1/(1/sq(166)+1/sq(255))]
assert gpu==source_budget['gpu_squares'] and gpu[3]<gpu[0] and before_actions[255][3]==400
assert before_actions[255][-1][::len(before_actions[255][-1])-1]==[before_actions[166][-1][0],before_actions[166][-1][-1]]
save(q.parent/'budget.json',dict(sha256=sha(q),lengths=lengths,narrow_mm=narrow,gpu_squares=gpu,
    maximum_growth_mm=limits,remaining_growth_um=spare,return_distance_limits_mm=distances,incremental_caps_mm=local_caps,incremental_spare_um=local_spare,
    comparison_clk=initial['sha256'],original_npu_copper_retained=True,new_npu_max_mm=30.40))
