"""Reproduce the two U8 launches and their independent controls on private boards."""
import shutil
import subprocess
import sys

import pcbnew as pcb

import coupon
import trial
from audit_u7 import pad, signatures
from coupon import NAME, key, new_id, point, sha, xy
from coupon_verify import groups
from junction import check_writers
from run import INPUT, LAYOUT, ROOT, drc, export, load, read, records, write
from u7 import MANIFEST, PARENT

CONTROL = '926145936646a8ee19321f922ecf35740e6cbf5568b07b78d2e5fe7fa40c2fd2'
BOX = (8.25, 26.29, 12.25, 28.45)
GND_VIA = '5280365d-6213-4488-9480-bce1f95cb2b1'
OLD = {
    'c444360c-6149-4ea7-bc9c-cae22bb2a000': [(11,26.4),(10.9,26.5)],
    '75ddf849-1ba1-4ef4-9884-3875cf5faa04': [(10.9,26.5),(10.9,27)],
    '12200c21-c905-4040-9331-94b6dadbdfa8': [(10.9,27),(10,27)],
    'c443cda7-dbd1-4cab-80d0-9fd8e5afa39f': [(10,27),(9.8,27.2)]}
PRESCRIBED = [(11,26.4),(11,26.8),(11.34,27.14),(11.45,27.14)]
GND = [(11,26.4),(11,26.8),(11.27,27.07),(11.27,27.14)]
# Label, reference, footprint UUID, original and final placement, final angle,
# U8 pad, front knee, via, back pad centre.
BRANCH = {
    'p': ('C603','0b10f25b-be93-4298-90ca-58e6ee154f42',(7.5,22),(9.22,27.95),0,
          'U8.1',(10,26.8),(9.91,27.15),(9.7,27.95)),
    'n': ('C604','e06c5d7a-7580-4fe9-99ca-7678b3ef046a',(12.5,20),(11.28,27.95),180,
          'U8.2',(10.5,26.8),(10.59,27.15),(10.8,27.95))}
NOMINAL_P = BRANCH['p']
BRANCH['p'] = (NOMINAL_P[0],NOMINAL_P[1],NOMINAL_P[2],(9.11,27.43),90,'U8.1',(10,26.8),(9.91,27.15),(9.11,26.95))
SOURCE = {'cut':'input','prescribed':'cut','nominal-p':'prescribed','nominal-pn':'nominal-p',
          'gnd':'cut','p-original':'gnd','p':'gnd','n':'gnd','combined':'p','omit-p':'combined','omit-n':'combined','inverse':'combined'}

def branch_geometry(label,placement=None):
    ref, uid, old, dest, angle, pin, knee, site, tip = placement or BRANCH[label]
    start=(knee[0],26.4)
    net='USB_TX2_'+label.upper()
    return {new_id('U8-'+label+'-'+str(i)):(net,layer,a,b) for i,(layer,a,b) in enumerate(
        [('F.Cu',start,knee),('F.Cu',knee,site),('PTH',site,site),('B.Cu',site,tip)])}

def geometry(path=GND):
    g={new_id('U8-GND-'+str(i)):('GND','F.Cu',a,b) for i,(a,b) in enumerate(zip(path,path[1:]))}
    g[GND_VIA]=('GND','PTH',path[-1],path[-1])
    return g

def draw(board, changes):
    existing=trial.objects(board)
    for uid,(net,layer,a,b) in changes.items():
        assert uid not in existing
        if layer=='PTH':
            t=pcb.PCB_VIA(board)
            t.SetViaType(pcb.VIATYPE_THROUGH)
            t.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
            t.SetDrill(200000)
            t.SetWidth(450000)
            t.SetPosition(point(*a))
        else:
            t=pcb.PCB_TRACK(board)
            t.SetLayer(board.GetLayerID(layer))
            t.SetStart(point(*a))
            t.SetEnd(point(*b))
            t.SetWidth(200000)
        t.SetUuid(pcb.KIID(uid))
        t.SetNet(board.FindNet(net))
        assert trial.bounds(t,BOX)
        board.Add(t)

