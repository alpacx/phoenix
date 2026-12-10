"""Restore local GND after routing the F3/K3 field on independent A/B copies."""
import json
from pathlib import Path
import shutil
import sys
import uuid
import pcbnew as p
from coupons import BASE, ROOT, record, save
from replay import compressed, vector, xy
from screen import RAIL, RESERVES, uid, screen
from verify import load, island, pads
from ground import connections

def route(b,path,net,width,key):
    vertices = compressed(path)
    for i,(a,z) in enumerate(zip(vertices,vertices[1:])):
        if a[2]==z[2]:
            t = p.PCB_TRACK(b)
            t.SetStart(vector(a[:2]))
            t.SetEnd(vector(z[:2]))
            t.SetLayer(b.GetLayerID(a[2]))
            t.SetWidth(p.FromMM(width))
        else:
            assert a[:2] == z[:2]
            t = p.PCB_VIA(b)
            t.SetPosition(vector(a[:2]))
            t.SetLayerPair(p.F_Cu, p.B_Cu)
            t.SetViaType(p.VIATYPE_THROUGH)
            t.SetWidth(450000)
            t.SetDrill(200000)
            stack = t.Padstack()
            stack.SetUnconnectedLayerMode(p.UNCONNECTED_LAYER_MODE_REMOVE_EXCEPT_START_AND_END)
            t.SetPadstack(stack)
        t.SetUuid(p.KIID(str(uuid.uuid5(uuid.NAMESPACE_URL, 'phoenix/f3-margin/' + key + '/' + str(i)))))
        t.SetNetCode(b.FindNet(net).GetNetCode())
        b.Add(t)

