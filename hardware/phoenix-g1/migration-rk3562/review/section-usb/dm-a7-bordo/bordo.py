"""Reproduce the A7 launch edit and compare every stage with coupon B."""
import math
import subprocess
from collections import Counter
from zipfile import ZipFile

import pcbnew as pcb

import artwork
import audit_u7
import coupon
import copper_plot as plot
import trial
import u9
from audit import plane_screen, selector_check
from audit_u7 import normalized, pad, signatures
from back import difference, ids
from contours import compare
from coupon import NAME, key, point, sha, xy
from coupon_a7 import SITE, VIA, DM, POWER
from coupon_verify import counts, groups
from mechanical import immutable
from package import archive, encode
from run import LAYOUT, ROOT, cli, drc, export, load, read, write
from u7 import MANIFEST, PARENT
from verify_tx2 import drill_shapes, hole_gap

BASE, CUT, FINAL, INV = [ROOT / s for s in ('control','cut','combined','inverse')]
ENTRY = 'd1d99a33d85e3613f8d60efdbf9d019db29858bbd971cb67974e065782a970db'
TRACE = '8d673f05-eca8-5c1f-bbd8-8d6f0bb10a4e'
OLD, NEW = (7.94,20.5), (7.94,20.37)
BOX = (7.83,20.15,8.74,20.61)


def check_trace(t, start):
    assert key(t)==TRACE and t.GetNetname()==DM and t.GetLayer()==pcb.F_Cu
    assert t.GetWidth()==200000 and xy(t.GetStart())==list(start) and xy(t.GetEnd())==list(SITE)
    assert trial.bounds(t,BOX)


def edit(src, dst, start):
    u9.BOX=BOX
    before=ids(src)
    present=TRACE in before
    b=u9.before(src,dst,{TRACE} if present else set(),dict(uuid=TRACE, net=DM, start=start,
                end=SITE, width_mm=.2, layer='F.Cu', operation='remove' if start is None else 'set launch'))
    if present:
        t=trial.objects(b)[TRACE]
        check_trace(t, NEW if src==FINAL else OLD)
    else:
        original=load(BASE)
        previous=trial.objects(original)[TRACE]
        check_trace(previous,OLD)
        t=pcb.PCB_TRACK(b)
        t.SetUuid(pcb.KIID(TRACE))
        t.SetNet(b.FindNet(DM))
        t.SetLayer(previous.GetLayer())
        t.SetWidth(previous.GetWidth())
        t.SetEnd(previous.GetEnd())
        b.Add(t)
    if start is None:
        b.Delete(t)
    else:
        t.SetStart(point(*start))
        check_trace(t,start)
    pcb.SaveBoard(str(dst/NAME),b)
    drc(dst)
    after=ids(dst)
    assert difference(before,after)=={TRACE}
    return dict(uuid=TRACE,before=before.get(TRACE),after=after.get(TRACE))


def diagnostic_overlay(folder,pairs,evidence):
    # The cut leaves a padless copper island. Inventory it explicitly in the
    # selector overlay, applying the selector delta to the reloaded cut board.
    from verify_layout_delta import check_connectivity, write_combined_layout
    import shutil
    scratch=ROOT/'cut-selector'
    scratch.mkdir()
    for f in trial.FILES:
        shutil.copyfile(folder/f,scratch/f)
    common=LAYOUT/'runs/pmic-image-ldo-c468'/NAME
    selector=LAYOUT.parent/'usb-current-selector'/NAME
    write_combined_layout(common,selector,folder/NAME,scratch/NAME)
    drc(scratch)
    cli('pcb','drc','--format','json','-o',scratch/'reload.json',scratch/NAME)
    b=load(scratch)
    check_connectivity(b,pairs)
    assert VIA in trial.objects(b) and TRACE not in ids(scratch)
    assert all(not isinstance(o,pcb.PAD) for o in b.GetConnectivity().GetConnectedItems(trial.objects(b)[VIA]))
    r=read(scratch/'reload.json')
    source=read(folder/'reload.json')
    assert signatures(r)==signatures(source)
    overlay,cut=counts(r),counts(source)
    assert overlay==cut and signatures(read(scratch/'drc.json'))==signatures(r)
    assert counts(read(scratch/'drc.json'))==overlay
    evidence['cut/selector-DM-ratsnest.json']=encode([
        row for row in r['unconnected_items'] if '[USB_DM]' in row['items'][0]['description']])
    return dict(pairs=audit_u7.USB,previous=len(pairs),opens=sum(overlay.values()),
                dm_opens=overlay[DM],isolated_via=VIA,sha256=sha(scratch/NAME))


