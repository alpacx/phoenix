"""Private U7 return delta with a diagnostic cut and an actual inverse."""
import shutil
import subprocess
import sys
import pcbnew as pcb

import coupon
import trial
from coupon import NAME, key, new_id, point, sha, xy
from mechanical import immutable
from run import INPUT, LAYOUT, ROOT, drc, export, load, read, records, write

CONTROL = '4dcf98dc595c7efd197610770b929669783e5a54dcda2156ad73fedbedfc697d'
MANIFEST = '808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277'
PARENT = LAYOUT/'runs/c1612-r1503'
BOX = (9.07, 19.49, 11.33, 21.68)
OLD = (9.3, 20.3)
SITE = (11.1, 21.45)
VIA = '3288e1ee-6b7d-4c42-89e5-52288682b18f'
SEGMENTS = {
    '0df4184e-c2b2-4740-b16c-499c62febdc4': ((9.6, 21), (9.6, 20.6)),
    '2d883eef-5b8e-482e-aaeb-9dfe40bf78fa': ((10.9, 19.7), (10.9, 21)),
    '44629331-db8d-40ba-8239-d92eed95e43c': ((9.6, 20.6), OLD),
    '59ef553f-4688-40f3-83f4-64c2b1cc6687': ((10.9, 21), (9.6, 21)),
    '8b3c324d-ab16-48ec-a5e5-264ce2201788': ((11, 20.4), (10.9, 20.5)),
    '8c46a67e-ba5f-42d3-b5a9-e852e2dc9cdf': ((10.9, 20.5), (10.9, 21)),
    'aae2d7a3-ce93-456e-84d8-6524386aafbd': ((11, 19.6), (10.9, 19.7)),
}
PATH = [(11, 19.6), (11, 20.4), (11, 21.35), SITE]
LABELS = ['usb-u7-return-'+str(i) for i in range(3)]
NEW = {new_id(label) for label in LABELS}

def prepare(source, dest):
    assert not list(source.glob('~*.lck')) and not list(trial.writable_fds(source/NAME))
    board = load(source)
    coupon.WINDOW = BOX
    snapshot = coupon.inventory(board)
    for pad in board.GetPads():
        if key(pad) in snapshot:
            row = snapshot[key(pad)]
            row.pop('layer')
            row['copper_layers'] = [board.GetLayerName(layer) for layer in board.GetEnabledLayers().CuStack() if pad.IsOnLayer(layer)]
    dest.mkdir()
    write(dest/'before.json', dict(source=sha(source/NAME), window_mm=BOX, objects=snapshot,
          action=dest.name, old_segments=SEGMENTS, via_uuid=VIA, from_mm=OLD, to_mm=SITE,
          new_segments={new_id(k):[a,b] for k,a,b in zip(LABELS, PATH, PATH[1:])}))
    for f in trial.FILES:
        shutil.copyfile(source/f, dest/f)
    return board

def checked_objects(board, ids):
    tracks = trial.objects(board)
    for uid in ids:
        t = tracks[uid]
        assert t.GetNetname()=='GND' and trial.bounds(t, BOX)
        if uid == VIA:
            assert t.GetWidth(pcb.F_Cu)==450000 and t.GetDrillValue()==200000
            assert (t.TopLayer(),t.BottomLayer())==(pcb.F_Cu,pcb.B_Cu)
        else:
            assert t.GetLayer()==pcb.F_Cu and t.GetWidth()==200000
    return tracks

def cut_return():
    cut = ROOT/'cut'
    b = prepare(INPUT, cut)
    ts = checked_objects(b, set(SEGMENTS)|{VIA})
    assert xy(ts[VIA].GetPosition())==list(OLD)
    for uid, (a,z) in SEGMENTS.items():
        assert xy(ts[uid].GetStart())==list(a) and xy(ts[uid].GetEnd())==list(z)
    probe = ts[VIA].Duplicate()
    probe.SetPosition(point(*SITE))
    assert trial.bounds(probe, BOX)
    for uid in [*SEGMENTS, VIA]:
        b.Delete(ts[uid])
    pcb.SaveBoard(str(cut/NAME), b)
    drc(cut)

def bridge_pads():
    bridge = ROOT/'bridge'
    b = prepare(ROOT/'cut', bridge)
    coupon.trace(b,LABELS[0],'GND',pcb.F_Cu,.2,*PATH[:2])
    checked_objects(b, {new_id(LABELS[0])})
    pcb.SaveBoard(str(bridge/NAME), b)
    drc(bridge)

def restore_return():
    restored = ROOT/'restored'
    b = prepare(ROOT/'bridge', restored)
    via = pcb.PCB_VIA(b)
    via.SetUuid(pcb.KIID(VIA))
    via.SetViaType(pcb.VIATYPE_THROUGH)
    via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
    via.SetWidth(450000)
    via.SetDrill(200000)
    via.SetPosition(point(*SITE))
    via.SetNet(b.FindNet('GND'))
    b.Add(via)
    for label,a,z in zip(LABELS[1:],PATH[1:],PATH[2:]):
        coupon.trace(b,label,'GND',pcb.F_Cu,.2,a,z)
    checked_objects(b, NEW|{VIA})
    pcb.SaveBoard(str(restored/NAME), b)
    drc(restored)
    export(restored)

def invert():
    restored, reverse = ROOT/'restored', ROOT/'inverse'
    prepare(restored, reverse)
    text = (restored/NAME).read_text()
    old = records((INPUT/NAME).read_text())
    current = records(text)
    for uid in sorted(NEW|{VIA}):
        text = text.replace(current[uid], '')
    i = text.rindex(')')
    (reverse/NAME).write_text(text[:i]+''.join(old[u] for u in sorted(set(SEGMENTS)|{VIA}))+text[i:])
    drc(reverse)
    assert sha(reverse/NAME)==CONTROL

def main():
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    assert sha(PARENT/NAME)==coupon.PARENT and sha(INPUT/NAME)==CONTROL
    assert sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    table = INPUT/'fp-lib-table'
    table.write_text(table.read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
    shutil.copyfile(table,PARENT/'fp-lib-table')
    shutil.copyfile(PARENT/'drc.json',ROOT/'archived-drc.json')
    drc(PARENT)
    drc(INPUT)
    assert sha(PARENT/NAME)==coupon.PARENT and sha(INPUT/NAME)==CONTROL
    export(INPUT)
    for stage in ('cut','bridge','restored','inverse','audit'):
        subprocess.run([sys.executable,'-B',__file__,stage],check=True)

if __name__=='__main__':
    if len(sys.argv)==1:
        main()
    elif sys.argv[1]=='audit':
        import audit_u7
        audit_u7.finish()
    else:
        {'cut':cut_return,'bridge':bridge_pads,'restored':restore_return,'inverse':invert}[sys.argv[1]]()
