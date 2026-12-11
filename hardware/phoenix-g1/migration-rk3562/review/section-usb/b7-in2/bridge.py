"""Stage the authorized USB-C bridge and compare pad partitions after each native refill."""
import subprocess
from collections import Counter
from zipfile import ZipFile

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
from coupon_a7 import VIA as A7
from coupon_verify import counts, groups
from mechanical import immutable
from package import archive, encode
from run import LAYOUT, ROOT, cli, drc, load, read, write
from u7 import MANIFEST, PARENT

BASE, FINAL, INV = [ROOT / s for s in ('control','combined','inverse')]
ENTRY='b1eb3fdfd22d4072c1141d955f05809c525d3182e1b3ca16efc3cc540fc37ddc'
BOX=(4.29,16.34,9.16,21.21)
ENABLE,CC1,DM,CC2,DP='USB_MAIN_ENABLE','USB_CC1','USB_DM','USB_CC2','USB_DP'
CC_VIA='4b352c41-58d4-4276-a34f-6cade39070fc'
B7=new_id('usb-b7-in2-PTH')
SITE=(7.05,19.435)
CC_SITE=(7.145,20.56)
A7_SITE=(8.635,20.26)
OLD_CC=(7.05,20.55)
OLD={
 ENABLE:['cc9d802a-4bec-4b4d-85c8-bbeaace41112'],
 CC1:['b09680be-6f1b-4e80-b8f0-11af6d89dc3d'],
 DM:['17228e9c-1d0e-42b7-9337-72f460a77667','2af9587a-5885-45cd-9380-61bf1421ea98',
     '48c6ba69-bc5f-4414-86b6-52ad25602dc7','560473ef-2f78-4d9d-a757-c8d4d162496d',
     'dfc96d80-31d6-4311-b4a5-1a5e3df7a2da','f8b74c50-9749-474d-ba0e-515144dd91c1'],
 CC2:['0cd03017-7a47-435c-809c-0932accb433d','7f372472-26a8-5026-ba29-97e7bb422b01',CC_VIA], DP:[]}
ROUTES={
 ENABLE:[('B.Cu',[(9.05,16.45),(8.27,17.23),(7.87,17.23),(5.95,19.15),(5.95,19.55),(4.4,21.1)])],
 CC1:[('B.Cu',[(8.9,17.3),(8.45,17.75),(7.98,17.75),(6.45,19.28),(6.45,19.58),(6.5,19.7)])],
 DM:[('F.Cu',[(6.42,19.75),(6.65,19.745),SITE]),('In2.Cu',[SITE,A7_SITE])],
 CC2:[('F.Cu',[(6.85,20.75),CC_SITE]),('B.Cu',[CC_SITE,(7.2,20.55)])],
 DP:[('F.Cu',[(6.39,20.25),(6.77,20.18),(6.96,20.02),(7.26,19.93),(7.38,19.86),(7.94,19.5)])]}
NEW={n:{} for n in ROUTES}
for net,branches in ROUTES.items():
    for layer,path in branches:
        NEW[net].update(a6.chain('b7-bridge-'+net+layer,net,layer,path))
for net,uid,at in [(DM,B7,SITE),(CC2,CC_VIA,CC_SITE)]:
    NEW[net][uid]=dict(net=net,layer='PTH',xy=at,diameter=.45,drill=.2)
LOCAL={ENABLE:['U15.2','R1102.1','U19.4'],CC1:['J1.A5','U9.4','U6.2'],CC2:['J1.B5','U9.5','U6.1'],
       DM:['J1.B7','J1.A7'],DP:['J1.B6','J1.A6','U9.1'],'GND':['U9.3','U9.8','C1105.2']}

def snapshot(src,dst,remove,plan):
    b=u9.before(src,dst,remove,plan)
    data=read(dst/'before.json')
    for land in b.GetPads():
        uid=key(land)
        if uid in data['objects']:
            row=data['objects'][uid]
            row.pop('layer',None)
            row['copper_layers']=[b.GetLayerName(l) for l in b.GetEnabledLayers().CuStack() if land.IsOnLayer(l)]
    data['source_records']={uid:idsrc for uid,idsrc in ids(src).items() if uid in remove}
    write(dst/'before.json',data)
    return b

