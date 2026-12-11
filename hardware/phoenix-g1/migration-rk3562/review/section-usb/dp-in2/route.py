"""Reproduce the scoped In2 replacement and audit its diagnostic cut and inverse."""
import math
import shutil
import subprocess
from collections import Counter
from zipfile import ZipFile

import pcbnew as pcb

import a6
import artwork
import audit_u7
import copper_plot as plot
import coupon
import margins
import metrology
import trial
import u9
from audit import plane_screen, selector_check
from audit_u7 import normalized, pad, signatures
from back import difference, ids
from coupon import NAME, key, point, sha, xy
from coupon_verify import counts, groups
from measure import plane
from mechanical import immutable
from package import archive, encode
from planes import shape
from run import LAYOUT, ROOT, cli, drc, export, load, read, write
from u7 import MANIFEST, PARENT

A, CUT, B, INVERSE = [ROOT / s for s in ('control', 'cut', 'combined', 'inverse')]
ENTRY = 'b99245862512c2e25f7e32904253a050ab024dd3ceb3d263148818bb1a0b21d2'
BOX = (8.54, 15.94, 10.50, 19.79)
PATH = [a6.SITES[0], (9.63, 19.46), (10.10, 19.07), (10.39, 18.52),
        (10.39, 17.94), (9.99, 17.01), (9.90, 16.70), (9.64, 16.36), a6.SITES[1]]
OLD = {u: v for u, v in a6.JOIN.items() if v['layer'] == 'In2.Cu'}
NEW = a6.chain('section-usb-dp-in2-', a6.DP, 'In2.Cu', PATH)
VIA = {u for u, v in a6.JOIN.items() if v['layer'] == 'PTH'}
assert [u[:8] for u in OLD] == ['679b8819', 'da7e0bca', 'd8bb2c8b', '3878e7b2', 'd429b581']


def change(src, dst, remove, insert):
    b = u9.before(src, dst, remove.keys(), dict(remove=remove, insert=insert))
    tracks = trial.objects(b)
    assert not tracks.keys() & insert.keys()
    for u, spec in remove.items():
        t = tracks[u]
        assert t.GetNetname() == a6.DP and t.GetLayer() == pcb.In2_Cu and t.GetWidth() == 200000
        assert [xy(t.GetStart()), xy(t.GetEnd())] == [list(spec['start']), list(spec['end'])]
        assert trial.bounds(t, BOX)
        b.Delete(t)
    for spec in insert.values():
        coupon.trace(b, spec['label'], a6.DP, pcb.In2_Cu, .2, spec['start'], spec['end'])
    tracks = trial.objects(b)
    assert all(trial.bounds(tracks[u], BOX) for u in insert)
    pcb.SaveBoard(str(dst / NAME), b)
    drc(dst)
    assert difference(ids(src), ids(dst)) == remove.keys() | insert.keys()


