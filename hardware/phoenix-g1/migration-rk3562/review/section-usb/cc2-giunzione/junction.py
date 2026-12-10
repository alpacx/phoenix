"""Private CC2 diagnostic cut, front-side repair and inverse."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import pcbnew as pcb

import coupon
import trial
from coupon import NAME, key, new_id, point, sha, xy
from run import INPUT, LAYOUT, ROOT, drc, export, load, read, write
from u7 import MANIFEST, PARENT

CONTROL = 'a574571a9f8908a2d7f0d98259575d312715b65df2b39ffc39cdccbfb5351a6d'
BOX = (13.04,18.49,14.34,20.26)
KEPT = '0ec7abaf-5484-47c1-a720-0f4902494958'
VIA = 'd5d78824-3a9a-4796-962f-e4fca2fb359e'
START, KNEE, END = (13.8,18.6), (13.8,19.5), (13.15,20.15)
HOLE = (14.1,19.2)
NET = 'USB_CC2'
OLD = {
    '094f87e4-e4a8-4964-9659-e5518b1db600': ('B.Cu', START, (14,18.8)),
    '6493e576-0463-4e9f-bec5-55040dfd605b': ('B.Cu', (14,18.8), (14,19.1)),
    'f6a76524-c290-4590-9490-acf9e063ceec': ('B.Cu', (14,19.1), HOLE),
    '0ba73e53-c307-43cf-8f54-5778ef44e19a': ('F.Cu', HOLE, END)}
NEW = {new_id('cc2-junction-vertical'): ('F.Cu',START,KNEE),
       new_id('cc2-junction-diagonal'): ('F.Cu',KNEE,END)}
GEOMETRY = {**OLD, **NEW, VIA: ('PTH', HOLE, .45, .2)}
STEPS = [('input','cut',list(OLD)+[VIA],[]), ('cut','final',[],list(NEW)),
         ('final','inverse',list(NEW),list(OLD)+[VIA])]

def inspect(board, uid):
    t = trial.objects(board)[uid]
    assert t.GetNetname()==NET
    if uid in (KEPT,VIA):
        assert tuple(xy(t.GetPosition()))==(START if uid==KEPT else HOLE)
        assert t.GetDrillValue()==200000 and t.GetViaType()==pcb.VIATYPE_THROUGH
        assert (t.TopLayer(),t.BottomLayer())==(pcb.F_Cu,pcb.B_Cu)
        assert all(t.GetWidth(l)==450000 for l in board.GetEnabledLayers().CuStack())
    else:
        layer,a,b = GEOMETRY[uid]
        assert t.GetLayerName()==layer and t.GetWidth()==200000
        assert tuple(xy(t.GetStart()))==a and tuple(xy(t.GetEnd()))==b
    return t

def check_writers(path):
    identity=path.stat()
    for fd in Path('/proc').glob('[0-9]*/fd/*'):
        try:
            if not os.path.samestat(identity,fd.stat()): continue
            info=(fd.parent.parent/'fdinfo'/fd.name).read_text()
            flags=int(info.split('flags:')[1].split()[0],8)
            assert flags & os.O_ACCMODE==os.O_RDONLY,fd
        except (FileNotFoundError,PermissionError,ProcessLookupError):
            continue
    assert not list(path.parent.glob('~*.lck'))

def stage(index):
    source, dest, remove, insert = STEPS[index]
    src, folder = ROOT/source, ROOT/dest
    check_writers(src/NAME)
    board = load(src)
    inspect(board, KEPT)
    tracks = trial.objects(board)
    coupon.WINDOW = BOX
    snapshot = coupon.inventory(board)
    for p in board.GetPads():
        if key(p) in snapshot:
            row=snapshot[key(p)]
            row.pop('layer')
            row['copper_layers']=[board.GetLayerName(l) for l in board.GetEnabledLayers().CuStack() if p.IsOnLayer(l)]
    assert not set(insert)&tracks.keys()
    for uid in remove:
        assert trial.bounds(inspect(board,uid),BOX)
    folder.mkdir()
    write(folder/'before.json',dict(source=sha(src/NAME),window_mm=BOX,objects=snapshot,retained_junction=KEPT,
          net=NET,track_width_mm=.2,visible_writers=0,remove={u:GEOMETRY[u] for u in remove},insert={u:GEOMETRY[u] for u in insert}))
    for f in trial.FILES: shutil.copyfile(src/f,folder/f)
    for uid in remove: board.Delete(tracks[uid])
    for uid in insert:
        if uid==VIA:
            item=pcb.PCB_VIA(board)
            item.SetViaType(pcb.VIATYPE_THROUGH)
            item.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
            item.SetPosition(point(*HOLE))
            item.SetWidth(450000)
            item.SetDrill(200000)
        else:
            layer,a,b=GEOMETRY[uid]
            item=pcb.PCB_TRACK(board)
            item.SetLayer(board.GetLayerID(layer))
            item.SetWidth(200000)
            item.SetStart(point(*a))
            item.SetEnd(point(*b))
        item.SetUuid(pcb.KIID(uid))
        item.SetNet(board.FindNet(NET))
        board.Add(item)
        assert trial.bounds(inspect(board,uid),BOX)
    pcb.SaveBoard(str(folder/NAME),board)
    drc(folder)
    if dest=='final': export(folder)

def main():
    assert sha(INPUT/NAME)==CONTROL and sha(PARENT/NAME)==coupon.PARENT
    assert sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    table=INPUT/'fp-lib-table'
    table.write_text(table.read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
    shutil.copyfile(table,PARENT/'fp-lib-table')
    shutil.copyfile(PARENT/'drc.json',ROOT/'archived-drc.json')
    drc(PARENT)
    drc(INPUT)
    assert sha(INPUT/NAME)==CONTROL and sha(PARENT/NAME)==coupon.PARENT
    export(INPUT)
    for i in range(len(STEPS)):
        subprocess.run([sys.executable,'-B',__file__,str(i)],check=True)
    assert sha(ROOT/'inverse'/NAME)==CONTROL
    subprocess.run([sys.executable,'-B','/work/audit.py'],check=True)

if __name__=='__main__':
    if len(sys.argv)>1: stage(int(sys.argv[1]))
    else: main()
