"""Reproduce the ordered rail cut, restoration, and USB ground-return coupon."""
from collections import Counter
import math
import shutil
import subprocess
import sys

import pcbnew as pcb

import coupon
import trial
from coupon import NAME, key, new_id, point, sha, xy
from coupon_verify import counts, groups, sig
from mechanical import immutable
from run import INPUT, LAYOUT, ROOT, check_connectivity, drc, export, load, read, records, write

A_HASH = 'f0a7fc5cb7202b672cbcce1faa1ccc0baa8586a5344408af72496fb54183665d'
BOX = (18.35, 16.98, 20.50, 18.20)
RAIL = '+1V1_LPDDR4'
SOURCE, JOIN, FAR = (19.7,17.3), (20.2,17.85), (22,17.7)
PATH = [SOURCE,(19.88,17.48),(19.88,17.64),(20.09,17.85),JOIN]
SITE = (19.1,17.92)
LAND = (18.52,17.15)
TAIL = '0fc4d69c-94d6-4cda-bf52-3231e66ccfe5'
ELBOW = {
    '285c80be-aaa5-46dc-9358-edf05583f3e7': ((19.6,17.4), SOURCE),
    '7b83dbdc-9da8-43a8-b654-b9504532f7f8': ((19.6,17.5),(19.6,17.4)),
    'fc5cf7ff-87b7-4560-a6a6-2c3451d40fef': ((19.5,17.6),(19.6,17.5)),
    'ea27a79e-58c4-4384-937d-2e55e0466e60': ((19.5,17.8),(19.5,17.6)),
    '517bde66-49cf-41ce-b854-2060d3cace9a': ((19.48,17.9),(19.5,17.8))}
ORIGINAL = set(ELBOW) | {TAIL}
TRACE, VIA = (new_id(x) for x in ('common-gnd-track','common-gnd-via'))
UPSTREAM = '59222ffe-be70-431b-b36d-732b5c9b7fcc'
FILES = trial.FILES


def path_for(stage):
    if stage.startswith('short-'):
        return [SOURCE,(19.7,17.35),JOIN]
    return PATH

def labels_for(stage):
    prefix='short-rail-' if stage.startswith('short-') else 'common-rail-'
    return [prefix+str(i) for i in range(len(path_for(stage))-1)]

def ids_for(stage):
    return [new_id(label) for label in labels_for(stage)]

def plan(stage):
    path=path_for(stage)
    return dict(removed_elbow=ELBOW, rail=RAIL, width_mm=.5,layer='B.Cu',
                cut_tail=dict(uuid=TAIL,original=[(19.6,17.9),FAR],retained=[JOIN,FAR]),
                new_rail=[dict(uuid=u,ends_mm=[a,b]) for u,a,b in zip(ids_for(stage),path,path[1:])],
                ground=dict(net='GND',via=VIA,centre_mm=SITE,land_drill_mm=[.45,.2],
                            layer_pair=['F.Cu','B.Cu'],track=TRACE,ends_mm=[SITE,LAND],width_mm=.3))

def before(source,dest,action):
    assert not list(source.glob('~*.lck')) and not list(trial.writable_fds(source/NAME))
    board=load(source)
    coupon.WINDOW=BOX
    dest.mkdir()
    for f in FILES:
        shutil.copyfile(source/f,dest/f)
    objects=coupon.inventory(board)
    for p in board.GetPads():
        row=objects.get(key(p))
        if row is not None:
            row.pop('layer')
            row['copper_layers']=[board.GetLayerName(layer) for layer in board.GetEnabledLayers().CuStack() if p.IsOnLayer(layer)]
    write(dest/'before.json',dict(action=action,source=sha(source/NAME),window=BOX,
                                  objects=objects,delta=plan(dest.name)))
    return board

def save(board,dest):
    pcb.SaveBoard(str(dest/NAME),board)
    drc(dest)

def pad(board,ref,num):
    return board.FindFootprintByReference(ref).FindPadByNumber(num)

def linked(board,item):
    return {key(o) for o in board.GetConnectivity().GetConnectedItems(item)}

