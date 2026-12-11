"""Private A/B, local rail cut, selector overlay and exact inverse."""
from zipfile import ZipFile
from collections import Counter
import subprocess

import pcbnew as pcb

import a6
import audit_u7
import coupon
import trial
import u9
from audit import selector_check
from audit_u7 import pad, signatures
from back import difference, ids, substitute
from coupon import NAME, key, new_id, point, sha, xy
from coupon_verify import counts, groups
from mechanical import immutable
from package import archive, encode
from run import LAYOUT, ROOT, cli, drc, load, read, write
from u7 import MANIFEST, PARENT

A, CUT, RAIL, B, INV = [ROOT / s for s in ('control','cut','rail','combined','inverse')]
ENTRY = '47de204f5e6ca6e6c11c8bb92ddea3fd2e7c18edb9c5cf764a73bf07e5844bcb'
BOX = (7.83,19.39,8.87,21.16)
OLD = '709faf13-4e37-4ff9-954f-30034099ddfb'
POWER, DM = '+3V3_AON', 'USB_DM'
PATH = [(8.4,17.1),(8.4,19.5),(8,19.9),(8,20.65),(8.4,21.05),(8.4,23.35)]
START, SITE = (7.94,20.5),(8.635,20.26)
TRACES = a6.chain('usb-a7-rail-',POWER,'In3.Cu',PATH)
TAILS = {u:v for u,v in TRACES.items() if v['start']==PATH[0] or v['end']==PATH[-1]}
BEND = {u:v for u,v in TRACES.items() if u not in TAILS}
LAUNCH = a6.chain('usb-a7-launch-',DM,'F.Cu',[START,SITE])
VIA = new_id('usb-a7-landing')
PTH = {VIA:dict(net=DM,layer='PTH',xy=SITE,diameter=.45,drill=.2)}
RAIL_PINS = ['U6.8','R604.1','R602.1']

def snapshot(src,dst,affected,planned):
    u9.BOX=BOX
    b=u9.before(src,dst,affected,planned)
    record=read(dst/'before.json')
    for pin in RAIL_PINS+['J1.A7','J1.B7','U9.2','J1.A6','U9.1']:
        p=pad(b,pin)
        record['objects'].setdefault(key(p),{}).update(pad=pin,net=p.GetNetname(),xy=xy(p.GetPosition()))
    write(dst/'before.json',record)
    return b


def change(src,dst,remove,insert):
    b=snapshot(src,dst,remove,dict(remove=sorted(remove),insert=insert))
    tracks=trial.objects(b)
    assert not tracks.keys() & insert.keys()
    if OLD in remove:
        t=tracks[OLD]
        assert t.GetNetname()==POWER and t.GetLayer()==pcb.In3_Cu and t.GetWidth()==200000
        assert [xy(t.GetStart()),xy(t.GetEnd())]==[list(PATH[0]),list(PATH[-1])]
        b.Delete(t)
    for u,v in insert.items():
        if u==VIA:
            t=pcb.PCB_VIA(b)
            t.SetViaType(pcb.VIATYPE_THROUGH)
            t.SetUuid(pcb.KIID(u))
            t.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
            t.SetPosition(point(*SITE))
            t.SetWidth(450000)
            t.SetDrill(200000)
            t.SetNet(b.FindNet(DM))
            b.Add(t)
        else:
            coupon.trace(b,v['label'],v['net'],b.GetLayerID(v['layer']),v['width'],v['start'],v['end'])
    assert all(trial.bounds(trial.objects(b)[u],BOX) for u in insert.keys()-TAILS.keys())
    pcb.SaveBoard(str(dst/NAME),b)
    drc(dst)
    assert difference(ids(src),ids(dst))==set(remove)|insert.keys()

