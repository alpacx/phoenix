"""Private TX2 control, loss witness, rear placement and inverse by UUID."""
import shutil
import subprocess
import pcbnew as pcb

import coupon
import trial
import tx2
from audit_u7 import pad
from coupon import NAME, key, new_id, point, sha, xy
from junction import check_writers
from mechanical import immutable
from run import INPUT, LAYOUT, ROOT, drc, export, load, read, records, write
from u7 import MANIFEST, PARENT

BOX = (8.15, 22.18, 12.60, 28.45)
CONTROL = ROOT/'control'
FINAL = ROOT/'combined'
CUT = ROOT/'cut'
HIST = ROOT/'historical'
U8 = 'a1a4153e-5504-41c0-a34a-31cc697e71f5'
CAP = {s:tx2.BRANCH[s][1] for s in ('p','n')}
CAP_POS = {'p':(10.050,23.112893),'n':(11.050,23.320)}
RETURN8 = {'1ac81767-cb3b-4f0c-9a17-1b0c5de53144','137c74c8-cf88-4268-a3d7-c7434295b123'}
GND8 = '693c6fad-3cf2-49e0-8879-e65612ed276b'
REMOVE = set(tx2.branch_geometry('p')) | set(tx2.branch_geometry('n')) | (set(tx2.geometry())-{tx2.GND_VIA}) | RETURN8
PATHS = {
    'p':('USB_TX2_P',[(10.05,25.6),(10.05,23.592893)]),
    'n':('USB_TX2_N',[(10.55,25.6),(10.55,24.3),(11.05,23.8)]),
    'g3':('GND',[(11.05,25.6),(11.2,24.8)]),
    'g8':('GND',[(11.05,26.4),(11.27,27.14)])}

def ids(folder):
    return records((folder/NAME).read_text())

def difference(a,b):
    return {u for u in a.keys()|b.keys() if a.get(u)!=b.get(u)}

def snapshot(src,dst,changed,extra=()):
    check_writers(src/NAME)
    board=load(src)
    inventory={}
    for box in (BOX,*extra):
        coupon.WINDOW=box
        inventory.update(coupon.inventory(board))
    for p in board.GetPads():
        if key(p) in inventory:
            inventory[key(p)].pop('layer',None)
            inventory[key(p)]['copper_layers']=[board.GetLayerName(l) for l in board.GetEnabledLayers().CuStack() if p.IsOnLayer(l)]
    dst.mkdir()
    write(dst/'before.json',dict(source=sha(src/NAME),objects=inventory,window=BOX,extra_windows=extra,
        edited_uuids=sorted(changed),writer_count=0))
    for file in trial.FILES: shutil.copyfile(src/file,dst/file)
    return board

def substitute(src,dst,old,new,changed):
    raw=(src/NAME).read_text()
    current=records(raw)
    for u in sorted(changed):
        assert current.get(u)==old.get(u),u
        if u in current:
            assert raw.count(current[u])==1
            raw=raw.replace(current[u],'')
    at=raw.rindex(')')
    (dst/NAME).write_text(raw[:at]+''.join(new[u] for u in sorted(changed & new.keys()))+raw[at:])

def finish(folder):
    drc(folder)
    assert immutable(folder/NAME)==immutable(PARENT/NAME)
    for f in trial.FILES: assert sha(folder/f)==sha(PARENT/f)
    return load(folder)

def initialize():
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    assert sha(PARENT/NAME)==coupon.PARENT and sha(LAYOUT/'layout-c1612-r1503.json')==MANIFEST
    assert sha(INPUT/NAME)==tx2.CONTROL and sha(HIST/NAME)=='8bee1b2e50e12986f9678ee65ca28a1f42a1c22054dcae77cd5a4647b3b30424'
    table=PARENT/'fp-lib-table'
    table.write_text((HIST/'fp-lib-table').read_text().replace('${KIPRJMOD}/../../../..',str(LAYOUT.parent.parent)))
    shutil.copyfile(PARENT/'drc.json',ROOT/'archived-drc.json')
    drc(PARENT)
    assert sha(PARENT/NAME)==coupon.PARENT
    export(PARENT)
    old,new=ids(INPUT),ids(HIST)
    changed=difference(old,new)
    assert changed==set(tx2.OLD)|set(tx2.geometry())|set(CAP.values())|set(tx2.branch_geometry('p'))|set(tx2.branch_geometry('n'))
    assert len(changed)==18
    snapshot(PARENT,CONTROL,changed,[(6.4,21.4,8.6,22.6),(11.4,19.4,13.6,20.6)])
    substitute(PARENT,CONTROL,old,new,changed)
    finish(CONTROL)
    assert sha(CONTROL/NAME)=='18c89cc409c6cf5d02a89073aeed2dcec816f11092366afbb20e9b23c38d3e27'
    assert difference(ids(PARENT),ids(CONTROL))==changed
    export(CONTROL)

