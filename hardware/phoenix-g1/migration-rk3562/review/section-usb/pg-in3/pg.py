"""Private SYS_3V3_PG transfer between two fixed PTHs on the RX2 combined PCB."""
from collections import Counter
import shutil
import subprocess

import pcbnew as pcb

import audit_u7
import coupon
import trial
from access import attached, TRACE, VIA, TAP
from audit import selector_check
from audit_u7 import pad, signatures
from back import difference, ids, substitute
from coupon import NAME, key, new_id, sha, xy
from coupon_verify import counts, groups
from junction import check_writers
from mechanical import immutable
from package import archive, encode
from run import INPUT, LAYOUT, ROOT, cli, drc, load, read, write
from u7 import MANIFEST, PARENT

ENTRY = '568fb0a7b39322d8e5b26848aa5eb3ea0c861fd279352bd9aefe4677fcd39c78'
PG = 'SYS_3V3_PG'
RAIL = 'ed604269-cde4-5694-95f2-4d1aca431c77'
CROSS = '9fcdb703-73ac-48e8-8afa-d99407b4dfa4'
GND = 'bcf77bc5-e0fb-4d6a-a6bb-5dfdbca344c1'
ENDS = ['58e6a443-6912-442c-ad41-f5c078b9cf11','29393d5d-b25b-44a8-b1e2-3be0f494d0a3']
BOX = (11.19,27.09,17.81,32.01)
PATH = [(11.3,31.9),(11.3,31.5),(13,29.8),(14.6,29.8),(14.95,30.15),(17.3,30.15),(17.7,29.75)]
LABELS = ['usb-pg-in3-'+str(i) for i in range(6)]
NEW = {new_id(label):[PG,'In3.Cu',.2,a,z] for label,a,z in zip(LABELS,PATH,PATH[1:])}
CUT, FINAL, INV = [ROOT/n for n in ('cut','combined','inverse')]
PINS = ['U17.4','R1301.1','TP14.1']
VBUS = 'VBUS_PROTECTED'


