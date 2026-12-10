"""Reproduce the two-joint VBUS detour, RX2 launch and record-level inverse."""
from collections import Counter
import shutil
import subprocess

import pcbnew as pcb

import artwork
import audit_u7
import coupon
import trial
from audit import selector_check
from audit_u7 import normalized, pad, signatures
from back import difference, ids
from coupon import NAME, key, new_id, point, sha, xy
from coupon_verify import counts, groups
from junction import check_writers
from mechanical import immutable
from misure import summary_drc
from package import archive, encode
from run import INPUT, LAYOUT, ROOT, cli, drc, export, load, read, write
from u7 import MANIFEST, PARENT

BOX = (11.65, 21.84, 13.86, 26.71)
ENTRY = '459abe1529c811790326d10a6a9af3f67dd7ab84e4767f658052e3ab4c1fbed1'
TRUNK = 'bbe209f3-bc9c-4325-b4c8-50f0de1953d4'
TAP = '13b3d7d3-d2f9-432c-adc7-5b58f053fd28'
ORIENT = '9300ce81-5c54-49b6-9f25-77b98dad0d68'
POWER, RX = 'VBUS_PROTECTED', 'USB_RX2_N'
SITE = (11.9, 24.2)
PIN = (12.05, 25.6)
PATH = [(12.5,11), (12.5,22.6), (13.1,23.2), (13.1,24.95), (12.5,25.95), (12.5,36)]
# The final diagonal has unequal dx,dy. The register specifies its endpoints.
SEG = [new_id('rx2-rail-'+str(i)) for i in range(5)]
TRACE, VIA = [new_id('rx2-access-'+s) for s in ('trace','via')]
RAIL = ROOT/'rail'
CUT = ROOT/'cut'
COMBINED = ROOT/'combined'
INVERSE = ROOT/'inverse'


def attached(board, obj):
    return {key(o) for o in board.GetConnectivity().GetConnectedItems(obj)} | {key(obj)}


def stage(src, dst, remove, add):
    check_writers(src/NAME)
    b = load(src)
    coupon.WINDOW = BOX
    inv = coupon.inventory(b)
    for pin in ('U8.5', 'R601.1', 'U8.3', 'U8.8', 'J1.A10', 'U6.18'):
        p = pad(b, pin)
        inv.setdefault(key(p), {}).update(pad=pin, net=p.GetNetname(), xy=xy(p.GetPosition()))
    for p in b.GetPads():
        if key(p) in inv:
            inv[key(p)]['copper_layers'] = [b.GetLayerName(l) for l in b.GetEnabledLayers().CuStack() if p.IsOnLayer(l)]
    tracks = trial.objects(b)
    for u in (TAP, ORIENT):
        t = tracks[u]
        inv.setdefault(u, {}).update(net=t.GetNetname(), xy=xy(t.GetPosition()), diameter=t.GetWidth(pcb.In2_Cu)/1e6,
                                     drill=t.GetDrillValue()/1e6)
    assert xy(tracks[TAP].GetPosition()) == [13.2,25] and tracks[TAP].GetNetname() == POWER
    assert xy(tracks[ORIENT].GetPosition()) == [14.3,24.9] and tracks[ORIENT].GetNetname() == 'USB_ORIENTATION'
    if TRUNK in tracks:
        t = tracks[TRUNK]
        assert (xy(t.GetStart()),xy(t.GetEnd())) == (list(PATH[0]),list(PATH[-1]))
        assert t.GetNetname()==POWER and t.GetWidth()==1500000 and t.GetLayer()==pcb.In2_Cu
    assert xy(pad(b,'U8.5').GetPosition())==list(PIN) and pad(b,'U8.5').GetNetname()==RX
    assert not set(add)&tracks.keys() and set(remove)<=inv.keys()
    dst.mkdir()
    write(dst/'before.json', dict(source=sha(src/NAME), window_mm=BOX, visible_writers=0,
                                  objects=inv, remove=remove, add=add))
    for f in trial.FILES:
        shutil.copyfile(src/f,dst/f)
    return b


