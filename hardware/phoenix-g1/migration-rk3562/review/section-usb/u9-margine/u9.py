"""Reconstruct the reviewed A6 island, then relocate only the U9 launches."""
from collections import Counter
import json
import shutil
import subprocess
from zipfile import ZipFile

import pcbnew as pcb

import a6
import audit_u7
import coupon
import trial
from audit import selector_check
from audit_u7 import pad, signatures
from back import difference, ids, substitute
from coupon import NAME, key, new_id, point, sha, xy
from coupon_verify import counts, groups
from junction import check_writers
from mechanical import immutable
from package import archive, encode
from run import LAYOUT, ROOT, cli, drc, export, load, read, write
from u7 import MANIFEST, PARENT

CONTROL = ROOT/'isolated'
CUT = ROOT/'cut-u9'
FINAL = ROOT/'combined'
INV = ROOT/'inverse'
CC_CUT = ROOT/'cut-cc2'
BOX = (8.54, 15.56, 12.16, 18.67)
U9 = 'c4188fb7-2b63-4554-a766-22e842f4747a'
TAIL = '18a406cd-5106-4204-b6c7-cc123cdafc87'
GND_VIA = 'd62fbb5c-90e0-4f82-9c16-943a0a3b7cd7'
OLD = {
    'fc47aaf6-2c4f-5e1d-ae59-dbc8ec6f4e8d': ('USB_DP',(10.6,16),(8.65,16.05)),
    '4376e59a-2f18-406f-bab8-12a256a946e2': ('GND',(11.4,17),(12,17)),
    '6a27e0be-b42e-4aae-8e06-8a755311496f': ('GND',(10.6,17),(12,17)),
    '15290b69-9a38-4eeb-8e66-a2bf4744b95e': ('USB_CC1',(10,17.6),(10.5,17.6)),
    '15523357-e86f-4685-a6ea-3fb3d8b30179': ('USB_CC1',(10.5,17.6),(10.6,17.5)),
    '8032e35f-fea9-44ca-bfad-03bf271460dc': ('USB_CC1',(10.6,17.5),(9.8,17.5)),
    '4cbcf36b-2759-43e9-9a00-e51931dbd4e8': ('USB_CC2',(10.8,18.2),(10.8,18.4)),
    '68fab362-81ac-4886-ab63-e5f2823bbf14': ('USB_CC2',(10.6,18),(10.8,18.2)),
    TAIL: ('USB_CC2',(10.8,18.4),(13.6,18.4)),
}
PATHS = {
    'USB_DP': [(8.65,16.05),(9.95,16.1),(10.6,16.1)],
    'GND': [(10.6,17.1),(11.4,17.1),(12,17)],
    'USB_CC1': [(9.8,17.5),(10,17.6),(10.6,17.6)],
    'USB_CC2': [(10.6,18.1),(10.6,18.3),(10.85,18.55),(11.85,18.55),(12,18.4)],
}
NEW = {}
for net, path in PATHS.items():
    NEW.update(a6.chain('u9-margin-'+net,net,'F.Cu',path))

def before(src,dst,objects,plan):
    check_writers(src/NAME)
    board = load(src)
    coupon.WINDOW = BOX
    inv = coupon.inventory(board)
    assert set(objects) <= inv.keys()
    dst.mkdir()
    write(dst/'before.json',dict(source=sha(src/NAME), window_mm=BOX, visible_writers=0,
                                 objects=inv, affected=sorted(objects), plan=plan))
    for f in trial.FILES:
        shutil.copyfile(src/f,dst/f)
    return board

def u9_cut():
    board = before(CONTROL,CUT,OLD.keys()|{U9},dict(old=OLD,retained_tail_start=[12,18.4]))
    tracks = trial.objects(board)
    for uid,(net,a,b) in OLD.items():
        t = tracks[uid]
        assert t.GetNetname()==net and t.GetLayer()==pcb.F_Cu and t.GetWidth()==200000
        assert xy(t.GetStart())==list(a) and xy(t.GetEnd())==list(b)
        if uid==TAIL:
            t.SetStart(point(12,18.4))
        else:
            assert trial.bounds(t,BOX)
            board.Delete(t)
    pcb.SaveBoard(str(CUT/NAME),board)
    drc(CUT)
    assert difference(ids(CONTROL),ids(CUT))==OLD.keys()

