"""Directed cut, repair and inverse of the W12 feed on the D1 coupon."""
import fcntl
import shutil
import sys
import uuid

import pcbnew as pcb

import replay as cad

SHA = '575cce79ec9650abe58d3c74ec82972a02bb573903cd77063e0edc9b72eb4261'
OLD = 'c8ab6353-f18c-4fc9-b2d3-965ad3356ee1'
VIA = 'e2aef1a4-468d-5e62-b5dc-b232e23a1355'
RAIL = '+1V1_LPDDR4'
POINTS = [(34.75,14.325), (34.75,16.43), (34.785,16.58),
          (34.8,16.72), (34.75,16.98), (34.75,18.575)]
WINDOW = (34.65,16.33,34.9,17.08)
IDS = [str(uuid.uuid5(uuid.NAMESPACE_URL, f'phoenix/section-storage/d1-w12/{i}'))
       for i in range(len(POINTS)-1)]
PADS = ('U2.W12','C1647.1','U8001.A4','U1.J26','R1801.1','U1.L1')

def path(case):
    return cad.root / case / cad.source.name

def objects(board):
    return [*board.GetTracks(), *(p for f in board.GetFootprints() for p in f.Pads())]

def record(key, a, b):
    return (f'\t(segment\n\t\t(start {a[0]} {a[1]})\n\t\t(end {b[0]} {b[1]})\n'
            f'\t\t(width 0.2)\n\t\t(layer "F.Cu")\n\t\t(net "{RAIL}")\n\t\t(uuid "{key}")\n\t)\n')

def snapshot(board):
    # Include external terminals, the entire old rail and all adjacent layers
    # within 0.8 mm of the segment, including the fixed PWM elbow and D1.
    box = pcb.BOX2I(cad.point(33.95,13.525),cad.point(1.6,5.85))
    pins = {cad.uid(cad.pad(board,p)) for p in PADS}
    return sorted((cad.geometry(board,o) for o in objects(board)
                   if o.GetBoundingBox().Intersects(box) or cad.uid(o) in pins),
                  key=lambda r:r['uuid'])

def prepare(case):
    origin = {'cut':'A','B':'cut','inverse':'B'}[case]
    src, dst = path(origin), path(case)
    assert cad.sha(path('A')) == SHA
    dst.parent.mkdir()
    for name in ('phy-joint.kicad_pro','phy-joint.kicad_dru','fp-lib-table'):
        shutil.copyfile(src.with_name(name), dst.with_name(name))
    with src.open('rb') as guard, dst.open('x') as out:
        fcntl.fcntl(guard, fcntl.F_SETLEASE, fcntl.F_RDLCK)
        fcntl.fcntl(out, fcntl.F_SETLEASE, fcntl.F_WRLCK)
        raw = guard.read().decode()
        rows = cad.records(raw)
        before = snapshot(cad.load(src))
        original = record(OLD,POINTS[0],POINTS[-1])
        all_new = {k:record(k,a,b) for k,a,b in zip(IDS,POINTS,POINTS[1:])}
        ends = {IDS[i]:all_new[IDS[i]] for i in (0,-1)}
        middle = {k:all_new[k] for k in IDS[1:-1]}
        remove,insert = {'cut':({OLD:original},ends), 'B':({},middle),
                         'inverse':(all_new,{OLD:original})}[case]
        assert all(rows[k]==v for k,v in remove.items()) and not rows.keys() & insert.keys()
        ids = {r['uuid']:r for r in before}
        assert set(remove)<=ids.keys() and ids[VIA]['net']=='EMMC_D1'
        assert any(r['net']=='LCD_BL_PWM' for r in before)
        cad.write(dst.with_name('before.json'),dict(source_sha256=cad.sha(src),window_mm=WINDOW,
                  inventory=before,remove=remove,insert=insert))
        for v in remove.values():
            raw = raw.replace(v,'')
        out.write(raw[:raw.rindex(')')]+''.join(insert.values())+')\n')

if __name__=='__main__':
    prepare(sys.argv[1])
