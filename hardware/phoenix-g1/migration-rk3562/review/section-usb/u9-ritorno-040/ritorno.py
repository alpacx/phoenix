"""Reproduce the scoped U9 ground return on a private copy of dm-a7-bordo."""
import math
import subprocess
from collections import Counter
from zipfile import ZipFile

import pcbnew as pcb

import artwork
import audit_u7
import copper_plot as plot
import coupon
import trial
import u9
from audit import plane_screen, selector_check
from audit_u7 import normalized, pad, signatures
from back import difference, ids, substitute
from coupon import NAME, key, new_id, sha, xy
from coupon_a7 import VIA as DM_VIA
from coupon_verify import counts, groups
from mechanical import immutable
from package import archive, encode
from run import LAYOUT, ROOT, cli, drc, export, load, read, write
from u7 import MANIFEST, PARENT
from verify_tx2 import drill_shapes, hole_gap

BASE, CUT, FINAL, INV = [ROOT / s for s in ('control','cut','combined','inverse')]
ENTRY = '926e61c7243b7e23cc838d88699718fdcc832981a949cd307c3354a69af0ce04'
BOX = (11.19,16.79,14.01,17.96)
VIA = u9.GND_VIA
BRIDGE = 'cd8627a9-1149-5121-8f5f-d25fbb138e05'
OLD = {
    '778dc429-f6c5-5ca4-aa71-730186656999': ((11.4,17.1),(12,17)),
    '01b69d23-3c32-41e4-9a96-bb01bd86077f': ((12,17),(12.75,17.75)),
    '43034247-3b01-496a-ac9b-1c778d5b1a53': ((12.75,17.75),(13.8,17.75)),
    '4c861d52-c6b7-40cb-ba26-9c70562b8b38': ((13,17.75),(13.8,17.75)),
    '8638e551-592d-4c27-98bb-d1be890d9ea3': ((13,17.73),(13,17.75)),
}
PATH = [(11.4,17.1),(11.85,17.1),(12.98,17.75),(13.8,17.75)]
LABELS = ['u9-ground-040-'+str(i) for i in range(len(PATH)-1)]
NEW = {new_id(label):(a,b) for label,a,b in zip(LABELS,PATH,PATH[1:])}
PINS = ('U9.3','U9.8','C1105.2')

def validate(board, routes, width):
    tracks = trial.objects(board)
    for uid,(a,b) in routes.items():
        t = tracks[uid]
        assert t.GetNetname()=='GND' and t.GetLayer()==pcb.F_Cu and t.GetWidth()==width
        assert xy(t.GetStart())==list(a) and xy(t.GetEnd())==list(b) and trial.bounds(t,BOX)
    assert xy(tracks[VIA].GetPosition())==list(PATH[-1]) and tracks[VIA].GetNetname()=='GND'
    assert xy(pad(board,'U9.8').GetPosition())==list(PATH[0])
    assert pad(board,'C1105.2').HitTest(coupon.point(*PATH[-2]))
    assert tracks[BRIDGE].GetNetname()=='GND'

def snapshot(src,dst,remove,plan):
    board=u9.before(src,dst,remove,plan)
    data=read(dst/'before.json')
    # PAD.GetLayer() is ambiguous for a multilayer pad or a flipped footprint.
    # Include the fixed bridge and its remote pin as interface witnesses.
    for land in board.GetPads():
        uid=key(land)
        if uid not in data['objects']:
            continue
        row=data['objects'][uid]
        row.pop('layer',None)
        row['copper_layers']=[board.GetLayerName(layer) for layer in board.GetEnabledLayers().CuStack()
                              if land.IsOnLayer(layer)]
    data['fixed_contacts']={pin:dict(uuid=key(pad(board,pin)),xy_mm=xy(pad(board,pin).GetPosition()),
                                     net=pad(board,pin).GetNetname()) for pin in PINS}
    data['bridge_record']=ids(src)[BRIDGE]
    write(dst/'before.json',data)
    return board