def alter(src, dst, remove, indices=(), launch=False):
    add = {SEG[i]:[POWER,'In2.Cu',1.5,PATH[i],PATH[i+1]] for i in indices}
    if launch:
        add.update({TRACE:[RX,'B.Cu',.2,PIN,SITE], VIA:[RX,'F.Cu/B.Cu',.45,.2,SITE]})
    b = stage(src,dst,remove,add)
    tracks = trial.objects(b)
    for u in remove:
        b.Delete(tracks[u])
    for i in indices:
        coupon.trace(b,'rx2-rail-'+str(i),POWER,pcb.In2_Cu,1.5,PATH[i],PATH[i+1])
    if launch:
        coupon.trace(b,'rx2-access-trace',RX,pcb.B_Cu,.2,PIN,SITE)
        v = pcb.PCB_VIA(b)
        v.SetUuid(pcb.KIID(VIA))
        v.SetViaType(pcb.VIATYPE_THROUGH)
        v.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
        v.SetPosition(point(*SITE))
        v.SetWidth(450000)
        v.SetDrill(200000)
        v.SetNet(b.FindNet(RX))
        b.Add(v)
    pcb.SaveBoard(str(dst/NAME),b)
    drc(dst)
    assert difference(ids(src),ids(dst))==set(remove)|add.keys()
    assert immutable(dst/NAME)==immutable(INPUT/NAME)


def inverse():
    removed = [*SEG, TRACE, VIA]
    stage(COMBINED,INVERSE,removed,{TRUNK:[POWER,'In2.Cu',1.5,PATH[0],PATH[-1]]})
    raw = (COMBINED/NAME).read_text()
    old, new = ids(INPUT), ids(COMBINED)
    for u in removed:
        assert raw.count(new[u])==1
        raw=raw.replace(new[u],'')
    after = list(old)[list(old).index(TRUNK)+1]
    assert raw.count(old[after])==1
    (INVERSE/NAME).write_text(raw.replace(old[after],old[TRUNK]+old[after]))
    drc(INVERSE)
    assert sha(INVERSE/NAME)==ENTRY


def topology(folder, pairs, reference, base, nets, evidence):
    b = load(folder)
    part = groups(b)
    report = read(folder/'drc.json')
    cli('pcb','drc','--format','json','-o',folder/'reload.json',folder/NAME)
    again = read(folder/'reload.json')
    assert signatures(report)==signatures(again) and counts(report)==counts(again)
    assert all(report[k]==again[k] for k in ('schematic_parity','ignored_checks'))
    opened = counts(report)
    delta = signatures(report)-signatures(reference)
    missing = signatures(reference)-signatures(report)
    if folder!=CUT:
        expected = Counter({('via_dangling','warning',((VIA,*SITE),)):1}) if folder==COMBINED else Counter()
        assert part==base and counts(reference)==opened and delta==expected and not missing
    else:
        assert all(part[n]==base[n] for n in base if n!=POWER)
    members = {u:(n,i) for n,rows in part.items() for i,row in enumerate(rows) for u in row}
    def joined(a,z):
        return members[key(pad(b,a))]==members[key(pad(b,z))]
    by_name={key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in b.GetPads()}
    power_pads=sorted(sorted(by_name[u] for u in g) for g in part[POWER])
    if folder==CUT:
        expected_south={'U24.4','U24.5','U24.6','U24.7','U24.8','U6.30','R601.1','C605.1','C1902.1'}
        expected_north={'C1201.1','U15.3','U11.3','C1101.1','U11.1','U15.4'}
        assert set(map(frozenset,power_pads))=={frozenset(expected_south),frozenset(expected_north)}
    failed=[p for p in pairs if not joined(*p)]
    assert not failed
    assert joined('U8.1','C603.2') and joined('U8.2','C604.2')
    assert not joined('J1.A10','U8.5') and not joined('U8.5','U6.18')
    returns={pin:uid in attached(b,pad(b,pin)) for pin,uid in (
        ('U8.3','693c6fad-3cf2-49e0-8879-e65612ed276b'),('U8.8','5280365d-6213-4488-9480-bce1f95cb2b1'))}
    assert all(returns.values())
    selector = selector_check(folder,[p for p in pairs if p not in failed])
    assert len(selector['pairs'])==4
    tracks=trial.objects(b)
    rail=attached(b,pad(b,'R601.1'))
    in3=sorted(k for k in rail&tracks.keys() if tracks[k].GetLayer()==pcb.In3_Cu)
    if folder!=CUT:
        assert TAP in rail and in3
        assert set(SEG if folder in (RAIL,COMBINED) else [TRUNK])<=rail
    if folder==COMBINED:
        assert {VIA,TRACE}<=attached(b,pad(b,'U8.5')) and tracks[VIA].IsOnLayer(pcb.F_Cu)
    audit_u7.BOX=BOX
    window_groups=audit_u7.net_inventory(b,nets,opened)
    accessible={n:[[p['pin'] for p in g['pads']] for g in rows if g['window_objects']] for n,rows in window_groups.items()}
    if folder==COMBINED:
        assert {n:gs for n,gs in accessible.items() if gs}=={'USB_RX2_N':[['U8.5']],'USB_RX2_P':[['U8.4']]}
    for name,value in [('groups',part),('usb',window_groups),('drc',summary_drc(report))]:
        evidence[folder.name+'/'+name+'.json']=encode(value)
    if (folder/'before.json').exists():
        evidence[folder.name+'/before.json']=(folder/'before.json').read_bytes()
    return dict(sha256=sha(folder/NAME),open=sum(opened.values()),nets=len(opened),islands=sum(map(len,part.values())),
                vbus_pads=power_pads,accessible=accessible,previous_pass=len(pairs)-len(failed),previous_failed=failed,selector=selector,
                new_signatures=sorted(delta.elements()),removed_signatures=sorted(missing.elements()),drc=len(report['violations']),
                U8_returns=returns, R601_tap=TAP in rail, R601_In3=in3,
                R601_trunk_objects=sorted(rail & set([TRUNK,*SEG])))


