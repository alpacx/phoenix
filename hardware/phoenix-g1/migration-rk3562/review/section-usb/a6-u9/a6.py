"""Reproduce the two ordered USB deltas and compare every pad partition."""
from collections import Counter
import json
import shutil
import subprocess
from zipfile import ZipFile

import pcbnew as pcb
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
from run import INPUT, LAYOUT, ROOT, cli, drc, export, load, read, write
from u7 import MANIFEST, PARENT

ENTRY = '7940516568b3248d81f84fe97901ffd67e1a0c53a3350094b713c4d834fc7832'
OLD = {'91b792df-6f39-409d-9c58-8d573b6e17a1': ((7.05,20.55),(8.2,20.55)),
       'f32ab76b-213c-40d4-855f-fba2ebf53215': ((8.2,20.55),(9.6,19.15))}
CC, DP = 'USB_CC2', 'USB_DP'
CC_PATH = [(7.05,20.55),(7.2,20.55),(8.63,19.12),(9.57,19.12),(9.6,19.15)]
SITES = [(8.97,19.68),(8.65,16.05)]
DP_PATH = [SITES[0],(9.5,19.68),(10.35,18.83),(10.35,17.2),(9.2,16.05),SITES[1]]
BOX = (6.94,15.81,10.72,20.66)
CUT,POSE,FINAL,INV = [ROOT/n for n in ('cut','cc2','combined','inverse')]
pins = ['J1.A6','U9.1','J1.B6','U1.AF27','J1.A7','J1.B7','U9.3','U9.8','J1.B5','U9.5','U6.1']

def chain(label, net, layer, path):
    return {new_id(label+str(i)):dict(label=label+str(i),net=net,layer=layer,start=a,end=z,width=.2)
            for i,(a,z) in enumerate(zip(path,path[1:]))}

RELAY=chain('cc2-a6-',CC,'B.Cu',CC_PATH)
JOIN=chain('dp-a6-inner-',DP,'In2.Cu',DP_PATH)
for i,(pin,site) in enumerate(zip([(7.94,19.5),(10.6,16)],SITES)):
    JOIN.update(chain('dp-a6-front-'+str(i),DP,'F.Cu',[pin,site]))
    JOIN[new_id('dp-a6-via-'+str(i))]=dict(net=DP,layer='PTH',xy=site,diameter=.45,drill=.2)

def snapshot(src,dst,remove,insert):
    check_writers(src/NAME)
    b=load(src)
    coupon.WINDOW=BOX
    inv=coupon.inventory(b)
    for pin in pins:
        p=pad(b,pin)
        inv.setdefault(key(p),{}).update(pad=pin,xy=xy(p.GetPosition()),net=p.GetNetname())
    assert set(remove)<=inv.keys()
    dst.mkdir()
    write(dst/'before.json',dict(source=sha(src/NAME),window=BOX,objects=inv,
          remove=sorted(remove),insert=insert,visible_writers=0))
    for f in trial.FILES:
        shutil.copyfile(src/f,dst/f)
    return b

def alter(src,dst,remove,insert):
    b=snapshot(src,dst,remove,insert)
    tracks=trial.objects(b)
    assert not tracks.keys() & insert.keys()
    for u in remove:
        t=tracks[u]
        assert t.GetNetname()==CC and t.GetLayer()==pcb.B_Cu and t.GetWidth()==200000 and trial.bounds(t,BOX)
        assert tuple(map(tuple,(xy(t.GetStart()),xy(t.GetEnd()))))==OLD[u]
        b.Delete(t)
    for u,v in insert.items():
        if v['layer']=='PTH':
            via=pcb.PCB_VIA(b)
            via.SetUuid(pcb.KIID(u))
            via.SetViaType(pcb.VIATYPE_THROUGH)
            via.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
            via.SetPosition(point(*v['xy']))
            via.SetWidth(450000)
            via.SetDrill(200000)
            via.SetNet(b.FindNet(DP))
            b.Add(via)
        else:
            coupon.trace(b,v['label'],v['net'],b.GetLayerID(v['layer']),v['width'],v['start'],v['end'])
    assert all(trial.bounds(trial.objects(b)[u],BOX) for u in insert)
    pcb.SaveBoard(str(dst/NAME),b)
    drc(dst)
    assert difference(ids(src),ids(dst))==set(remove)|insert.keys()