def place():
    board = before(CUT,FINAL,{U9,TAIL},dict(footprint=U9,xy=[11,17.1],angle=-90,insert=NEW))
    fp = board.FindFootprintByReference('U9')
    assert key(fp)==U9 and fp.GetLayer()==pcb.F_Cu and xy(fp.GetPosition())==[11,17] and fp.GetOrientationDegrees()==-90
    fp.SetPosition(point(11,17.1))
    for uid,v in NEW.items():
        coupon.trace(board,v['label'],v['net'],pcb.F_Cu,.2,v['start'],v['end'])
    assert all(trial.bounds(trial.objects(board)[u],BOX) for u in NEW)
    pcb.SaveBoard(str(FINAL/NAME),board)
    drc(FINAL)
    assert difference(ids(CUT),ids(FINAL))==NEW.keys()|{U9}
    assert ids(CONTROL)[U9].replace('(at 11 17 -90)','(at 11 17.1 -90)')==ids(FINAL)[U9]

def reverse(src,dst,reference,changed):
    before(src,dst,changed & ids(src).keys(),dict(reverse_to=sha(reference/NAME),restore=sorted(changed)))
    substitute(src,dst,ids(src),ids(reference),changed)
    drc(dst)
    assert sha(dst/NAME)==sha(reference/NAME)

def partitions(board,pairs,expected):
    part = groups(board)
    assert part.keys()==expected.keys()
    islands = {u:(n,i) for n,rows in part.items() for i,row in enumerate(rows) for u in row}
    failed = [p for p in pairs if len({islands[key(pad(board,k))] for k in p})!=1]
    return part,failed

def probe(folder,pairs,expected,ref,evidence):
    board=load(folder)
    part,failed=partitions(board,pairs,expected)
    cli('pcb','drc','--format','json','-o',folder/'reload.json',folder/NAME)
    r=read(folder/'reload.json')
    fresh=read(folder/'drc.json')
    assert counts(r)==counts(fresh) and signatures(r)==signatures(fresh)
    assert all(r[k]==fresh[k]==ref[k] for k in ('schematic_parity','ignored_checks'))
    assert immutable(folder/NAME)==immutable(PARENT/NAME)
    assert all(sha(folder/f)==sha(PARENT/f) for f in trial.FILES)
    names={key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in board.GetPads()}
    delta={n:dict(before=a,after=part[n]) for n,a in expected.items() if a!=part[n]}
    opened=counts(r)
    nets=read(ROOT/'prior-usb.json')['dedicated_pad_groups'].keys()
    audit_u7.BOX=BOX
    usb=audit_u7.net_inventory(board,nets,opened)
    for name,obj in [('partitions',part),('signatures',sorted(signatures(r).elements())),
                     ('usb',usb),('open-counts',opened),('partition-changes',delta)]:
        evidence[folder.name+'/'+name+'.json']=encode(obj)
    if folder!=PARENT:
        evidence[folder.name+'/before.json']=(folder/'before.json').read_bytes()
    diff=signatures(r)-signatures(ref)
    missing=signatures(ref)-signatures(r)
    if folder not in (CC_CUT,CUT):
        assert not diff and not missing and not failed
        assert opened==counts(ref)-(Counter({'USB_DP':1}) if folder!=PARENT else Counter())
        assert not delta
    else:
        expected_nets={'USB_CC2'} if folder==CC_CUT else {'USB_CC1','USB_CC2','USB_DP','GND'}
        assert set(delta)==expected_nets,(folder,delta.keys())
        # Report each changed partition including peripheral groups left joined across the cut.
    overlay=selector_check(folder,[p for p in pairs if p not in failed])
    attached=lambda p:{key(o) for o in board.GetConnectivity().GetConnectedItems(pad(board,p))}
    assert key(pad(board,'J1.B7')) in attached('J1.A7')
    returns={p:GND_VIA in attached(p) for p in ('U9.3','U9.8')}
    if folder!=CUT:
        assert all(returns.values())
        via=trial.objects(board)[GND_VIA]
        ground={key(o) for o in board.GetConnectivity().GetConnectedItems(via)}
        assert all(any(key(z) in ground and z.HasFilledPolysForLayer(l) for z in board.Zones()) for l in (pcb.In1_Cu,pcb.In4_Cu))
    labeled={n:[sorted(names[u] for u in g) for g in part[n]] for n in ('USB_DP','USB_CC1','USB_CC2','USB_DM')}
    print(folder.name,len(r['unconnected_items']),len(r['violations']),sorted(delta),flush=True)
    return dict(sha256=sha(folder/NAME),opens=sum(opened.values()),nets=len(opened),signatures=len(r['violations']),
                added=sorted(diff.elements()),removed=sorted(missing.elements()),islands=sum(map(len,part.values())),
                failed_pairs=failed,previous_passed=len(pairs)-len(failed),selector=overlay,groups=labeled,
                local_ground=returns,usb_open=sum(opened[n] for n in nets),closed_usb_nets=sum(n not in opened for n in nets))