def edit(src,dst,remove,insert):
    plan = dict(remove=remove,insert=insert,width_added_mm=0.4 if insert else None,
                fixed_bridge=BRIDGE,fixed_PTH=VIA)
    b = snapshot(src,dst,remove.keys(),plan)
    if remove:
        validate(b,remove,200000)
    objects = trial.objects(b)
    assert not objects.keys() & insert.keys()
    for uid in remove:
        b.Delete(objects[uid])
    if insert:
        for label in LABELS:
            a,z = insert[new_id(label)]
            coupon.trace(b,label,'GND',pcb.F_Cu,.4,a,z)
        validate(b,insert,400000)
    pcb.SaveBoard(str(dst/NAME),b)
    drc(dst)
    assert difference(ids(src),ids(dst))==remove.keys()|insert.keys()

def inspect(folder, pairs, nets, reference, evidence):
    b = load(folder)
    cli('pcb','drc','--format','json','-o',folder/'reload.json',folder/NAME)
    r = read(folder/'reload.json')
    fresh = read(folder/'drc.json')
    base = read(BASE/'drc.json')
    sig, opened = signatures(r),counts(r)
    assert sig==signatures(fresh) and opened==counts(fresh)
    assert all(r[k]==fresh[k]==base[k] for k in ('schematic_parity','ignored_checks'))
    assert immutable(folder/NAME)==immutable(BASE/NAME)
    assert all(sha(folder/f)==sha(BASE/f) for f in trial.FILES)
    part,failed = u9.partitions(b,pairs,reference)
    changed = {n for n in reference if part[n]!=reference[n]}
    pins = {k:key(pad(b,k)) for k in PINS}
    connected = {k:{key(o) for o in b.GetConnectivity().GetConnectedItems(pad(b,k))}
                 for k in (*PINS,'J1.A6','J1.A7','J1.B7')}
    assert key(pad(b,'U9.1')) in connected['J1.A6']
    assert all(DM_VIA in connected[k] for k in ('J1.A7','J1.B7'))
    assert key(pad(b,'J1.B7')) in connected['J1.A7'] and key(pad(b,'U9.2')) not in connected['J1.A7']
    assert BRIDGE in connected['U9.3'] and pins['U9.8'] in connected['U9.3']
    attached = {pin:dict(PTH=VIA in connected[pin],**{
        b.GetLayerName(layer):any(key(z) in connected[pin] and z.GetNetname()=='GND' and
            z.HasFilledPolysForLayer(layer) for z in b.Zones()) for layer in (pcb.In1_Cu,pcb.In4_Cu)})
        for pin in PINS}
    expected = counts(base).copy()
    if folder==CUT:
        original, = [set(row) for row in reference['GND'] if pins['U9.8'] in row]
        separated = [{pins['U9.8'],pins['U9.3']},{pins['C1105.2']}]
        other = [set(row) for row in reference['GND'] if set(row)!=original]
        predicted = other + separated + [original-set(pins.values())]
        assert changed=={'GND'} and set(map(frozenset,predicted))==set(map(frozenset,part['GND']))
        expected['GND']+=2
        assert all(not any(probes.values()) for probes in attached.values())
    else:
        assert not changed and not failed and sig==signatures(base)
        assert all(all(probes.values()) for probes in attached.values())
        assert all(pins['C1105.2'] in connected[k] for k in PINS[:2])
    assert sig==signatures(base) and not failed
    assert opened==expected
    overlay = selector_check(folder,[pair for pair in pairs if pair not in failed])
    usb = audit_u7.net_inventory(b,nets,opened)
    for name,obj in [('partitions',part),('signatures',sorted(sig.elements())),('opens',opened),('usb',usb),
                     ('GND-ratsnest',[row for row in r['unconnected_items'] if '[GND]' in row['items'][0]['description']])]:
        evidence[f'{folder.name}/{name}.json']=encode(obj)
    if folder!=BASE:
        evidence[f'{folder.name}/before.json']=(folder/'before.json').read_bytes()
    return dict(sha256=sha(folder/NAME),opens=sum(opened.values()),nets=len(opened),signatures=sum(sig.values()),
                added=sorted((sig-signatures(base)).elements()),removed=sorted((signatures(base)-sig).elements()),
                islands=sum(map(len,part.values())),failed_pairs=failed,selector=overlay,return_contacts=attached,
                local_open_islands={n:[i for i,row in enumerate(rows) if row['window_objects']]
                                    for n,rows in usb.items() if opened[n]})