def stage(name):
    src,dst=ROOT/SOURCE[name],ROOT/name
    check_writers(src/NAME)
    board=load(src)
    dst.mkdir()
    for f in trial.FILES: shutil.copyfile(src/f,dst/f)
    tracks=trial.objects(board)
    windows=[BOX]
    caps={}
    for label,(ref,uid,old,dest,angle,pin,knee,site,tip) in BRANCH.items():
        cap=board.FindFootprintByReference(ref)
        assert key(cap)==uid and cap.GetLayer()==pcb.B_Cu
        caps[label]=cap
        windows.append((old[0]-1,old[1]-.5,old[0]+1,old[1]+.5))
    inventory={}
    for window in windows:
        coupon.WINDOW=window
        inventory.update(coupon.inventory(board))
    for p in board.GetPads():
        if key(p) in inventory:
            inventory[key(p)]['copper_layers']=[board.GetLayerName(l) for l in board.GetEnabledLayers().CuStack() if p.IsOnLayer(l)]
    label={'combined':'n','p-original':'p','nominal-p':'p','nominal-pn':'n'}.get(name,name)
    placement=NOMINAL_P if name in ('p-original','nominal-p') else BRANCH.get(label)
    added={}
    if placement:
        added=branch_geometry(label,placement)
    elif name in ('gnd','prescribed'):
        added=geometry(PRESCRIBED if name=='prescribed' else GND)
    moving=placement
    reverse_ids=set()
    target=None
    if name.startswith('omit-'):
        removed=name[-1]
        reverse_ids=set(branch_geometry(removed))|{BRANCH[removed][1]}
        target=ROOT/('p' if removed=='n' else 'n')
    elif name=='inverse':
        reverse_ids=set(geometry())|set(OLD)|set(branch_geometry('p'))|set(branch_geometry('n'))|{b[1] for b in BRANCH.values()}
        target=INPUT
    write(dst/'before.json',dict(source=sha(src/NAME),windows_mm=windows,objects=inventory,
          stage=name,original_return=OLD,via=GND_VIA,original_via_xy_mm=(9.8,27.2),
          added=added,cap_move=moving,visible_writers=0,reversed_records=sorted(reverse_ids),reverse_target=sha(target/NAME) if target else None))
    if name=='cut':
        for u,(a,b) in OLD.items():
            t=tracks[u]
            assert t.GetNetname()=='GND' and t.GetLayer()==pcb.F_Cu and t.GetWidth()==200000
            assert xy(t.GetStart())==list(a) and xy(t.GetEnd())==list(b) and trial.bounds(t,BOX)
        via=tracks[GND_VIA]
        assert via.GetNetname()=='GND' and xy(via.GetPosition())==[9.8,27.2]
        assert via.GetWidth(pcb.F_Cu)==450000 and via.GetDrillValue()==200000 and trial.bounds(via,BOX)
        for u in [*OLD,GND_VIA]: board.Delete(tracks[u])
    if moving:
        ref,uid,old,dest,angle,pin,knee,site,tip=moving
        cap=caps[label]
        assert xy(cap.GetPosition())==list(old) and abs(cap.GetOrientationDegrees())==180
        assert pad(board,ref+'.1').GetNetname()=='MUX_TX2_'+label.upper()
        assert pad(board,ref+'.2').GetNetname()==pad(board,pin).GetNetname()=='USB_TX2_'+label.upper()
        cap.SetOrientationDegrees(angle)
        cap.SetPosition(point(*dest))
        assert xy(pad(board,ref+'.2').GetPosition())==list(tip)
        drawings=[t for t in cap.GraphicalItems() if t.GetLayer()==pcb.B_CrtYd]
        assert drawings and all(trial.bounds(t,BOX) for t in [*drawings,*cap.Pads()])
    if target:
        raw=(src/NAME).read_text()
        current=records(raw)
        original=records((INPUT/NAME).read_text())
        changed=reverse_ids
        for u in sorted(changed & current.keys()):
            assert raw.count(current[u])==1
            raw=raw.replace(current[u],'')
        i=raw.rindex(')')
        (dst/NAME).write_text(raw[:i]+''.join(original[u] for u in sorted(changed & original.keys()))+raw[i:])
    else:
        draw(board,added)
        pcb.SaveBoard(str(dst/NAME),board)
    drc(dst)
    if name=='gnd':
        assert groups(load(dst))==groups(load(INPUT))
        assert signatures(read(dst/'drc.json'))==signatures(read(INPUT/'drc.json'))
    if target: assert sha(dst/NAME)==sha(target/NAME)
    elif name!='cut': export(dst)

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
    for name in SOURCE:
        subprocess.run([sys.executable,'-B',__file__,name],check=True)
    assert sha(ROOT/'inverse'/NAME)==CONTROL
    subprocess.run([sys.executable,'-B','/work/verify_tx2.py'],check=True)

if __name__=='__main__':
    if len(sys.argv)>1: stage(sys.argv[1])
    else: main()