def inspect(folder, pairs, nets, previous, evidence):
    b=load(folder)
    cli('pcb','drc','--format','json','-o',folder/'reload.json',folder/NAME)
    r=read(folder/'reload.json')
    fresh=read(folder/'drc.json')
    sig, opened=signatures(r), counts(r)
    assert sig==signatures(fresh) and opened==counts(fresh)
    assert all(r[k]==fresh[k] for k in ('schematic_parity','ignored_checks'))
    part,failed=u9.partitions(b,pairs,previous)
    assert part==previous and not failed
    delta=sig-signatures(read(BASE/'drc.json'))
    missing=signatures(read(BASE/'drc.json'))-sig
    if folder!=CUT:
        assert not delta and not missing
    baseline_opens=counts(read(BASE/'drc.json'))
    expected=baseline_opens+Counter({DM:1}) if folder==CUT else baseline_opens
    assert opened==expected and immutable(folder/NAME)==immutable(PARENT/NAME)
    # KiCad may reroot several ratsnest edges at the isolated PTH. Keep their endpoints.
    evidence[f'{folder.name}/DM-ratsnest.json']=encode([
        row for row in r['unconnected_items'] if '[USB_DM]' in row['items'][0]['description']])
    assert all(sha(folder/f)==sha(BASE/f) for f in trial.FILES)
    assert len(opened)==189 and sum(opened.values())==286+(folder==CUT) and sum(map(len,part.values()))==571
    tracks=trial.objects(b)
    def attached(pin):
        return {key(o) for o in b.GetConnectivity().GetConnectedItems(pad(b,pin))}
    via=tracks[VIA]
    assert via.GetNetname()==DM and via.IsOnLayer(pcb.B_Cu) and xy(via.GetPosition())==list(SITE)
    for pin in ('J1.A7','J1.B7'):
        assert (VIA in attached(pin))==(folder!=CUT)
    assert key(pad(b,'J1.B7')) in attached('J1.A7') and key(pad(b,'U9.2')) not in attached('J1.A7')
    assert key(pad(b,'U9.1')) in attached('J1.A6')
    for pin in ('U9.3','U9.8'):
        assert u9.GND_VIA in attached(pin)
        assert all(any(key(z) in attached(pin) and z.HasFilledPolysForLayer(l) for z in b.Zones())
                   for l in (pcb.In1_Cu,pcb.In4_Cu))
    assert len(part[POWER])==1 and len(part[POWER][0])==21
    audit_u7.BOX=BOX
    inventory=audit_u7.net_inventory(b,nets,baseline_opens)
    local={n:[i for i,g in enumerate(rows) if g['window_objects']]
           for n,rows in inventory.items() if opened[n]}
    assert all(len(indices)<=1 for indices in local.values())
    for name,obj in [('partitions',part),('signatures',sorted(sig.elements())),('usb',inventory),('opens',opened)]:
        evidence[f'{folder.name}/{name}.json']=encode(obj)
    if folder!=BASE:
        evidence[f'{folder.name}/before.json']=(folder/'before.json').read_bytes()
    return dict(sha256=sha(folder/NAME),opens=sum(opened.values()),nets=len(opened),signatures=sum(sig.values()),
                islands=sum(map(len,part.values())),added=sorted(delta.elements()),removed=sorted(missing.elements()),
                usb_open_islands_in_window=local, rail_pad_uuids=part[POWER][0], via_reachable=folder!=CUT,
                previous=len(pairs), selector=diagnostic_overlay(folder,pairs,evidence) if folder==CUT else selector_check(folder,pairs))