def main():
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    assert sha(PARENT/NAME)==coupon.PARENT and sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    (PARENT/'fp-lib-table').write_text((ROOT/'table').read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
    check_writers(PARENT/NAME)
    archived=read(PARENT/'drc.json')
    drc(PARENT)
    assert sha(PARENT/NAME)==coupon.PARENT
    ref=read(PARENT/'drc.json')
    board=load(PARENT)
    parent=groups(board)
    with ZipFile(ROOT/'parent-evidence.zip') as h:
        assert parent==json.loads(h.read('adopted/islands.json'))
    assert counts(ref)==counts(archived) and signatures(ref)==signatures(archived)
    assert (len(ref['unconnected_items']),len(counts(ref)),len(ref['violations']))==(287,189,121)
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    assert len(pairs)==921
    evidence={}
    stages={}
    def test(folder,expected):
        stages[folder.name]=probe(folder,pairs,expected,ref,evidence)
    test(PARENT,parent)
    a6.alter(PARENT,CC_CUT,a6.OLD,{})
    test(CC_CUT,parent)
    a6.alter(CC_CUT,CONTROL,{},dict(a6.RELAY,**a6.JOIN))
    assert sha(CONTROL/NAME)=='6a8ba0e7563f63756c8c97bcc65e98087e9e7e5a9a52f43b2f5ff31d716828d7'
    base=groups(load(CONTROL))
    assert [n for n in parent if parent[n]!=base[n]]==['USB_DP']
    pins={key(pad(board,p)) for p in ('J1.A6','U9.1')}
    assert set(map(frozenset,base['USB_DP']))=={frozenset(g) for g in parent['USB_DP'] if not set(g)&pins}|{frozenset(pins)}
    test(CONTROL,base)
    from margins import measure_control, measure_final
    initial=measure_control()
    u9_cut()
    test(CUT,base)
    place()
    test(FINAL,base)
    changed=OLD.keys()|NEW.keys()|{U9}
    reverse(FINAL,INV,CONTROL,changed)
    test(INV,base)
    for src,dst in [(PARENT,CC_CUT),(CC_CUT,CONTROL),(CONTROL,CUT),(CUT,FINAL),(FINAL,INV),(PARENT,FINAL)]:
        a,b=ids(src),ids(dst)
        evidence[f'delta/{src.name}-{dst.name}.json']=encode({u:dict(before=a.get(u),after=b.get(u)) for u in sorted(difference(a,b))})
    geometry=measure_final()
    archive(ROOT/'evidence.zip',evidence)
    write(ROOT/'summary.json',dict(stages=stages,control=initial,combined=geometry))

if __name__=='__main__':
    main()