def main():
    from measure import rail_checks, references, coupon_checks
    assert sha(INPUT/NAME)==ENTRY and sha(PARENT/NAME)==coupon.PARENT
    assert sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    for f in ('phy-joint.kicad_pro','phy-joint.kicad_dru'):
        assert sha(INPUT/f)==sha(PARENT/f)
    tab=INPUT/'fp-lib-table'
    tab.write_text(tab.read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
    drc(INPUT)
    assert sha(INPUT/NAME)==ENTRY
    reference=read(INPUT/'drc.json')
    assert signatures(reference)==signatures(read(PARENT/'drc.json')) and len(reference['violations'])==121
    base=groups(load(INPUT))
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    nets=counts(reference).keys() & read(ROOT/'prior-usb.json')['dedicated_pad_groups'].keys()
    assert len(pairs)==921 and len(nets)==23
    evidence={}
    arts={}
    stages={}
    def verify(folder,plot=False):
        stages[folder.name]=topology(folder,pairs,reference,base,nets,evidence)
        if plot:
            export(folder)
            artwork.verify_strokes(load(folder),folder)
            for ext,sub in [('gbr','gerber'),('drl','drill')]:
                for f in (folder/sub).glob('*.'+ext):
                    arts[f'{folder.name}/{sub}/{f.name}']=normalized(f.read_bytes())
        write(ROOT/'summary.json',stages)
    verify(INPUT,True)
    alter(INPUT,CUT,[TRUNK],(0,4))
    verify(CUT)
    alter(CUT,RAIL,[],(1,2,3))
    verify(RAIL,True)
    stages['rail']['geometry']=rail_checks(RAIL)
    assert stages['input']['R601_In3']==stages['rail']['R601_In3']
    rail_ref=references(RAIL)
    assert not rail_ref['rail_between_joints']['outside_VBUS_antipad_um2']
    assert not any(rail_ref[l]['loss_under_fixed_um2'] for l in ('In1','In4'))
    stages['rail']['reference']=rail_ref
    alter(RAIL,COMBINED,[],launch=True)
    verify(COMBINED,True)
    stages['combined']['geometry']=coupon_checks()
    assert stages['combined']['geometry']['passes']
    inverse()
    verify(INVERSE)
    for src,dst in ((INPUT,CUT),(CUT,RAIL),(INPUT,RAIL),(RAIL,COMBINED),(COMBINED,INVERSE)):
        a,z=ids(src),ids(dst)
        changes=sorted(difference(a,z))
        evidence['delta/'+src.name+'-'+dst.name+'.json']=encode(dict(
            source=sha(src/NAME),destination=sha(dst/NAME),
            records={u:dict(before=a.get(u),after=z.get(u)) for u in changes}))
    evidence['pairs.json']=encode(dict(previous=pairs,selector=audit_u7.USB))
    archive(ROOT/'evidence.zip',evidence)
    archive(ROOT/'artwork.zip',arts)
    write(ROOT/'summary.json',stages)

if __name__=='__main__':
    main()