def overlap_mm2(trace, land, error):
    polygons=[]
    for obj in (trace,land):
        poly=pcb.SHAPE_POLY_SET()
        obj.TransformShapeToPolygon(poly,pcb.F_Cu,0,10,error)
        polygons.append(poly)
    polygons[0].BooleanIntersection(polygons[1])
    return polygons[0].Area()/1e12


def geometry():
    files={}
    with ZipFile(ROOT/'previous-art.zip') as previous:
        for folder in (BASE,FINAL):
            export(folder)
            artwork.verify_strokes(load(folder),folder)
            for path in [*(folder/'gerber').glob('*.gbr'),*(folder/'drill').glob('*.drl')]:
                rel=str(path.relative_to(folder))
                data=normalized(path.read_bytes())
                files[f'{folder.name}/{rel}']=data
                if folder==BASE:
                    assert data==previous.read('combined/'+rel)
                else:
                    assert (files['control/'+rel]!=data)==(rel=='gerber/phy-joint-F_Cu.gbr')
        # A fresh via-only refill must reproduce the historical calibration.
        trial.POSE,trial.VIA=FINAL,VIA
        trial.metrology_coupon()
        ref=ROOT/'calibration/gerber/phy-joint-In1_Cu.gbr'
        files[str(ref.relative_to(ROOT))]=normalized(ref.read_bytes())
        assert files[str(ref.relative_to(ROOT))]==previous.read(str(ref.relative_to(ROOT)))
    assert len(files)==17
    b=load(FINAL)
    t=trial.objects(b)[TRACE]
    check_trace(t,NEW)
    a7=pad(b,'J1.A7')
    overlap=[overlap_mm2(t,a7,e) for e in (pcb.ERROR_INSIDE,pcb.ERROR_OUTSIDE)]
    front=plot.parse(FINAL/'gerber/phy-joint-F_Cu.gbr')
    endpoints={(NEW[0],-NEW[1]),(SITE[0],-SITE[1])}
    stroke,=[p for p in front if p.kind=='track' and p.net==DM and set(p.vertices)==endpoints]
    assert stroke.radius==.1
    # Confirm the Gerber A7 flash coincides with the PCB rectangle used for the overlap.
    land,=[p for p in front if p.kind=='SMDPad' and p.net==DM and
           plot.distance((OLD[0],-OLD[1]),(OLD[0],-OLD[1]),p)<=0]
    assert land.closed and land.radius==0 and a7.GetShape()==pcb.PAD_SHAPE_RECT
    bb=a7.GetBoundingBox()
    assert {(round(x*1e6),round(-y*1e6)) for x,y in land.vertices}=={
        (x,y) for x in (bb.GetLeft(),bb.GetRight()) for y in (bb.GetTop(),bb.GetBottom())}
    gap=plot.nearest(front,DM,NEW,SITE,.1)
    length=math.dist(*stroke.vertices)
    limits=trial.margins(FINAL,DM,SITE,.450)
    drills=drill_shapes(FINAL)
    assert Counter(drills)==Counter(drill_shapes(BASE))
    site=(SITE[0],-SITE[1])
    annulus,=[p for p in front if p.kind=='ViaPad' and p.net==DM and p.vertices==[site]]
    other_holes=hole_gap(annulus,drills,{site})
    assert len(limits['layers'])==6 and annulus.radius==.225
    assert (site,site,.1,'PTH') in drills
    base_board=load(BASE)
    loss={}
    for folder,track in [(BASE,trial.objects(base_board)[TRACE]),(FINAL,t)]:
        loss[folder.name]=compare(track,ref,folder/'gerber/phy-joint-In1_Cu.gbr')
    assert .01532<loss['control']['lower_um2']<=loss['control']['upper_um2']<.01533
    # Test straight exits to the missing polarity mate on every permitted signal layer.
    u92=xy(pad(b,'U9.2').GetPosition())
    exits={n:plot.nearest(plot.parse(FINAL/'gerber'/f'phy-joint-{n}_Cu.gbr'),DM,SITE,u92,.1)
           for n in ('F','In2','In3','B')}
    b6=xy(pad(b,'J1.B6').GetPosition())
    a6=xy(pad(b,'J1.A6').GetPosition())
    dp_probe=plot.nearest(front,'USB_DP',b6,a6,.1)
    refs={n:plane_screen(b,FINAL,BASE,n,l,{TRACE},[]) for n,l in [('In1',pcb.In1_Cu),('In4',pcb.In4_Cu)]}
    checks=dict(outside_antipad=loss['combined']['upper_um2']==0,overlap=overlap[0]>=.0196,
                length=length<=.704,clearance=gap['gap_um']>=340,via_clearance=limits['land_copper_um']>=200,
                drill_land=min(limits['hole_land_um'],other_holes['gap_um'])>=250,fixed_reference=all(not v['loss_under_fixed_um2'] for v in refs.values()))
    archive(ROOT/'artwork.zip',files)
    return dict(checks=checks,overlap_mm2=overlap,launch_mm=length,foreign=gap,via=limits,other_drill_to_land=other_holes,
                straight_to_U92=exits, straight_B6_A6=dp_probe, reference=loss,fixed=refs,changed_plot=['F.Cu'])