def verify(folder,ref,reference,pairs,nets,evidence):
    b=load(folder)
    cli('pcb','drc','--format','json','-o',folder/'reload.json',folder/NAME)
    r=read(folder/'reload.json')
    fresh=read(folder/'drc.json')
    sig,opened=signatures(r),counts(r)
    assert signatures(fresh)==sig and counts(fresh)==opened
    assert all(r[k]==fresh[k]==ref[k] for k in ('schematic_parity','ignored_checks'))
    assert immutable(folder/NAME)==immutable(PARENT/NAME)
    assert all(sha(folder/f)==sha(PARENT/f) for f in trial.FILES)
    part,failed=u9.partitions(b,pairs,reference)
    changes=[n for n in reference if reference[n]!=part[n]]
    before=signatures(ref)
    extra=sorted((sig-before).elements())
    missing=sorted((before-sig).elements())
    if folder==CUT:
        assert changes==[POWER] and sorted(map(len,part[POWER]))==[6,15] and not missing
        assert opened==counts(ref)-Counter({'USB_DP':1})+Counter({POWER:1})
        assert [row[0] for row in extra]==['track_dangling','track_dangling']
        assert {u for _,_,items in extra for u,x,y in items}==TAILS.keys()
    else:
        assert not changes and not failed and not missing
        assert extra==([('via_dangling','warning',((VIA,*SITE),))] if folder==B else [])
        assert opened==counts(ref)-(Counter({'USB_DP':1}) if folder!=PARENT else Counter())
    attached=lambda pin:{key(o) for o in b.GetConnectivity().GetConnectedItems(pad(b,pin))}
    for pins in [('J1.A5','U9.4','U6.2'),('J1.B5','U9.5','U6.1'),('J1.A7','J1.B7')]:
        assert {key(pad(b,p)) for p in pins[1:]}<=attached(pins[0])
    assert (key(pad(b,'U9.1')) in attached('J1.A6'))==(folder!=PARENT)
    assert key(pad(b,'U9.2')) not in attached('J1.A7')
    for pin in ('U9.3','U9.8'):
        assert u9.GND_VIA in attached(pin)
        assert all(any(key(z) in attached(pin) and z.HasFilledPolysForLayer(l) for z in b.Zones())
                   for l in (pcb.In1_Cu,pcb.In4_Cu))
    if folder==B:
        t=trial.objects(b)[VIA]
        assert t.IsOnLayer(pcb.B_Cu) and t.GetDrillValue()==200000
        assert all(VIA in attached(p) for p in ('J1.A7','J1.B7'))
    labels={key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in b.GetPads()}
    rail=[[labels[u] for u in g] for g in part[POWER]]
    if folder!=CUT:
        assert any(set(RAIL_PINS)<=set(g) for g in rail)
    overlay=selector_check(folder,[p for p in pairs if p not in failed])
    audit_u7.BOX=BOX
    usb=audit_u7.net_inventory(b,nets,opened)
    for name,value in [('partitions',part),('signatures',sorted(sig.elements())),('open-counts',opened),('usb',usb)]:
        evidence[f'{folder.name}/{name}.json']=encode(value)
    if (folder/'before.json').exists():
        evidence[f'{folder.name}/before.json']=(folder/'before.json').read_bytes()
    print(folder.name,len(sig),sum(opened.values()),changes,flush=True)
    return dict(sha256=sha(folder/NAME),opens=sum(opened.values()),nets=len(opened),islands=sum(map(len,part.values())),
                signatures=sum(sig.values()),added=extra,removed=missing,rail_pad_groups=rail,
                partition_changes=changes,failed_previous=failed,selector=overlay,
                dedicated_openings={n:opened[n] for n in sorted(nets)},open_islands_in_window={
                    n:[i for i,g in enumerate(rows) if g['window_objects']] for n,rows in usb.items() if opened[n]})

def main():
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    assert sha(A/NAME)==ENTRY and sha(PARENT/NAME)==coupon.PARENT and sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    table=(A/'fp-lib-table').read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent))
    for folder in (PARENT,A):
        (folder/'fp-lib-table').write_text(table)
        u9.check_writers(folder/NAME)
        drc(folder)
    assert sha(A/NAME)==ENTRY and sha(PARENT/NAME)==coupon.PARENT
    ref=read(PARENT/'drc.json')
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    assert len(pairs)==921 and len(ref['violations'])==121 and len(ref['unconnected_items'])==287
    nets=read(ROOT/'prior-usb.json')['dedicated_pad_groups']
    parent,base=groups(load(PARENT)),groups(load(A))
    with ZipFile(ROOT/'previous.zip') as h:
        for folder,part,archived in [(PARENT,parent,PARENT.name),(A,base,'combined')]:
            assert encode(part)==h.read(archived+'/partitions.json')
            assert encode(sorted(signatures(read(folder/'drc.json')).elements()))==h.read(archived+'/signatures.json')
    assert [n for n in parent if parent[n]!=base[n]]==['USB_DP']
    entry_board=load(A)
    assert xy(pad(entry_board,'J1.A7').GetPosition())==list(START)
    stages,evidence={},{}
    def test(folder,expected):
        stages[folder.name]=verify(folder,ref,expected,pairs,nets,evidence)
    test(PARENT,parent)
    test(A,base)
    change(A,CUT,{OLD},TAILS)
    test(CUT,base)
    change(CUT,RAIL,set(),BEND)
    test(RAIL,base)
    # Check every restored stroke and its length before the D- launch.
    import math
    b=load(RAIL)
    tracks=trial.objects(b)
    for u,v in TRACES.items():
        t=tracks[u]
        assert t.GetWidth()==200000 and t.GetNetname()==POWER and t.GetLayer()==pcb.In3_Cu
        assert [xy(t.GetStart()),xy(t.GetEnd())]==[list(v['start']),list(v['end'])]
    assert sum(math.dist(v['start'],v['end']) for v in TRACES.values())-math.dist(PATH[0],PATH[-1])<=.332
    change(RAIL,B,set(),{**LAUNCH,**PTH})
    test(B,base)
    changed=difference(ids(A),ids(B))
    assert changed=={OLD,VIA}|TRACES.keys()|LAUNCH.keys()
    snapshot(B,INV,changed & ids(B).keys(),dict(reverse_to=ENTRY,changed=sorted(changed)))
    substitute(B,INV,ids(B),ids(A),changed)
    drc(INV)
    assert sha(INV/NAME)==ENTRY
    test(INV,base)
    for src,dst in [(A,CUT),(CUT,RAIL),(RAIL,B),(B,INV),(PARENT,B)]:
        a,z=ids(src),ids(dst)
        evidence[f'delta/{src.name}-{dst.name}.json']=encode({u:dict(before=a.get(u),after=z.get(u)) for u in sorted(difference(a,z))})
    archive(ROOT/'evidence.zip',evidence)
    write(ROOT/'summary.json',stages)

if __name__=='__main__':
    main()
