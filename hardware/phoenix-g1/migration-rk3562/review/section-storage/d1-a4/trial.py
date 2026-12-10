"""Generate the six authorized D1 objects and check the reloaded private A/B."""
from collections import Counter
import fcntl
import shutil
import sys
import uuid

import pcbnew as pcb

import coupon
import replay as cad
from reset_checks import invariant
from reference_paths import measure, projection, terminal_shape

SHA = '34d9758d3925d648322ec8fb0e3ad506710d90b7a9f70764ae2083164474e7b2'
WINDOW = (33.95, 12.14, 36.36, 16.85)
POINTS = [(36.25,12.25), (36.125,12.7), (35.95,13.075), (35.575,13.45),
          (35.175,14.05), (34.2,16.6)]
NET = 'EMMC_D1'
IDS = [str(uuid.uuid5(uuid.NAMESPACE_URL, f'phoenix/section-storage/d1-a4/{n}'))
       for n in ('ab','bc','cd','de','ef','PTH')]
PINS = ['U8001.A4','U1.J26','U8001.A3','R8001.2','R1801.1','U1.L1','U8001.K5','R8003.2']
GND = '98eb4c18-a613-4694-906e-b3b22351fdb4'
D0 = 'd7baf347-468c-4a15-8a04-e4e06c162af4'

def path(name):
    return cad.root/name/cad.source.name

def records():
    rows = {}
    for key,a,b in zip(IDS,POINTS,POINTS[1:]):
        rows[key] = (f'\t(segment\n\t\t(start {a[0]} {a[1]})\n\t\t(end {b[0]} {b[1]})\n'
                     f'\t\t(width 0.2)\n\t\t(layer "B.Cu")\n\t\t(net "{NET}")\n\t\t(uuid "{key}")\n\t)\n')
    key = IDS[-1]
    rows[key] = (f'\t(via\n\t\t(at 34.2 16.6)\n\t\t(size 0.45)\n\t\t(drill 0.2)\n\t\t(layers "F.Cu" "B.Cu")\n'
                 f'\t\t(net "{NET}")\n\t\t(uuid "{key}")\n\t)\n')
    return rows

def objects(board):
    return [*board.GetTracks(), *(p for f in board.GetFootprints() for p in f.Pads())]

def snapshot(board):
    x,y,x2,y2 = WINDOW
    box = pcb.BOX2I(cad.point(x,y), cad.point(x2-x,y2-y))
    fixed = {cad.uid(cad.pad(board,p)) for p in PINS}
    rows = []
    for obj in objects(board):
        if cad.uid(obj) in fixed or obj.GetBoundingBox().Intersects(box):
            row = cad.geometry(board,obj)
            row['layers'] = [board.GetLayerName(l) for l in coupon.layers if obj.IsOnLayer(l)]
            if 'pad' in row and len(row['layers'])==1:
                row['layer'] = row['layers'][0]
            rows.append(row)
    return sorted(rows,key=lambda r:r['uuid'])

def prepare(inverse):
    source, dest = (path('B'),path('inverse')) if inverse else (path('A'),path('B'))
    assert cad.sha(path('A'))==SHA
    dest.parent.mkdir()
    for name in ('phy-joint.kicad_pro','phy-joint.kicad_dru','fp-lib-table'):
        shutil.copyfile(source.with_name(name), dest.with_name(name))
    board = cad.load(source)
    raw = source.read_text()
    old = cad.records(raw)
    add = records()
    geometry = snapshot(board)
    by_id = {r['uuid']:r for r in geometry}
    assert by_id[GND]['net']=='GND' and by_id[D0]['start']==[35.5,12.75]
    assert cad.xy(cad.pad(board,PINS[0]).GetPosition())==list(POINTS[0])
    assert all(cad.pad(board,p).GetNetname()==NET for p in PINS[:2])
    if inverse:
        assert all(k in old and by_id[k]['net']==NET for k in IDS)
    else:
        assert not old.keys() & add.keys()
    delta = dict(source_sha256=cad.sha(source), window_mm=WINDOW, objects_before=geometry,
                 remove={k:old[k] for k in IDS} if inverse else {}, insert={} if inverse else add)
    cad.write(dest.with_name('before.json'),delta)
    # No existing opener may have the private input open for writing. Hold
    # a read lease until the independent output inode has been written.
    with source.open('rb') as guard, dest.open('x+') as out:
        fcntl.fcntl(guard,fcntl.F_SETLEASE,fcntl.F_RDLCK)
        fcntl.fcntl(out,fcntl.F_SETLEASE,fcntl.F_WRLCK)
        assert guard.read()==raw.encode() and cad.sha(source)==delta['source_sha256']
        if inverse:
            for k in IDS:
                assert raw.count(old[k])==1
                raw = raw.replace(old[k],'')
        else:
            raw = raw[:raw.rindex(')')]+''.join(add.values())+')\n'
        out.write(raw)