def audit(folder,ref,original,previous,nets,evidence):
    b=load(folder)
    part=groups(b)
    report=read(folder/'drc.json')
    cli('pcb','drc','--format','json','-o',folder/'reload.json',folder/NAME)
    again=read(folder/'reload.json')
    for k in ('schematic_parity','ignored_checks'):
        assert again[k]==report[k]==ref[k]
    assert signatures(report)==signatures(again) and counts(report)==counts(again)
    names={key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in b.GetPads()}
    delta={n:dict(before=original[n],after=part[n]) for n in original if original[n]!=part[n]}
    assert part.keys()==original.keys()
    if folder==CUT:
        assert set(delta)=={CC} and len(part[CC])==len(original[CC])+1
    elif folder==FINAL:
        u,v=(key(pad(b,p)) for p in pins[:2])
        rows=set(map(frozenset,original[DP]))
        a,z=[next(g for g in rows if k in g) for k in (u,v)]
        assert set(delta)=={DP} and a!=z and set(map(frozenset,part[DP]))==(rows-{a,z})|{a|z}
    else:
        assert not delta
    diff=signatures(report)-signatures(ref)
    missing=signatures(ref)-signatures(report)
    if folder==FINAL:
        assert not diff and not missing and counts(ref)==counts(report)+Counter({DP:1})
    if folder in (POSE,INV):
        assert not diff and not missing and counts(ref)==counts(report)
    islands={u:(n,i) for n,rows in part.items() for i,g in enumerate(rows) for u in g}
    failed=[pair for pair in previous if islands[key(pad(b,pair[0]))]!=islands[key(pad(b,pair[1]))]]
    if folder!=CUT: assert not failed
    direct=lambda pin: {key(o) for o in b.GetConnectivity().GetConnectedItems(pad(b,pin))}
    assert key(pad(b,'J1.B7')) in direct('J1.A7')
    local_returns={}
    shared=['01b69d23-3c32-41e4-9a96-bb01bd86077f','43034247-3b01-496a-ac9b-1c778d5b1a53',
            'd62fbb5c-90e0-4f82-9c16-943a0a3b7cd7']
    for pin,branch in [('U9.3','6a27e0be-b42e-4aae-8e06-8a755311496f'),('U9.8','4376e59a-2f18-406f-bab8-12a256a946e2')]:
        local_returns[pin]=[branch,*shared]
        assert set(local_returns[pin])<=direct(pin)
    if folder!=CUT:
        assert {key(pad(b,p)) for p in ('U6.1','U9.5')}<=direct('J1.B5')
    overlay=selector_check(folder,[p for p in previous if p not in failed])
    assert immutable(folder/NAME)==immutable(INPUT/NAME)
    audit_u7.BOX=BOX
    opened=counts(report)
    inventory=audit_u7.net_inventory(b,nets,opened)
    for label,data in [('islands',part),('signatures',sorted(signatures(report).elements())),
                       ('open-counts',opened),('usb-islands',inventory)]:
        evidence[folder.name+'/'+label+'.json']=encode(data)
    if folder!=INPUT: evidence[folder.name+'/before.json']=(folder/'before.json').read_bytes()
    def labels(n): return sorted(sorted(names[u] for u in g) for g in part[n])
    if folder==CUT:
        assert labels(CC)==[['J1.B5'],['U6.1','U9.5']]
        assert not missing and diff==Counter({
            ('track_dangling','warning',(('39a1babf-5dd2-4d91-8349-1e7e0d4e2b93',9.6,19.15),)):1,
            ('via_dangling','warning',(('4b352c41-58d4-4276-a34f-6cade39070fc',7.05,20.55),)):1})
    result=dict(sha256=sha(folder/NAME),islands=sum(map(len,part.values())),opens=sum(opened.values()),
                open_nets=len(opened),signatures=sum(signatures(report).values()),added=sorted(diff.elements()),
                removed=sorted(missing.elements()),previous=len(previous)-len(failed),failed=failed,
                selector=overlay,cc2=labels(CC),dp=labels(DP),dm=labels('USB_DM'),returns=local_returns)
    print(folder.name,result['islands'],result['opens'],result['signatures'],result['added'],flush=True)
    return result