def edit(src,dst,net,remove,insert):
    b=snapshot(src,dst,remove,dict(net=net,remove=remove,insert=insert))
    tracks=trial.objects(b)
    for uid in remove:
        t=tracks[uid]
        assert t.GetNetname()==net and trial.bounds(t,BOX)
        if uid==CC_VIA:
            assert xy(t.GetPosition())==list(OLD_CC) and t.GetDrillValue()==200000 and t.GetWidth(pcb.F_Cu)==450000
        else:
            assert t.GetWidth()==200000
        b.Delete(t)
    for uid,r in insert.items():
        if r['layer']=='PTH':
            t=pcb.PCB_VIA(b)
            t.SetViaType(pcb.VIATYPE_THROUGH)
            t.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
            t.SetPosition(point(*r['xy']))
            t.SetWidth(450000)
            t.SetDrill(200000)
            t.SetNet(b.FindNet(net))
            t.SetUuid(pcb.KIID(uid))
            b.Add(t)
        else:
            coupon.trace(b,r['label'],net,b.GetLayerID(r['layer']),.2,r['start'],r['end'])
    objects=trial.objects(b)
    assert all(trial.bounds(objects[u],BOX) for u in insert)
    pcb.SaveBoard(str(dst/NAME),b)
    drc(dst)
    a,z=ids(src),ids(dst)
    assert difference(a,z)==set(remove)|insert.keys()

def audit(folder,ref,reference,pairs,nets,evidence,cut=None):
    board=load(folder)
    cli('pcb','drc','--format','json','-o',folder/'reload.json',folder/NAME)
    r=read(folder/'reload.json')
    filled=read(folder/'drc.json')
    sig,opened=signatures(r),counts(r)
    assert sig==signatures(filled) and opened==counts(filled)
    assert all(r[k]==filled[k]==ref[k] for k in ('schematic_parity','ignored_checks'))
    assert immutable(folder/NAME)==immutable(BASE/NAME)
    assert all(sha(folder/f)==sha(BASE/f) for f in trial.FILES)
    part,failed=u9.partitions(board,pairs,reference)
    changed={n for n in part if part[n]!=reference[n]}
    labels={key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in board.GetPads()}
    delta={n:{k:sorted(sorted(labels[u] for u in g) for g in rows) for k,rows in
              [('before',reference[n]),('after',part[n])]} for n in changed}
    islands={u:(n,i) for n,rows in part.items() for i,g in enumerate(rows) for u in g}
    def group(pin): return islands[key(pad(board,pin))]
    for n,pins in LOCAL.items():
        if n not in (cut,DP):
            assert len({group(p) for p in pins})==1,(folder,n)
    assert group('J1.A6')==group('U9.1')!=group('U1.AF27')
    assert group('J1.A7')!=group('U9.2')
    assert group('J1.A7')!=group('U1.AF26')
    assert (group('J1.B6')==group('J1.A6'))==(folder==FINAL)
    native_added=sorted((sig-signatures(ref)).elements())
    removed=sorted((signatures(ref)-sig).elements())
    if not cut:
        assert not failed
        assert changed==({DP} if folder==FINAL else set())
        if folder==FINAL:
            before=set(map(frozenset,reference[DP]))
            first,second=[next(g for g in before if key(pad(board,k)) in g) for k in ('J1.B6','J1.A6')]
            assert set(map(frozenset,part[DP]))==(before-{first,second})|{first|second}
        after_bridge=folder.name in ('dm','cc2','combined')
        if after_bridge:
            assert removed==[('via_dangling','warning',((A7,*A7_SITE),))]
            connected={key(o) for o in board.GetConnectivity().GetConnectedItems(pad(board,'J1.B7'))}
            assert {A7,B7}|NEW[DM].keys()<=connected
        else:
            assert not removed
        assert not native_added,(folder,native_added)
        assert opened==counts(ref)-(Counter({DP:1}) if folder==FINAL else Counter())
    else:
        assert changed=={cut} and len(part[cut])==len(reference[cut])+1
    overlay=selector_check(folder,[p for p in pairs if p not in failed])
    for name,value in [('partitions',part),('signatures',sorted(sig.elements())),('opens',opened),
                       ('usb',audit_u7.net_inventory(board,nets,opened))]:
        evidence[f'{folder.name}/{name}.json']=encode(value)
    if (folder/'before.json').exists():
        evidence[f'{folder.name}/before.json']=(folder/'before.json').read_bytes()
    result=dict(sha256=sha(folder/NAME),opens=sum(opened.values()),nets=len(opened),islands=sum(map(len,part.values())),
                signatures=sum(sig.values()),added=native_added,removed=removed,partition_changes=delta,
                previous_failed=failed,selector=overlay)
    print(folder.name,result['opens'],result['islands'],result['signatures'],flush=True)
    return result