def verify():
    a,b = (cad.load(path(label)) for label in ('A','B'))
    items={cad.uid(o):o for o in b.GetTracks()}
    old,new=(p.read_text() for p in (path('A'),path('B')))
    aa,bb=map(cad.records,(old,new))
    assert invariant(old)==invariant(new)
    assert set(bb)-set(aa)==set(IDS) and all(aa[k]==bb[k] for k in aa)
    for k in IDS:
        box=items[k].GetBoundingBox()
        assert all(lo<=val<=hi for val,lo,hi in (
            (box.GetLeft()/1e6,WINDOW[0],WINDOW[2]),(box.GetRight()/1e6,WINDOW[0],WINDOW[2]),
            (box.GetTop()/1e6,WINDOW[1],WINDOW[3]),(box.GetBottom()/1e6,WINDOW[1],WINDOW[3])))
    via=items[IDS[-1]]
    assert via.IsOnLayer(pcb.In3_Cu) and via.GetViaType()==pcb.VIATYPE_THROUGH
    assert {cad.uid(o) for o in b.GetConnectivity().GetConnectedItems(cad.pad(b,PINS[0]))} >= set(IDS)
    assert all(items[k].GetLayer()==pcb.B_Cu and items[k].GetWidth()==200000 for k in IDS[:-1])
    length=sum(items[k].GetLength() for k in IDS[:-1])/1e6
    assert length<=4.87
    pairs=cad.read(cad.layout/'layout-c1612-r1503.json')['verified_pairs']
    assert len(pairs)==921
    for board in (a,b):
        cad.check_connectivity(board,pairs)
        assert cad.retained(board,list(zip(PINS[2::2],PINS[3::2])))==3
        assert cad.retained(board,[PINS[:2]])==0
    partitions_a,partitions_b = map(coupon.groups,(a,b))
    assert partitions_a==partitions_b
    parent=cad.read(path('A').with_name('drc.json'))
    baseline=cad.signatures(parent)
    assert baseline==cad.signatures(cad.read(cad.root/'drc.json')) and sum(baseline.values())==121
    opens=Counter(map(cad.net,parent['unconnected_items']))
    assert sum(opens.values())==287 and len(opens)==189
    differential={}
    for name in ('refill','drc'):
        report=cad.read(path('B').with_name(name+'.json'))
        sig=cad.signatures(report)
        differential[name]=dict(added=sorted((sig-baseline).elements()),removed=sorted((baseline-sig).elements()))
        assert Counter(map(cad.net,report['unconnected_items']))==opens
    plane=coupon.ground(b,pcb.In4_Cu)
    mask,template=terminal_shape(a,coupon.ground(a,pcb.In4_Cu))
    mask.Move(cad.point(*POINTS[-1]))
    returns,_=measure(projection([items[k] for k in IDS[:-1]]),plane,mask)
    x,y,x2,y2=WINDOW
    window_shape=pcb.SHAPE_POLY_SET()
    window_shape.NewOutline()
    for pt in ((x,y),(x2,y),(x2,y2),(x,y2)):
        window_shape.Append(cad.point(*pt))
    plane_changes={}
    lost=[]
    for pl,layers in [(pcb.In1_Cu,(pcb.F_Cu,pcb.In2_Cu)),(pcb.In4_Cu,(pcb.B_Cu,pcb.In3_Cu))]:
        loss=coupon.ground(a,pl)
        loss.BooleanSubtract(coupon.ground(b,pl))
        gain=coupon.ground(b,pl)
        gain.BooleanSubtract(coupon.ground(a,pl))
        areas={}
        for label,change in (('loss',loss),('gain',gain)):
            outside=change.CloneDropTriangulation()
            outside.BooleanSubtract(window_shape)
            areas[label+'_mm2']=change.Area()/1e12
            areas[label+'_outside_window_um2']=outside.Area()/1e6
        plane_changes[a.GetLayerName(pl)]=areas
        for obj in objects(a):
            if isinstance(obj,pcb.PCB_VIA) or not loss.BBox().Intersects(obj.GetBoundingBox()):
                continue
            for layer in layers:
                if obj.IsOnLayer(layer):
                    shape=pcb.SHAPE_POLY_SET()
                    obj.TransformShapeToPolygon(shape,layer,0,25,pcb.ERROR_OUTSIDE)
                    shape.BooleanIntersection(loss)
                    if shape.Area():
                        lost.append(dict(uuid=cad.uid(obj),net=obj.GetNetname(),layer=a.GetLayerName(layer),
                                         plane=a.GetLayerName(pl),area_um2=shape.Area()/1e6))
    for actual in differential.values():
        assert actual==dict(added=[('via_dangling','warning',((IDS[-1],*POINTS[-1]),))],removed=[])
    assert not lost and returns['outside_terminal_antipads_mm2']==0
    controls=(
        [('R8007.2',p) for p in ('C8007.1','C8008.1','C8009.1','U8001.E6','U8001.F5','U8001.J10','U8001.K9')]
        + [('C8003.1','U8001.'+p) for p in ('M4','N4','P3','P5')]
        + [('C8001.2','U8001.'+p) for p in ('A6','E7','G5','H10','J5','K8','P4','P6')]
        + [('U8001.H5','R8005.1')])
    for board in (a,b):
        assert cad.retained(board,controls)==len(controls)
    assert {cad.uid(o) for o in objects(b) if o.GetNetname()==NET}==set(IDS)|{cad.uid(cad.pad(b,p)) for p in PINS[:2]}
    result=dict(local_controls=controls,parent_sha256=SHA,board_sha256=cad.sha(path('B')),axis_mm=length,connected_A4_In3=True,
                connected_A4_J26=False,unchanged_pad_partitions=len(partitions_a),preserved_pairs=len(pairs),
                usb_checks=4,local_pairs=list(zip(PINS[2::2],PINS[3::2])),open_counts=opens,
                baseline_drc=sorted(baseline.elements()),differential=differential,
                plane_refill=plane_changes,reference_In4=returns,terminal_shape=template,reference_losses=sorted(lost,key=lambda r:(r['uuid'],r['layer'])))
    cad.write(cad.root/'checks.json',result)

if __name__=='__main__':
    if sys.argv[1]=='verify':
        verify()
    else:
        prepare(sys.argv[1]=='inverse')