def main():
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    assert sha(BASE/NAME)==ENTRY and sha(PARENT/NAME)==coupon.PARENT and sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    (BASE/'fp-lib-table').write_text((BASE/'fp-lib-table').read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
    u9.check_writers(BASE/NAME)
    drc(BASE)
    assert sha(BASE/NAME)==ENTRY
    evidence,stages={},{}
    previous=groups(load(BASE))
    with ZipFile(ROOT/'previous.zip') as h:
        for name,obj in [('partitions',previous),('signatures',sorted(signatures(read(BASE/'drc.json')).elements())),
                         ('open-counts',counts(read(BASE/'drc.json')))]:
            assert h.read('combined/'+name+'.json')==encode(obj)
    assert len(read(BASE/'drc.json')['violations'])==122
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    nets=read(ROOT/'prior-usb.json')['dedicated_pad_groups']
    assert len(pairs)==921
    def verify(folder):
        stages[folder.name]=inspect(folder,pairs,nets,previous,evidence)
    verify(BASE)
    for src,dst,start in [(BASE,CUT,None),(CUT,FINAL,NEW),(FINAL,INV,OLD)]:
        evidence[f'delta/{src.name}-{dst.name}.json']=encode(edit(src,dst,start))
        verify(dst)
    a,z=ids(BASE),ids(FINAL)
    assert difference(a,z)=={TRACE} and a[TRACE].replace('(start 7.94 20.5)','(start 7.94 20.37)')==z[TRACE]
    evidence['delta/control-combined.json']=encode(dict(uuid=TRACE,before=a[TRACE],after=z[TRACE]))
    raw=(BASE/NAME).read_bytes()
    old=a[TRACE].encode()
    assert raw.count(old)==1 and raw.replace(old,z[TRACE].encode())==(FINAL/NAME).read_bytes()
    assert sha(INV/NAME)==ENTRY
    result=geometry()
    assert all(result['checks'].values()), result['checks']
    write(ROOT/'summary.json',dict(stages=stages,geometry=result))
    archive(ROOT/'evidence.zip',evidence)

if __name__=='__main__':
    main()