def audit(folder, ref, expected, pairs, nets, evidence):
    b = load(folder)
    report = read(folder / 'drc.json')
    cli('pcb', 'drc', '--format', 'json', '-o', folder / 'reload.json', folder / NAME)
    reload = read(folder / 'reload.json')
    for field in ('schematic_parity', 'ignored_checks'):
        assert report[field] == reload[field] == ref[field]
    count, sig = counts(report), signatures(report)
    assert count == counts(reload) and sig == signatures(reload)
    assert immutable(folder / NAME) == immutable(PARENT / NAME)
    assert all(sha(folder/f) == sha(PARENT/f) for f in trial.FILES)
    part, failed = u9.partitions(b, pairs, expected)
    assert part == expected and not failed
    delta = sig - signatures(ref)
    assert not signatures(ref) - sig
    if folder == CUT:
        assert all(t == 'via_dangling' and all(u in VIA for u, x, y in items)
                   for t, severity, items in delta)
    else:
        assert not delta
    assert count == counts(ref) - (Counter({a6.DP: 1}) if folder in (A, B, INVERSE) else Counter())
    direct = lambda pin: {key(o) for o in b.GetConnectivity().GetConnectedItems(pad(b, pin))}
    for pins in [('J1.A5','U9.4','U6.2'), ('J1.B5','U9.5','U6.1'), ('J1.A7','J1.B7')]:
        assert {key(pad(b, p)) for p in pins[1:]} <= direct(pins[0])
    assert (key(pad(b,'U9.1')) in direct('J1.A6')) == (folder in (A, B, INVERSE))
    for pin in ('U9.3', 'U9.8'):
        assert u9.GND_VIA in direct(pin)
        assert all(any(key(z) in direct(pin) and z.HasFilledPolysForLayer(layer) for z in b.Zones())
                   for layer in (pcb.In1_Cu, pcb.In4_Cu))
    overlay = selector_check(folder, pairs)
    audit_u7.BOX = BOX
    usb = audit_u7.net_inventory(b, nets, count)
    for name, value in [('partitions', part), ('signatures', sorted(sig.elements())),
                        ('open-counts', count), ('usb', usb)]:
        evidence[f'{folder.name}/{name}.json'] = encode(value)
    if (folder/'before.json').exists():
        evidence[f'{folder.name}/before.json'] = (folder/'before.json').read_bytes()
    accessible = {n: sum(bool(g['window_objects']) for g in rows) for n, rows in usb.items() if len(rows)>1}
    return dict(sha256=sha(folder/NAME), opens=sum(count.values()), nets=len(count), islands=sum(map(len,part.values())),
                drc=sum(sig.values()), additional_signatures=sorted(delta.elements()), previous=len(pairs), selector=overlay,
                dedicated_opens=sum(count[n] for n in nets), open_groups_reaching_window=accessible)


def geometry(folder, path):
    b = load(folder)
    artwork.verify_strokes(b, folder)
    plotted = plot.parse(folder/'gerber/phy-joint-In2_Cu.gbr')
    inner = [p for p in plotted if p.kind=='track' and p.net==a6.DP]
    def edges(points):
        return {tuple(sorted(((a[0],-a[1]),(z[0],-z[1])))) for a,z in zip(points,points[1:])}
    assert {tuple(sorted(s.vertices)) for s in inner} == edges(path)
    assert len(inner)==len(path)-1 and all(s.radius==.1 for s in inner)
    fixed = {}
    for net, at in [('USB_CC1',(9.3,-17)), ('GND',(9.3,-20.3))]:
        target, = [p for p in plotted if p.kind=='ViaPad' and p.vertices==[at] and p.net==net]
        fixed[net] = [target]
    fixed['VBUS_RAW'] = [p for p in plotted if p.net=='VBUS_RAW' and p.kind=='track' and p.radius==.75]
    assert fixed['VBUS_RAW']
    def minima(strokes):
        return {n:round(1000*min(margins.gap(s,t) for s in strokes for t in items),6) for n,items in fixed.items()}
    front = margins.front(folder)
    assert front['dp_trace_to_rail_um']==front['dp_pad_to_rail_um']==300
    fcu = plot.parse(folder/'gerber/phy-joint-F_Cu.gbr')
    launches = [p for p in fcu if p.net==a6.DP and p.kind=='track']
    assert len(launches)==3
    inner_mm = sum(math.dist(*s.vertices) for s in inner)
    length = inner_mm + sum(math.dist(*s.vertices) for s in launches)
    # The direct chord and two single-elbow paths are read-only projections on the same copper.
    probes = {}
    for name, vertices in [('chord',a6.SITES),('east_elbow',[path[0],(10.39,18.52),path[-1]]),
                           ('west_elbow',[path[0],(8.65,19.68),path[-1]])]:
        strokes=[plot.Primitive(a6.DP,'track',[(a[0],-a[1]),(z[0],-z[1])],.1,False) for a,z in zip(vertices,vertices[1:])]
        probes[name]=dict(vertices_mm=vertices, margins_um=minima(strokes))
    return dict(inner_mm=round(inner_mm,9),total_mm=round(length,9), gaps_um=minima(inner),front=front,projections=probes)