def preflight():
    check_writers(INPUT/NAME)
    assert sha(INPUT/NAME)==ENTRY and sha(PARENT/NAME)==coupon.PARENT
    assert sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    for f in trial.FILES[:2]:
        assert sha(INPUT/f)==sha(PARENT/f)
    tab=INPUT/'fp-lib-table'
    tab.write_text(tab.read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
    drc(INPUT)
    assert sha(INPUT/NAME)==ENTRY
    board=load(INPUT)
    tracks=trial.objects(board)
    old={key(t) for t in tracks.values() if t.GetNetname()==PG and t.GetLayer()==pcb.In1_Cu}
    assert len(old)==47 and CROSS in old and not old & NEW.keys() and not NEW.keys() & tracks.keys()
    assert all(trial.bounds(tracks[u],BOX) and tracks[u].GetWidth()==200000 for u in old)
    for u,site,net in zip([*ENDS,GND,TAP], [PATH[0],PATH[-1],(13.8,30.5),(13.2,25)], [PG,PG,'GND',VBUS]):
        t=tracks[u]
        assert isinstance(t,pcb.PCB_VIA) and tuple(xy(t.GetPosition()))==site and t.GetNetname()==net
    assert tracks[RAIL].GetWidth()==1500000 and tracks[RAIL].GetLayer()==pcb.In2_Cu and tracks[RAIL].GetNetname()==VBUS
    assert [xy(tracks[RAIL].GetStart()),xy(tracks[RAIL].GetEnd())]==[[12.5,25.95],[12.5,36]]
    return old


def before(src,dst,remove,add):
    check_writers(src/NAME)
    b=load(src)
    coupon.WINDOW=BOX
    inv=coupon.inventory(b)
    for pin in [*PINS,'U8.5','R601.1']:
        p=pad(b,pin)
        inv.setdefault(key(p),{}).update(pad=pin,xy=xy(p.GetPosition()),net=p.GetNetname())
    assert set(remove)<=inv.keys()
    dst.mkdir()
    write(dst/'before.json',dict(source=sha(src/NAME),window=BOX,visible_writers=0,
                                 objects=inv,remove=sorted(remove),insert=add))
    for f in trial.FILES:
        shutil.copyfile(src/f,dst/f)
    return b


def alter(src,dst,remove,add):
    b=before(src,dst,remove,add)
    tracks=trial.objects(b)
    for u in remove:
        b.Delete(tracks[u])
    if add:
        for label,a,z in zip(LABELS,PATH,PATH[1:]):
            coupon.trace(b,label,PG,pcb.In3_Cu,.2,a,z)
    pcb.SaveBoard(str(dst/NAME),b)
    drc(dst)
    assert difference(ids(src),ids(dst))==set(remove)|add.keys()
    assert immutable(dst/NAME)==immutable(INPUT/NAME)


def restore(old):
    initial,final=ids(INPUT),ids(FINAL)
    before(FINAL,INV,NEW,{u:initial[u] for u in sorted(old)})
    substitute(FINAL,INV,final,initial,old|NEW.keys())
    drc(INV)
    assert sha(INV/NAME)==ENTRY


def audit(folder,pairs,base,ref,nets,evidence):
    board=load(folder)
    part=groups(board)
    report=read(folder/'drc.json')
    cli('pcb','drc','--format','json','-o',folder/'reload.json',folder/NAME)
    again=read(folder/'reload.json')
    assert counts(again)==counts(report) and signatures(again)==signatures(report)
    for k in ('schematic_parity','ignored_checks'):
        assert again[k]==report[k]==ref[k]
    opened=counts(report)
    s=signatures(report)
    changed={n for n in part.keys()|base.keys() if part.get(n)!=base.get(n)}
    if folder==CUT:
        assert changed=={PG} and opened==counts(ref)+Counter({PG:1})
    else:
        assert not changed and opened==counts(ref) and s==signatures(ref)
    names={key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in board.GetPads()}
    def labels(net):
        return sorted(sorted(names[u] for u in g) for g in part[net])
    lookup={u:(net,i) for net,rows in part.items() for i,row in enumerate(rows) for u in row}
    failed=[pair for pair in pairs if lookup[key(pad(board,pair[0]))]!=lookup[key(pad(board,pair[1]))]]
    if folder==CUT:
        assert labels(PG)==[['R1301.1'],['TP14.1','U17.4']]
        assert failed==[['R1301.1','U17.4']]
        assert s-signatures(ref)==Counter({('via_dangling','warning',((ENDS[1],17.7,29.75),)):1})
        assert not signatures(ref)-s
    else:
        assert not failed and labels(PG)==[sorted(PINS)]
    assert len(part[VBUS])==1 and len(part[VBUS][0])==15
    assert {TAP,RAIL}<=attached(board,pad(board,'R601.1'))
    for pin,cap in [('U8.1','C603.2'),('U8.2','C604.2')]:
        assert key(pad(board,cap)) in attached(board,pad(board,pin))
    tracks=trial.objects(board)
    assert {TRACE,VIA}<=attached(board,pad(board,'U8.5')) and tracks[VIA].IsOnLayer(pcb.F_Cu)
    for pin,u in [('U8.3','693c6fad-3cf2-49e0-8879-e65612ed276b'),('U8.8','5280365d-6213-4488-9480-bce1f95cb2b1')]:
        assert u in attached(board,pad(board,pin))
    for u,site in zip(ENDS,(PATH[0],PATH[-1])):
        assert xy(tracks[u].GetPosition())==list(site)
    if folder!=CUT:
        assert set(ENDS)<=attached(board,pad(board,'U17.4'))
    selector=selector_check(folder,[p for p in pairs if p not in failed])
    audit_u7.BOX=BOX
    usb=audit_u7.net_inventory(board,nets,opened)
    assert not any(row['window_objects'] for rows in usb.values() for row in rows)
    for label,data in [('islands',part),('usb',usb),('drc-signatures',sorted(s.elements())),
                       ('open-counts',opened)]:
        evidence[folder.name+'/'+label+'.json']=encode(data)
    if folder!=INPUT:
        evidence[folder.name+'/before.json']=(folder/'before.json').read_bytes()
    return dict(sha256=sha(folder/NAME),islands=sum(map(len,part.values())),open=sum(opened.values()),
                open_nets=len(opened),drc=sum(s.values()),added=sorted((s-signatures(ref)).elements()),
                missing=sorted((signatures(ref)-s).elements()),pg=labels(PG),vbus=labels(VBUS),
                previous_pass=len(pairs)-len(failed),previous_failed=failed,selector=selector,
                usb={n:dict(open=opened[n],local_groups=[r['pads'] for r in rows if r['window_objects']]) for n,rows in usb.items()})


def main():
    old=preflight()
    ref=read(INPUT/'drc.json')
    base=groups(load(INPUT))
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    nets=counts(ref).keys() & read(ROOT/'prior-usb.json')['dedicated_pad_groups'].keys()
    assert (len(nets),len(pairs),len(ref['violations']),len(counts(ref)),len(ref['unconnected_items']),sum(map(len,base.values())))==(23,921,122,189,285,570)
    from misure import summary_drc
    from zipfile import ZipFile
    import json
    with ZipFile(ROOT/'rx2-evidence.zip') as history:
        assert json.loads(history.read('combined/groups.json'))==base
        assert json.loads(history.read('combined/drc.json'))==json.loads(encode(summary_drc(ref)))
    adopted=load(PARENT)
    ap=groups(adopted)
    ab=read(PARENT/'drc.json')
    assert set(ap)==set(base)
    assert {n for n in ap if ap[n]!=base[n]}=={'USB_TX2_P','USB_TX2_N'}
    for net,pin,cap in [('USB_TX2_P','U8.1','C603.2'),('USB_TX2_N','U8.2','C604.2')]:
        ai,bi=(key(pad(adopted,k)) for k in (pin,cap))
        rows=set(map(frozenset,ap[net]))
        first,second=[next(g for g in rows if u in g) for u in (ai,bi)]
        assert first!=second and (rows-{first,second})|{first|second}==set(map(frozenset,base[net]))
    assert signatures(ref)-signatures(ab)==Counter({('via_dangling','warning',((VIA,11.9,24.2),)):1})
    assert not signatures(ab)-signatures(ref)
    evidence={'adopted/islands.json':encode(ap),'adopted/open-items.json':encode(ab['unconnected_items']),
              'adopted/signatures.json':encode(sorted(signatures(ab).elements()))}
    stages={'adopted':dict(sha256=sha(PARENT/NAME),open=len(ab['unconnected_items']),open_nets=len(counts(ab)),
                           drc=len(ab['violations']),islands=sum(map(len,ap.values())))}
    def verify(folder):
        stages[folder.name]=audit(folder,pairs,base,ref,nets,evidence)
        write(ROOT/'summary.json',stages)
    verify(INPUT)
    alter(INPUT,CUT,old,{})
    verify(CUT)
    alter(CUT,FINAL,[],NEW)
    verify(FINAL)
    restore(old)
    verify(INV)
    for src,dst in [(INPUT,CUT),(CUT,FINAL),(INPUT,FINAL),(FINAL,INV)]:
        a,z=ids(src),ids(dst)
        evidence[f'delta/{src.name}-{dst.name}.json']=encode(dict(source=sha(src/NAME),destination=sha(dst/NAME),
            records={u:dict(before=a.get(u),after=z.get(u)) for u in sorted(difference(a,z))}))
    evidence['pairs.json']=encode(dict(previous=pairs,usb=audit_u7.USB))
    archive(ROOT/'evidence.zip',evidence)
    from geometry import geometry
    stages['geometry']=geometry(old)
    assert stages['geometry']['passes']
    write(ROOT/'summary.json',stages)


if __name__=='__main__':
    main()
