"""Replays of the two authorized nets on one sequential private lineage."""
import shutil
import subprocess
import sys
import pcbnew as pcb

import coupon
import trial
from coupon import NAME, key, new_id, point, sha, xy
from mechanical import immutable
from run import INPUT, LAYOUT, ROOT, drc, export, load, read, records, write
from u7 import MANIFEST, PARENT

CONTROL = 'dd062aede1c8ebb538c407ee0c4e347477241e160fd959ca7a63c3bafd467cc6'
BOX = (10.04,18.72,11.81,20.51)
CC = '39a1babf-5dd2-4d91-8349-1e7e0d4e2b93'
BRIDGE = 'a6f31709-5793-5278-bc53-c9b405727aef'
OLD_PTH = '3288e1ee-6b7d-4c42-89e5-52288682b18f'
SITE = (11,18.95)
PATH = [(9.6,19.15),(10.15,19.15),(10.55,19.55),(11.3,19.55),(11.7,19.15),(13.25,19.15)]
LABELS = ['u7-cc2-detour-'+str(i) for i in range(5)]
GND = 'u7-dedicated-ground'
VIA = new_id('u7-dedicated-pth')
def segment(net, layer, a, b):
    return dict(net=net,layer=layer,start=a,end=b,width=.2)
geometry = {
    CC:segment('USB_CC2','B.Cu',PATH[0],PATH[-1]),
    BRIDGE:segment('GND','F.Cu',(11,19.6),(11,20.4)),
    new_id(GND):segment('GND','F.Cu',(11,19.6),SITE),
    VIA:dict(net='GND',top='F.Cu',bottom='B.Cu',at=SITE,diameter=.45,drill=.2)}
for label,a,b in zip(LABELS,PATH,PATH[1:]):
    geometry[new_id(label)] = segment('USB_CC2','B.Cu',a,b)
cc_ids = [new_id(label) for label in LABELS]
STEPS = [
    ('cut-cc',[CC],[cc_ids[0],cc_ids[-1]]),
    ('cc',[],cc_ids[1:-1]),
    ('cut-gnd',[BRIDGE],[]),
    ('final',[],[new_id(GND),VIA]),
    ('inverse-gnd',[new_id(GND),VIA],[BRIDGE]),
    ('inverse',cc_ids,[CC])]
STAGES = ['input']+[s for s,_,_ in STEPS]

def inspect(board,uid):
    t = trial.objects(board)[uid]
    row = geometry[uid]
    assert t.GetNetname()==row['net']
    if uid==VIA:
        assert xy(t.GetPosition())==list(SITE) and t.GetDrillValue()==200000
        assert t.GetViaType()==pcb.VIATYPE_THROUGH and (t.TopLayer(),t.BottomLayer())==(pcb.F_Cu,pcb.B_Cu)
        assert all(t.GetWidth(l)==450000 for l in board.GetEnabledLayers().CuStack())
    else:
        assert t.GetLayerName()==row['layer'] and t.GetWidth()==200000
        assert xy(t.GetStart())==list(row['start']) and xy(t.GetEnd())==list(row['end'])
    return t

def add(board,uid):
    row=geometry[uid]
    if uid==VIA:
        t=pcb.PCB_VIA(board)
        t.SetViaType(pcb.VIATYPE_THROUGH)
        t.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
        t.SetPosition(point(*SITE))
        t.SetDrill(200000)
        t.SetWidth(450000)
    else:
        t=pcb.PCB_TRACK(board)
        t.SetLayer(board.GetLayerID(row['layer']))
        t.SetWidth(200000)
        t.SetStart(point(*row['start']))
        t.SetEnd(point(*row['end']))
    t.SetUuid(pcb.KIID(uid))
    t.SetNet(board.FindNet(row['net']))
    board.Add(t)

def stage(index):
    name,remove,insert=STEPS[index]
    src=ROOT/STAGES[index]
    dest=ROOT/name
    assert not list(src.glob('~*.lck')) and not list(trial.writable_fds(src/NAME))
    board=load(src)
    coupon.WINDOW=BOX
    snapshot=coupon.inventory(board)
    for p in board.GetPads():
        if key(p) in snapshot:
            row=snapshot[key(p)]
            row.pop('layer')
            row['copper_layers']=[board.GetLayerName(l) for l in board.GetEnabledLayers().CuStack() if p.IsOnLayer(l)]
    tracks=trial.objects(board)
    assert not set(insert)&tracks.keys()
    for uid in remove: inspect(board,uid)
    dest.mkdir()
    write(dest/'before.json',dict(window_mm=BOX,source_sha256=sha(src/NAME),objects=snapshot,
          remove={u:geometry[u] for u in remove},insert={u:geometry[u] for u in insert}))
    for f in trial.FILES: shutil.copyfile(src/f,dest/f)
    for uid in remove: board.Delete(tracks[uid])
    for uid in insert:
        add(board,uid)
        inspect(board,uid)
    pcb.SaveBoard(str(dest/NAME),board)
    drc(dest)
    if name in ('cc','final'): export(dest)

def main():
    assert sha(INPUT/NAME)==CONTROL and sha(PARENT/NAME)==coupon.PARENT and sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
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
    assert sha(ROOT/'inverse'/NAME)==CONTROL and sha(ROOT/'inverse-gnd'/NAME)==sha(ROOT/'cc'/NAME)
    subprocess.run([sys.executable,'-B','/work/misure.py'],check=True)

if __name__=='__main__':
    if len(sys.argv)>1: stage(int(sys.argv[1]))
    else: main()