def match_stroke(features,a,b):
    ends={(a[0],-a[1]),(b[0],-b[1])}
    found,=[p for p in features if p.net=='GND' and p.kind=='track' and set(p.vertices)==ends]
    return found

def neck(features, strokes):
    # Every vertical slice crosses the entire diameter of each horizontal
    # stroke in this interval. At its midpoint count every GND contributor
    # across a 1 mm vertical witness to bound the minimum of the union above.
    for p in strokes:
        assert min(x for x,y in p.vertices)<=13.35 and max(x for x,y in p.vertices)>=13.55
        assert all(y==-17.75 for x,y in p.vertices)
    witnesses=[p for p in features if p.net=='GND' and plot.distance((13.45,-17.25),(13.45,-18.25),p)<=0]
    assert Counter(map(str,witnesses))==Counter(map(str,strokes))
    return dict(interval_x_mm=[13.35,13.55],witness_x_mm=13.45,coincident=len(strokes),
                minimum_union_mm=2*max(p.radius for p in strokes))

def geometry():
    arts, measure={},{}
    with ZipFile(ROOT/'previous-art.zip') as archive_in:
        for folder in (BASE,FINAL):
            export(folder)
            board=load(folder)
            artwork.verify_strokes(board,folder)
            for path in [*(folder/'gerber').glob('*.gbr'),*(folder/'drill').glob('*.drl')]:
                rel=str(path.relative_to(folder))
                data=normalized(path.read_bytes())
                arts[f'{folder.name}/{rel}']=data
                if folder==BASE:
                    assert data==archive_in.read('combined/'+rel)
                else:
                    assert (data!=arts['control/'+rel])==(rel=='gerber/phy-joint-F_Cu.gbr')
            front=plot.parse(folder/'gerber/phy-joint-F_Cu.gbr')
            routes=OLD if folder==BASE else NEW
            strokes=[match_stroke(front,a,b) for a,b in routes.values()]
            assert all(p.radius==(.1 if folder==BASE else .2) for p in strokes)
            length=sum(math.dist(*p.vertices) for p in strokes[:3])
            width=neck(front,strokes[2:4] if folder==BASE else strokes[2:])
            measure[folder.name]=dict(axis_mm=length,neck=width)
            if folder==BASE:
                assert width['minimum_union_mm']==.2
                continue
            assert length<=2.575 and width['minimum_union_mm']>=.4
            gaps={uid:plot.nearest(front,'GND',a,b,.2) for uid,(a,b) in NEW.items()}
            assert min(v['gap_um'] for v in gaps.values())>=200
            pads={}
            for pin in ('U9.7','U9.9','C1105.1'):
                land=pad(board,pin)
                x,y=xy(land.GetPosition())
                feat,=[p for p in front if p.kind=='SMDPad' and plot.distance((x,-y),(x,-y),p)<=0]
                gap=min(plot.distance(*p.vertices,feat)-p.radius for p in strokes)
                assert gap>=.2-1e-12
                pads[pin]=dict(net=feat.net,uuid=key(land),xy_mm=[x,y],gap_um=round(1000*gap,6))
            refs={n:plane_screen(board,FINAL,BASE,n,l,set(NEW),[VIA]) for n,l in
                  [('In1',pcb.In1_Cu),('In4',pcb.In4_Cu)]}
            assert all(not m['loss_under_fixed_um2'] and not any(m['ground_land_uncovered_um2'].values())
                       for m in refs.values())
            assert set(refs['In1']['new_uncovered_um2'])==set(NEW) and not any(refs['In1']['new_uncovered_um2'].values())
            holes=drill_shapes(folder)
            via=trial.objects(board)[VIA]
            diameter=via.GetWidth(pcb.F_Cu)/1e6
            drill=via.GetDrillValue()/1e6
            assert (diameter,drill)==(.45,.2) and Counter(holes)==Counter(drill_shapes(BASE))
            own={(PATH[-1][0],-PATH[-1][1])}
            drill_gaps={uid:hole_gap(stroke,holes,own) for uid,stroke in zip(NEW,strokes)}
            # Evaluate the two remaining connector launches on the exported copper,
            # without changing any object on either signal net.
            probes={}
            for net,first,end in [('USB_DM',trial.objects(board)[DM_VIA],pad(board,'U9.2')),
                                  ('USB_DP',pad(board,'J1.B6'),pad(board,'J1.A6'))]:
                a,z=xy(first.GetPosition()),xy(end.GetPosition())
                probes[net]=dict(start=a,end=z,**plot.nearest(front,net,a,z,.1))
                assert probes[net]['gap_um']<0
            measure['combined'].update(PTH_diameter_mm=diameter,drill_mm=drill,
                                       other_holes_to_strokes=drill_gaps,straight_launches=probes)
            measure['combined'].update(foreign=gaps,lands=pads,planes=refs)
    assert len(arts)==16
    archive(ROOT/'artwork.zip',arts)
    return measure