def cut(dest):
    b=before(INPUT,dest,'remove elbow and truncate tail at the exact collinear join')
    tracks=trial.objects(b)
    for u,(a,z) in {**ELBOW,TAIL:((19.6,17.9),FAR)}.items():
        t=tracks[u]
        assert t.GetNetname()==RAIL and t.GetWidth()==500000 and t.GetLayer()==pcb.B_Cu
        assert xy(t.GetStart())==list(a) and xy(t.GetEnd())==list(z)
        if u!=TAIL:
            assert trial.bounds(t,BOX)
            b.Remove(t)
        else:
            assert (point(*JOIN)-t.GetStart()).Cross(t.GetEnd()-t.GetStart())==0
            # Only the portion up to JOIN is removed; its entire stroke is in the box.
            probe=t.Duplicate()
            probe.SetEnd(point(*JOIN))
            assert trial.bounds(probe,BOX)
            t.SetStart(point(*JOIN))
    save(b,dest)

def rail(source,dest):
    b=before(source,dest,'restore rail with contiguous 500 um strokes')
    path=path_for(dest.name)
    for label,a,z in zip(labels_for(dest.name),path,path[1:]):
        coupon.trace(b,label,RAIL,pcb.B_Cu,.5,a,z)
    ts=trial.objects(b)
    assert all(trial.bounds(ts[u],BOX) for u in ids_for(dest.name))
    save(b,dest)

def ground(source,dest):
    b=before(source,dest,'add one ground via and dedicated return after rail check')
    assert set(ids_for(dest.name)+[TAIL,UPSTREAM])<=linked(b,pad(b,'C1663','1'))
    assert xy(pad(b,'C1663','2').GetPosition())==list(LAND)
    coupon.trace(b,'common-gnd-track','GND',pcb.B_Cu,.3,SITE,LAND)
    v=pcb.PCB_VIA(b)
    v.SetUuid(pcb.KIID(VIA))
    v.SetViaType(pcb.VIATYPE_THROUGH)
    v.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
    v.SetWidth(450000)
    v.SetDrill(200000)
    v.SetNet(b.FindNet('GND'))
    v.SetPosition(point(*SITE))
    b.Add(v)
    assert all(trial.bounds(trial.objects(b)[u],BOX) for u in (VIA,TRACE))
    save(b,dest)

def undo(source,dest):
    before(source,dest,'remove coupon, restore original records and refill')
    text=(source/NAME).read_text()
    old=records((INPUT/NAME).read_text())
    current=records(text)
    for u in sorted(set(ids_for(source.name)+[TAIL,TRACE,VIA])):
        text=text.replace(current[u],'')
    i=text.rindex(')')
    (dest/NAME).write_text(text[:i]+''.join(old[u] for u in sorted(ORIGINAL))+text[i:])
    drc(dest)
    assert sha(dest/NAME)==A_HASH