def cut():
    b=snapshot(CONTROL,CUT,REMOVE)
    tracks=trial.objects(b)
    expected={**tx2.branch_geometry('p'),**tx2.branch_geometry('n'),**tx2.geometry()}
    for u in REMOVE:
        t=tracks[u]
        assert trial.bounds(t,BOX)
        if u in expected:
            net,l,a,z=expected[u]
            assert t.GetNetname()==net and tuple(xy(t.GetStart()))==a and tuple(xy(t.GetEnd()))==z
            if isinstance(t,pcb.PCB_VIA):
                assert l=='PTH' and t.GetWidth(pcb.F_Cu)==450000 and t.GetDrillValue()==200000
            else:
                assert l==t.GetLayerName() and t.GetWidth()==200000
        else:
            ends={'1ac81767-cb3b-4f0c-9a17-1b0c5de53144':[(11,25.6),(11,25)],
                  '137c74c8-cf88-4268-a3d7-c7434295b123':[(11,25),(11.2,24.8)]}
            assert t.GetNetname()=='GND' and t.GetLayer()==pcb.F_Cu and t.GetWidth()==200000
            assert {tuple(xy(t.GetStart())),tuple(xy(t.GetEnd()))}==set(ends[u])
        b.Delete(t)
    pcb.SaveBoard(str(CUT/NAME),b)
    finish(CUT)

def paths(offset):
    paths={k:(net,list(vertices)) for k,(net,vertices) in PATHS.items()}
    for key in ('n','p'):
        for i,(x,y) in enumerate(paths[key][1][1:],1):
            paths[key][1][i]=(x,round(y+offset,6))
    return paths

def lay(labels,folder,offset=.030):
    route=paths(offset)
    active=[*labels,'g3','g8']
    added={new_id('back-u8-'+name+str(i)) for name in active for i in range(len(PATHS[name][1])-1)}
    moved={U8,*[CAP[s] for s in labels]}
    b=snapshot(CUT,folder,added|moved)
    u=b.FindFootprintByReference('U8')
    assert key(u)==U8 and u.GetLayer()==pcb.F_Cu
    u.Flip(u.GetPosition(),pcb.FLIP_DIRECTION_TOP_BOTTOM)
    u.SetPosition(point(11.05,26))
    for s in labels:
        cap=b.FindFootprintByReference(tx2.BRANCH[s][0])
        assert key(cap)==CAP[s] and cap.GetLayer()==pcb.B_Cu
        cap.SetOrientationDegrees(-90)
        cap.SetPosition(point(CAP_POS[s][0],CAP_POS[s][1]+offset))
        assert tuple(xy(cap.FindPadByNumber('2').GetPosition()))==route[s][1][-1]
    for f in [u,*[b.FindFootprintByReference(tx2.BRANCH[s][0]) for s in labels]]:
        assert all(trial.bounds(o,BOX) for o in f.Pads())
        court=f.GetCourtyard(pcb.B_Cu).BBox()
        if offset:
            assert all(BOX[0]<=x<=BOX[2] and BOX[1]<=y<=BOX[3] for x,y in (xy(court.GetOrigin()),xy(court.GetEnd())))
    for name,pin in [('p','1'),('n','2'),('g3','3'),('g8','8')]:
        net,path=route[name]
        p=u.FindPadByNumber(pin)
        assert tuple(xy(p.GetPosition()))==path[0] and p.GetNetname()==net,(name,xy(p.GetPosition()))
        if name in active:
            for i,(a,z) in enumerate(zip(path,path[1:])):
                coupon.trace(b,'back-u8-'+name+str(i),net,pcb.B_Cu,.2,a,z)
    pcb.SaveBoard(str(folder/NAME),b)
    finish(folder)
    assert difference(ids(CUT),ids(folder))==added|moved
    export(folder)

def subset(label):
    # Project one branch directly onto the adopted parent, retaining only
    # the shared U8 mounting/ground changes and the chosen capacitor/path.
    folder=ROOT/label
    old,new=ids(PARENT),ids(FINAL)
    other='n' if label=='p' else 'p'
    exclude={CAP[other],*[new_id('back-u8-'+other+str(i)) for i in range(len(PATHS[other][1])-1)]}
    changed=difference(old,new)-exclude
    window=(6.4,21.4,8.6,22.6) if label=='p' else (11.4,19.4,13.6,20.6)
    snapshot(PARENT,folder,changed,[window])
    substitute(PARENT,folder,old,new,changed)
    finish(folder)
    assert difference(old,ids(folder))==changed
    export(folder)

def inverse():
    dest=ROOT/'inverse'
    old,new=ids(FINAL),ids(CONTROL)
    changed=difference(old,new)
    snapshot(FINAL,dest,changed)
    # Insert changed records at their recorded neighbors to restore the
    # original KiCad ordering across nets. All fixed bytes come from FINAL.
    raw=(FINAL/NAME).read_text()
    for u in changed & old.keys(): raw=raw.replace(old[u],'')
    pending=[]
    for u,record in new.items():
        if u in changed:
            pending.append(record)
        elif pending:
            assert raw.count(old[u])==1
            raw=raw.replace(old[u],''.join(pending)+old[u])
            pending=[]
    assert not pending
    (dest/NAME).write_text(raw)
    finish(dest)
    assert sha(dest/NAME)==sha(CONTROL/NAME)

def main():
    initialize()
    cut()
    lay('pn',ROOT/'nominal',0)
    lay('pn',FINAL)
    inverse()
    for label in ('p','n'): subset(label)
    from audit import verify
    verify()

if __name__=='__main__': main()