def main():
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    assert sha(BASE/NAME)==ENTRY and sha(PARENT/NAME)==coupon.PARENT and sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    u9.BOX=audit_u7.BOX=BOX
    (BASE/'fp-lib-table').write_text((BASE/'fp-lib-table').read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
    u9.check_writers(BASE/NAME)
    drc(BASE)
    assert sha(BASE/NAME)==ENTRY
    reference=groups(load(BASE))
    ref=read(BASE/'drc.json')
    with ZipFile(ROOT/'previous.zip') as history:
        for name,obj in [('partitions',reference),('opens',counts(ref)),('signatures',sorted(signatures(ref).elements()))]:
            assert encode(obj)==history.read('combined/'+name+'.json')
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    nets=read(ROOT/'prior-usb.json')['dedicated_pad_groups']
    assert len(pairs)==921 and len(nets)==45 and len(ref['violations'])==122 and sum(map(len,reference.values()))==571
    stages,evidence={},{}
    def verify(folder):
        stages[folder.name]=inspect(folder,pairs,nets,reference,evidence)
    verify(BASE)
    edit(BASE,CUT,OLD,{})
    verify(CUT)
    edit(CUT,FINAL,{},NEW)
    verify(FINAL)
    changed=OLD.keys()|NEW.keys()
    old,final=ids(BASE),ids(FINAL)
    assert difference(old,final)==changed
    def fixed_bytes(folder, records, removed):
        raw=(folder/NAME).read_bytes()
        for uid in removed:
            record=records[uid].encode()
            assert raw.count(record)==1
            raw=raw.replace(record,b'')
        return raw
    assert fixed_bytes(BASE,old,OLD)==fixed_bytes(FINAL,final,NEW)
    evidence['delta.json']=encode({uid:dict(before=old.get(uid),after=final.get(uid)) for uid in sorted(changed)})
    snapshot(FINAL,INV,NEW.keys(),dict(remove=NEW,restore=OLD,reverse_to=ENTRY))
    substitute(FINAL,INV,final,old,changed)
    drc(INV)
    verify(INV)
    assert sha(INV/NAME)==ENTRY
    write(ROOT/'summary.json',dict(stages=stages,geometry=geometry()))
    archive(ROOT/'evidence.zip',evidence)

if __name__=='__main__':
    main()