def main():
    from geometry import measure
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    assert sha(BASE/NAME)==ENTRY and sha(PARENT/NAME)==coupon.PARENT and sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    u9.BOX=audit_u7.BOX=BOX
    table=BASE/'fp-lib-table'
    table.write_text(table.read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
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
    assert len(pairs)==921 and len(nets)==45
    evidence,stages={},{}
    def verify(folder,cut=None):
        stages[folder.name]=audit(folder,ref,reference,pairs,nets,evidence,cut)
    verify(BASE)
    (PARENT/'fp-lib-table').write_text(table.read_text())
    drc(PARENT)
    assert sha(PARENT/NAME)==coupon.PARENT
    adopted=read(PARENT/'drc.json')
    adopted_part=groups(load(PARENT))
    assert set(adopted_part)==set(reference)
    assert {n for n in reference if reference[n]!=adopted_part[n]}=={DP}
    assert counts(adopted)==counts(ref)+Counter({DP:1})
    prior=signatures(adopted)
    assert not prior-signatures(ref) and sum(prior.values())==121
    assert signatures(ref)-prior==Counter({('via_dangling','warning',((A7,*A7_SITE),)):1})
    evidence['adopted/partitions.json']=encode(adopted_part)
    evidence['adopted/signatures.json']=encode(sorted(prior.elements()))
    evidence['adopted/opens.json']=encode(counts(adopted))
    evidence['adopted/usb.json']=encode(audit_u7.net_inventory(load(PARENT),nets,counts(adopted)))
    src=BASE
    for net,name in [(ENABLE,'enable'),(CC1,'cc1'),(DM,'dm'),(CC2,'cc2'),(DP,'combined')]:
        if OLD[net]:
            cut=ROOT/('cut-'+name)
            edit(src,cut,net,OLD[net],{})
            verify(cut,net)
            src=cut
        dst=ROOT/name
        edit(src,dst,net,[],NEW[net])
        verify(dst)
        src=dst
    old,last=ids(BASE),ids(FINAL)
    changed=difference(old,last)
    assert changed==set().union(*OLD.values(),*NEW.values())
    evidence['delta.json']=encode({u:dict(before=old.get(u),after=last.get(u)) for u in sorted(changed)})
    snapshot(FINAL,INV,changed & last.keys(),dict(restore=ENTRY))
    substitute(FINAL,INV,last,old,changed)
    drc(INV)
    assert sha(INV/NAME)==ENTRY
    verify(INV)
    diagnostic=measure(FINAL,True)
    accepted=measure(ROOT/'dm',False)
    assert not diagnostic['passes'] and accepted['passes'], (diagnostic['tests'],accepted['tests'])
    d=ids(ROOT/'dm')
    evidence['dm/delta.json']=encode({u:dict(before=old.get(u),after=d.get(u)) for u in sorted(difference(old,d))})
    write(ROOT/'summary.json',dict(stages=stages,geometry=diagnostic,dm_geometry=accepted))
    archive(ROOT/'evidence.zip',evidence)

if __name__=='__main__': main()