def cam():
    arts = {}
    for folder in (A,B):
        export(folder)
        for file in sorted([*(folder/'gerber').glob('*.gbr'), *(folder/'drill').glob('*.drl')]):
            rel = str(file.relative_to(folder))
            arts[f'{folder.name}/{rel}'] = normalized(file.read_bytes())
    with ZipFile(ROOT/'previous-art.zip') as previous:
        for path, data in arts.items():
            if path.startswith('control/'):
                assert previous.read(path.replace('control/','combined/')) == data
                assert (arts[path.replace('control/','combined/')]==data) == ('In2_Cu.gbr' not in path)
    assert len(arts)==16
    archive(ROOT/'artwork.zip', arts)
    base, result = geometry(A,a6.DP_PATH), geometry(B,PATH)
    assert all(result['gaps_um'][n]>=v for n,v in [('USB_CC1',330),('GND',360),('VBUS_RAW',430)])
    assert result['inner_mm']<=5.310 and result['total_mm']<=8.310
    # Calibrate the exact isolated terminal voids with the original project rules.
    metrology.FINAL=B
    metrology.isolated_antipads()
    b=load(B)
    tracks=trial.objects(b)
    swept=pcb.SHAPE_POLY_SET()
    for u in NEW:
        swept.BooleanAdd(shape(tracks[u]))
    swept.BooleanSubtract(plane(B,'In1'))
    exposed=swept.Area()/1e6
    isolated=plane(ROOT/'calibration','In1')
    for site in a6.SITES:
        ring=trial.containing_hole(isolated,site)
        radii=[(ring.CPoint(i)-point(*site)).EuclideanNorm()/1e6 for i in range(ring.PointCount())]
        assert min(radii)>=.4249 and max(radii)<.431
        mask=pcb.SHAPE_POLY_SET()
        mask.AddOutline(ring)
        swept.BooleanSubtract(mask)
    assert swept.Area()==0
    refs={name:plane_screen(b,B,A,name,layer,NEW,[]) for name,layer in [('In1',pcb.In1_Cu),('In4',pcb.In4_Cu)]}
    assert not any(v['loss_under_fixed_um2'] for v in refs.values())
    return dict(control=base,combined=result,references=refs,terminal_uncovered_um2=exposed,outside_terminals_um2=swept.Area()/1e6)


def main():
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    assert sha(A/NAME)==ENTRY and sha(PARENT/NAME)==coupon.PARENT and sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    evidence={}
    u9.BOX=BOX
    table=(A/'fp-lib-table').read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent))
    for folder in (PARENT,A):
        (folder/'fp-lib-table').write_text(table)
        u9.check_writers(folder/NAME)
        drc(folder)
    assert sha(A/NAME)==ENTRY and sha(PARENT/NAME)==coupon.PARENT
    ref=read(PARENT/'drc.json')
    previous=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    assert len(previous)==921 and len(ref['violations'])==121 and len(ref['unconnected_items'])==287
    nets=read(ROOT/'prior-usb.json')['dedicated_pad_groups']
    parent, control = groups(load(PARENT)), groups(load(A))
    with ZipFile(ROOT/'previous.zip') as prior:
        for folder, part, archived in [(PARENT,parent,PARENT.name),(A,control,'combined')]:
            assert encode(part)==prior.read(archived+'/partitions.json')
            assert encode(sorted(signatures(read(folder/'drc.json')).elements()))==prior.read(archived+'/signatures.json')
    assert [n for n in parent if parent[n]!=control[n]]==[a6.DP]
    stages={}
    def test(folder,expected):
        stages[folder.name]=audit(folder,ref,expected,previous,nets,evidence)
    test(PARENT,parent)
    test(A,control)
    change(A,CUT,OLD,{})
    test(CUT,parent)
    change(CUT,B,{},NEW)
    test(B,control)
    change(B,INVERSE,NEW,OLD)
    assert sha(INVERSE/NAME)==ENTRY
    test(INVERSE,control)
    for src,dst in [(A,CUT),(CUT,B),(B,INVERSE),(PARENT,B)]:
        a,z=ids(src),ids(dst)
        evidence[f'delta/{src.name}-{dst.name}.json']=encode({u:dict(before=a.get(u),after=z.get(u)) for u in sorted(difference(a,z))})
    archive(ROOT/'evidence.zip',evidence)
    write(ROOT/'summary.json',dict(stages=stages,cam=cam()))

if __name__=='__main__':
    main()