def inspect_stage(folder,baseline=False,cut_only=False):
    a,b=load(INPUT),load(folder)
    old,new=groups(a),groups(b)
    names={key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in b.GetPads()}
    delta={n:{k:[sorted(names[u] for u in g) for g in rows] for k,rows in
            [('before',old[n]),('after',new[n])]} for n in old if old[n]!=new[n]}
    ra,rb=(read(d/'drc.json') for d in (INPUT,folder))
    sa,sb=(Counter(map(sig,r['violations'])) for r in (ra,rb))
    A,B=(records((d/NAME).read_text()) for d in (INPUT,folder))
    changed={u for u in A.keys()|B.keys() if A.get(u)!=B.get(u)}
    ts=trial.objects(b)
    has_via=VIA in ts
    expect=set() if baseline else ORIGINAL|(set() if cut_only else set(ids_for(folder.name)))
    if has_via: expect.update((VIA,TRACE))
    assert changed==expect and immutable(INPUT/NAME)==immutable(folder/NAME)
    assert all(sha(INPUT/f)==sha(folder/f) for f in FILES)
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    membership={u:(net,i) for net,rows in new.items() for i,g in enumerate(rows) for u in g}
    def island(name):
        return membership[key(pad(b,*name.split('.')))]
    failed=[(a,z) for a,z in pairs if island('R1104.1' if a=='U14.2' else a)!=island('R1104.1' if z=='U14.2' else z)]
    usb=[('U14.2','R1104.2'),('U14.2','R1105.2'),('U6.26','R1104.1'),('U14.3','R1105.1')]
    failed_usb=[p for p in usb if island(p[0])!=island(p[1])]
    attached=linked(b,pad(b,'C1663','1'))
    ends={u:u in attached for u in (UPSTREAM,TAIL)}
    assert ra.get('ignored_checks')==rb.get('ignored_checks') and ra.get('schematic_parity')==rb.get('schematic_parity')
    if not cut_only:
        assert not delta and counts(ra)==counts(rb) and sa==sb and all(ends.values())
        assert not failed and not failed_usb and len(pairs)==921
        check_connectivity(b,pairs)
        if not baseline: assert set(ids_for(folder.name))<=attached
    else:
        assert set(delta)=={RAIL} and counts(rb)-counts(ra)=={RAIL:1} and not counts(ra)-counts(rb)
        assert failed==[('C1663.1','U2.AB4')] and not failed_usb
        assert ends=={UPSTREAM:True,TAIL:False}
    gnd=linked(b,pad(b,'C1663','2'))
    assert coupon.GND_VIA in gnd and key(pad(b,'C1107','2')) in gnd
    lengths={}
    distances={}
    for pin in ('16','17'):
        v=ts[new_id(pin+'-via')]
        assert key(v) in linked(b,pad(b,'U6',pin)) and v.IsOnLayer(pcb.B_Cu)
        lengths[pin]=sum(ts[u].GetLength()/1e6 for u in (new_id(pin+'-0'),new_id(pin+'-1')) if u in ts)
        distances[pin]=math.dist(SITE,xy(v.GetPosition()))
    planes=[]
    if has_via:
        assert {VIA,TRACE}<=gnd and max(distances.values())<=.810
        for z in b.Zones():
            for layer in (pcb.In1_Cu,pcb.In4_Cu):
                if z.GetNetname()=='GND' and z.HasFilledPolysForLayer(layer) and z.GetFilledPolysList(layer).Contains(point(*SITE)):
                    planes.append(b.GetLayerName(layer))
        assert sorted(planes)==['In1.Cu','In4.Cu']
    assert abs(lengths['16']-lengths['17'])<=.020
    return dict(sha256=sha(folder/NAME), changed_records=sorted(changed), partition_changes=delta,
                retained=sum((sa&sb).values()),added=sorted((sb-sa).elements()),missing=sorted((sa-sb).elements()),
                open_by_net=counts(rb),opens=len(rb['unconnected_items']),nets=len(counts(rb)),islands=sum(map(len,new.values())),
                assigned_pads=len(membership),pairs_passed=len(pairs)-len(failed),failed_pairs=failed,
                usb_passed=4-len(failed_usb),failed_usb=failed_usb,C1663_pad1_connected_to_rail=ends,
                C1663_pad2_to_C1107_pad2=True,TX1_length_mm=lengths,via_spacing_mm=distances if has_via else {},
                ground_planes=sorted(planes))

def main():
    assert sha(LAYOUT/'layout-c1612-r1503.json')=='808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277'
    assert sha(INPUT/NAME)==A_HASH and subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    table=INPUT/'fp-lib-table'
    table.write_text(table.read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
    drc(INPUT)
    assert sha(INPUT/NAME)==A_HASH
    parent=LAYOUT/'runs/c1612-r1503'
    shutil.copyfile(table,parent/'fp-lib-table')
    archived=read(parent/'drc.json')
    drc(parent)
    fresh=read(parent/'drc.json')
    assert counts(archived)==counts(fresh)
    assert Counter(map(sig,archived['violations']))==Counter(map(sig,fresh['violations']))
    assert sha(parent/NAME)==coupon.PARENT
    def worker(*args):
        subprocess.run([sys.executable,'-B',__file__,*args],check=True)
    names=('input','cut','rail','coupon','short-rail','short-coupon')
    for name in names:
        if name!='input':
            worker('make',name)
        worker('audit',name)
        if name!='cut':
            export(ROOT/name)
        if name.endswith('coupon'):
            worker('make',name.replace('coupon','undo'))
    stages={n:read(ROOT/n/'check.json') for n in names}
    write(ROOT/'stages.json',stages)
    import metrology
    metrology.finish(stages,parent)

if __name__=='__main__':
    if len(sys.argv)==1:
        main()
    elif sys.argv[1]=='make':
        name=sys.argv[2]
        if name=='cut': cut(ROOT/name)
        elif name.endswith('rail'): rail(ROOT/'cut',ROOT/name)
        elif name.endswith('coupon'): ground(ROOT/name.replace('coupon','rail'),ROOT/name)
        elif name.endswith('undo'): undo(ROOT/name.replace('undo','coupon'),ROOT/name)
    elif sys.argv[1]=='audit':
        name=sys.argv[2]
        write(ROOT/name/'check.json',inspect_stage(ROOT/name,name=='input',name=='cut'))