def main(name):
    two = name.startswith('south')
    simple = name.startswith('k3')
    first = name.startswith('return-')
    assert two or simple or first
    plan = json.loads((ROOT / 'g3-j3-before.json').read_text())
    ids = plan['removed'] if two or first else plan['removed'][3:]
    source={'k3-combined':ROOT/'dogleg/phy-joint.kicad_pcb',
            'k3-cam':ROOT/'protected/phy-joint.kicad_pcb'}.get(name,BASE)
    if name=='k3-cam':
        for f in ('phy-joint.kicad_dru','phy-joint.kicad_pro','fp-lib-table'):
            shutil.copyfile(ROOT / f, source.parent / f)
    b = load(source)
    label = 'k3' if simple else name
    parts = pads(b)
    tracks = {uid(t): t for t in b.GetTracks()}
    paths = json.loads((ROOT / 'g3-j3-cut.json').read_text())['screen'][0]['pads']
    paths = {r['pad']: r['path_to_L403_2'] for r in paths}
    rail = [paths['U2.K3']]
    if two:
        seq = paths['U2.F3']
        # The F3 approach enters the K3 pad. Terminate precisely at its centre.
        index=next(i for i,q in enumerate(seq) if (vector(q[:2])-parts['U2.K3'].GetPosition()).EuclideanNorm()<85000)
        rail.append(seq[:index + 1] + [[*xy(parts['U2.K3'].GetPosition()), 'F.Cu']])
    box = p.BOX2I(vector([25.95, 4.9]), vector([3.7, 3.83]))
    # Full union of the two narrow corridors, including copper radius. The
    # rectangular hull also contains the corner of B5/D5. Actual geometry is checked.
    items = [*b.GetTracks(), *b.GetPads()]
    dest = ROOT / name
    dest.mkdir(exist_ok=True)
    for f in ('phy-joint.kicad_dru','phy-joint.kicad_pro','fp-lib-table'):
        shutil.copyfile(ROOT / f, dest / f)
    before = sorted([record(b, t) for t in items if box.Intersects(t.GetBoundingBox())], key=lambda t: t['uuid'])
    save(dest / 'plan.json', dict(removed=ids, prior=before, rail_paths=[compressed(path) for path in rail]))
    changes = []
    def add(path,net,width,key):
        vertices = compressed(path)
        # Entire neighbourhood as it stands just before this individual addition.
        margin = 0.45
        lo = [min((q[i] for q in vertices)) - margin for i in (0, 1)]
        hi = [max((q[i] for q in vertices)) + margin for i in (0, 1)]
        area = p.BOX2I(vector(lo), vector([v - u for (u, v) in zip(lo, hi)]))
        changes.append(dict(net=net,width_mm=width,path=vertices,bounds_mm=[lo,hi],
            before=sorted([record(b,t) for t in [*b.GetTracks(),*b.GetPads()]
                           if area.Intersects(t.GetBoundingBox())],key=lambda t:t['uuid'])))
        save(dest / 'stages.json', changes)
        route(b, path, net, width, key)
    for i in ids:
        b.Remove(tracks[i])
    b.BuildConnectivity()
    cut = [n for n in ('U2.G3', 'U2.J3') if uid(parts[n]) not in island(b, parts['U4.69'])]
    assert set(cut) == {'U2.G3', 'U2.J3'}
    if not first:
        for (i, path) in enumerate(rail):
            add(path, RAIL, 0.2, label + '-rail-' + str(i))
    b.BuildConnectivity()
    report = {'cut_from_ground': cut, 'attempts': []}
    names = ['U2.G3', 'U2.J3'] if two or first else ['U2.J3']
    if name.endswith('rev'):
        names.reverse()
    for n in names:
        if uid(parts[n]) in island(b, parts['U4.69']):
            continue
        width = 0.25 if n == 'U2.G3' else 0.2
        for step,guard in [(12500,25000),(6250,25000),(6250,0)]:
            found=connections(b,parts[n],p.FromMM(width),step,guard,prefer_via=name.startswith('return-via'),
                              quadrant='W' if name.startswith('return-west') and (n=='U2.G3' or name=='return-west-both') else None)
            path = found.pop('path')
            found.update(pad=n, width_mm=width, step_nm=step, guard_nm=guard, path=compressed(path) if path else [])
            report['attempts'].append(found)
            save(dest / 'returns.json', report)
            if not path:
                continue
            add(path, 'GND', width, label + '-' + n)
            p.ZONE_FILLER(b).Fill(b.Zones())
            b.BuildConnectivity()
            break
    if first:
        rows = screen(b, 12500, True, 425000, True, 2, 25000)
        options = {row['pad']: row['path_to_L403_2'] for row in rows}
        report['screen_after_ground']={n:{'sites':r['via_sites'],'cells':r['reachable_cells']}
                     for r in rows if (n:=r['pad']) in ('U2.F3','U2.K3')}
        for n in ('U2.F3','U2.K3'):
            if uid(parts[n]) in island(b, parts['L403.2']):
                continue
            path = options[n]
            if path:
                report[n] = compressed(path)
                add(path, RAIL, 0.2, label + n)
                b.BuildConnectivity()
                # A second launch may attach to the rail just routed.
                if n=='U2.F3':
                    more = screen(b, 12500, True, 425000, True, 2, 25000)
                    options.update({r['pad']: r['path_to_L403_2'] for r in more})
    report['ground_restored'] = {n: uid(parts[n]) in island(b, parts['U4.69']) for n in ('U2.G3', 'U2.J3')}
    report['rail_closed'] = {n: uid(parts[n]) in island(b, parts['L403.2']) for n in ('U2.F3', 'U2.K3', 'U2.U3')}
    for t in b.GetTracks():
        if uid(t) in tracks:
            continue
        bb = t.GetBoundingBox()
        if isinstance(t, p.PCB_VIA):
            bb.Inflate(200000)
        for x,y,u,v in RESERVES.values():
            assert not bb.Intersects(p.BOX2I(p.VECTOR2I(x, y), p.VECTOR2I(u - x, v - y))), uid(t)
    save(dest / 'returns.json', report)
    p.ZONE_FILLER(b).Fill(b.Zones())
    p.SaveBoard(str(dest / 'phy-joint.kicad_pcb'), b)

if __name__=='__main__':
    for name in sys.argv[2:]:
        main(name)