def main():
    check_writers(INPUT/NAME)
    assert sha(INPUT/NAME)==ENTRY and sha(PARENT/NAME)==coupon.PARENT
    assert sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    for f in trial.FILES[:2]: assert sha(INPUT/f)==sha(PARENT/f)
    tab=INPUT/'fp-lib-table'
    tab.write_text(tab.read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
    drc(INPUT)
    assert sha(INPUT/NAME)==ENTRY
    ref=read(INPUT/'drc.json')
    b=load(INPUT)
    original=groups(b)
    previous=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    dedicated=read(ROOT/'prior-usb.json')['dedicated_pad_groups'].keys()
    nets=counts(ref).keys() & dedicated
    assert len(dedicated)==45 and all(len(original[n])==1 for n in dedicated-nets)
    assert (len(nets),len(previous),len(ref['violations']),len(counts(ref)),len(ref['unconnected_items']),sum(map(len,original.values())))==(23,921,122,189,285,570)
    adopted=groups(load(PARENT))
    adopted_report=read(PARENT/'drc.json')
    assert (len(adopted_report['unconnected_items']),len(counts(adopted_report)),len(adopted_report['violations']))==(287,189,121)
    assert {n for n in adopted if adopted[n]!=original[n]}=={'USB_TX2_P','USB_TX2_N'}
    for first,last in [('U8.1','C603.2'),('U8.2','C604.2')]:
        u,v=(key(pad(b,p)) for p in (first,last))
        assert not any({u,v}<=set(g) for g in adopted[pad(b,first).GetNetname()])
        assert any({u,v}<=set(g) for g in original[pad(b,first).GetNetname()])
    with ZipFile(ROOT/'parent-evidence.zip') as h:
        assert adopted==json.loads(h.read('adopted/islands.json'))
        assert original==json.loads(h.read('combined/islands.json'))
        assert json.loads(encode(sorted(signatures(ref).elements())))==json.loads(h.read('combined/drc-signatures.json'))
    assert [xy(pad(b,p).GetPosition()) for p in pins[:2]]==[[7.94,19.5],[10.6,16]]
    evidence={'verified-closed.json':encode({n:original[n] for n in sorted(dedicated-nets)}),
              'pairs.json':encode(dict(previous=previous,selector=audit_u7.USB))}
    stages={}
    def verify(folder):
        stages[folder.name]=audit(folder,ref,original,previous,nets,evidence)
        write(ROOT/'summary.json',stages)
    verify(INPUT)
    for src,dst,remove,insert in ((INPUT,CUT,OLD,{}),(CUT,POSE,{},RELAY),(POSE,FINAL,{},JOIN)):
        alter(src,dst,remove,insert)
        verify(dst)
    initial,final=ids(INPUT),ids(FINAL)
    changed=difference(initial,final)
    assert changed==OLD.keys()|RELAY.keys()|JOIN.keys()
    snapshot(FINAL,INV,RELAY.keys()|JOIN.keys(),{u:initial[u] for u in OLD})
    substitute(FINAL,INV,final,initial,changed)
    drc(INV)
    assert sha(INV/NAME)==ENTRY
    verify(INV)
    for src,dst in [(INPUT,CUT),(CUT,POSE),(POSE,FINAL),(INPUT,FINAL),(FINAL,INV)]:
        a,z=ids(src),ids(dst)
        evidence[f'delta/{src.name}-{dst.name}.json']=encode({u:dict(before=a.get(u),after=z.get(u)) for u in sorted(difference(a,z))})
    archive(ROOT/'evidence.zip',evidence)
    from metrology import measure
    stages['geometry']=measure()
    assert stages['geometry']['passes']
    write(ROOT/'summary.json',stages)

if __name__=='__main__':
    main()
