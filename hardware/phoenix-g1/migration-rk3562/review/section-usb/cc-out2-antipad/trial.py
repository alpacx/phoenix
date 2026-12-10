"""Reproduce the two ordered USB deltas and their inverse on private boards."""
from collections import Counter
import math
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys

import pcbnew as pcb

import artwork
import batch
import cam
import cc_artwork
import coupon
import export_geometry as gerber
import run
from coupon import NAME, inventory, key, new_id, point, sha, xy
from coupon_verify import counts, groups, sig
from mechanical import immutable
from package import archive, encode
from planes import REF, shape
from run import INPUT, LAYOUT, P_INPUT, ROOT, check_connectivity, drc, export, load, read, records, write

CC = 'CC_OUT2_N'
VIA = '20e1cef2-3fa0-4998-9b38-0d081df0b2dd'
FRONT = '3fc8404e-9ae5-49b9-bfe0-265fc531642c'
INNER = '89f63eaf-ce04-4238-9cff-960dc841dac4'
CC_IDS = {VIA, FRONT, INNER}
N_IDS = {run.TRACK, run.VIA}
CC_BOX = (14.29,17.64,14.91,18.91)
SITE = (19.481,18.625)
OLD = (14.6,18.6)
NEW = (14.55,18.6)
FILES = ('phy-joint.kicad_pro','phy-joint.kicad_dru','fp-lib-table')
BENT = '--bent' in sys.argv
BEND_ID = new_id('cc-out2-inner-dogleg')
CC_CHANGED = CC_IDS | ({BEND_ID} if BENT else set())
POSE = ROOT/('bent-pose' if BENT else 'pose')
DOUBLE = ROOT/('bent-double' if BENT else 'double')
UNDO = ROOT/('bent-undo' if BENT else 'undo')

def bend_point():
    return read(ROOT/'bend-screen.json')['selected_by_clearance'][2]

def objects(board):
    return {key(t):t for t in board.GetTracks()}

def bounds(obj, box):
    bb=obj.GetBoundingBox()
    return all(box[0]<=x<=box[2] and box[1]<=y<=box[3] for x,y in (xy(bb.GetOrigin()),xy(bb.GetEnd())))

def cc_geometry(board, moved):
    tracks=objects(board)
    via,front,inner=(tracks[u] for u in (VIA,FRONT,INNER))
    site=NEW if moved else OLD
    assert all(t.GetNetname()==CC and bounds(t,CC_BOX) for t in (via,front,inner))
    assert tuple(xy(via.GetPosition()))==site and via.GetViaType()==pcb.VIATYPE_THROUGH
    assert all(via.IsOnLayer(l) and via.GetWidth(l)==(500000 if moved else 600000)
               for l in board.GetEnabledLayers().CuStack())
    assert via.GetDrillValue()==(200000 if moved else 300000)
    assert xy(front.GetStart())==list(site) and xy(front.GetEnd())==[14.8,18.8]
    assert xy(inner.GetStart())==[14.6,17.75]
    if BENT and moved:
        extension=tracks[BEND_ID]
        assert xy(inner.GetEnd())==xy(extension.GetStart())==bend_point()
        assert xy(extension.GetEnd())==list(site) and bounds(extension,CC_BOX)
        assert extension.GetNetname()==CC and extension.GetWidth()==200000 and extension.GetLayer()==pcb.In3_Cu
    else:
        assert xy(inner.GetEnd())==list(site) and BEND_ID not in tracks
    assert (front.GetLayer(),inner.GetLayer())==(pcb.F_Cu,pcb.In3_Cu) and front.GetWidth()==inner.GetWidth()==200000

def writable_fds(path):
    for fd in Path('/proc').glob('[0-9]*/fd/*'):
        try:
            if os.readlink(fd)==str(path):
                flags=(fd.parent.parent/'fdinfo'/fd.name).read_text().split('flags:')[1].split()[0]
                if int(flags,8)&os.O_ACCMODE!=os.O_RDONLY:
                    yield fd
        except (FileNotFoundError,PermissionError):
            continue

def before(source,dest,action):
    assert not list(source.glob('~*.lck')) and not list(writable_fds(source/NAME))
    dest.mkdir()
    for f in FILES:
        shutil.copyfile(source/f,dest/f)
    board=load(source)
    windows={}
    for name,box in [('CC',CC_BOX),('N',run.WINDOW)]:
        coupon.WINDOW=box
        windows[name]=dict(bounds_mm=box,objects=inventory(board))
    write(dest/'before.json',dict(action=action,source=sha(source/NAME),windows=windows,
        CC=dict(net=CC,via=VIA,front=FRONT,inner=INNER,from_mm=OLD,to_mm=NEW,
                original_land_drill_mm=[.6,.3],new_land_drill_mm=[.5,.2],through=['F.Cu','B.Cu'],
                front_joint_mm=[14.8,18.8],inner_joint_mm=[14.6,17.75],width_mm=.2),
        inner_bend=dict(uuid=BEND_ID,xy_mm=bend_point(),net=CC) if BENT else None,
        N=dict(net='MUX_TX1_N',track=run.TRACK,via=run.VIA,site_mm=SITE,from_mm=[18.8,18.8],
               track_layer='F.Cu',width_mm=.2,land_drill_mm=[.45,.2],through=['F.Cu','B.Cu'])))
    return board

def commit_stage(board,folder):
    pcb.SaveBoard(str(folder/NAME),board)
    drc(folder)

def cut_original():
    cut=ROOT/'cut'
    board=before(INPUT,cut,'remove three CC objects')
    cc_geometry(board,False)
    text=(INPUT/NAME).read_text()
    original=records(text)
    for uid in sorted(CC_IDS):
        assert text.count(original[uid])==1
        text=text.replace(original[uid],'')
    (cut/NAME).write_text(text)
    drc(cut)
def restore_pose():
    cut=ROOT/'cut'
    before(cut,POSE,'restore both joints and resized through via')
    original=records((INPUT/NAME).read_text())
    text=(cut/NAME).read_text()
    moved={uid:original[uid].replace('14.6 18.6)', '14.55 18.6)') for uid in CC_IDS}
    moved[VIA]=moved[VIA].replace('(size 0.6)', '(size 0.5)').replace('(drill 0.3)', '(drill 0.2)')
    if BENT:
        bx,by=bend_point()
        joint=f'{bx:g} {by:g}'
        moved[BEND_ID]=moved[INNER].replace('(start 14.6 17.75)',f'(start {joint})').replace(INNER,BEND_ID)
        moved[INNER]=moved[INNER].replace('(end 14.55 18.6)',f'(end {joint})')
    at=text.rindex(')')
    (POSE/NAME).write_text(text[:at]+''.join(moved[u] for u in sorted(moved))+text[at:])
    cc_geometry(load(POSE),True)
    drc(POSE)

def launch():
    board=before(POSE,DOUBLE,'add historical N launch')
    assert N_IDS.isdisjoint(objects(board))
    coupon.PINS['16']=SITE
    coupon.launch(board,['16'])
    assert all(bounds(objects(board)[u],run.WINDOW) for u in N_IDS)
    commit_stage(board,DOUBLE)

def undo(source):
    before(source,UNDO,'restore original CC objects and remove trial N if present')
    original=records((INPUT/NAME).read_text())
    text=(source/NAME).read_text()
    current=records(text)
    for uid in sorted(CC_CHANGED | (N_IDS & current.keys())):
        assert text.count(current[uid])==1
        text=text.replace(current[uid],original.get(uid,''))
    (UNDO/NAME).write_text(text)
    drc(UNDO)
    cc_geometry(load(UNDO),False)
    assert sha(UNDO/NAME)==P_INPUT

def connectivity(folder, changed, cut=False, double=False):
    a,b=load(INPUT),load(folder)
    for f in FILES:
        assert sha(folder/f)==sha(INPUT/f)
    assert immutable(folder/NAME)==immutable(INPUT/NAME)
    rec0,rec1=(records((p/NAME).read_text()) for p in (INPUT,folder))
    assert {u for u in rec0.keys()|rec1.keys() if rec0.get(u)!=rec1.get(u)}==changed
    old,new=groups(a),groups(b)
    names={key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in b.GetPads()}
    delta={n:{k:[sorted(names[u] for u in g) for g in rows] for k,rows in [('before',old[n]),('after',new[n])]}
           for n in old if old[n]!=new[n]}
    assert set(old)==set(new) and set(delta)<={CC}
    base,r=(read(p/'drc.json') for p in (INPUT,folder))
    s0,s1=(Counter(map(sig,d['violations'])) for d in (base,r))
    assert all(base.get(f)==r.get(f) for f in ('ignored_checks','schematic_parity'))
    extra=sorted((s1-s0).elements())
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    assert len(pairs)==921
    mapped=[[('R1104.1' if name=='U14.2' else name) for name in pair] for pair in pairs]
    usb=[('U14.2','R1104.2'),('U14.2','R1105.2'),('U6.26','R1104.1'),('U14.3','R1105.1')]
    membership={u:(net,i) for net,rows in new.items() for i,g in enumerate(rows) for u in g}
    def island(name):
        ref,pin=name.split('.')
        return membership[key(b.FindFootprintByReference(ref).FindPadByNumber(pin))]
    def failed(checks):
        return [(a,b) for a,b in checks if island(a)!=island(b)]
    failed_prior,failed_usb=failed(mapped),failed(usb)
    assert not failed_prior
    if not cut:
        assert not delta and counts(r)==counts(base) and not (s0-s1) and not failed_usb
        assert extra==([('via_dangling','warning',((run.VIA,*SITE),))] if double else [])
        check_connectivity(b,pairs)
    else:
        assert delta and counts(r)-counts(base)=={CC:1} and not counts(base)-counts(r)
        assert failed_usb==[('U6.26','R1104.1')]
    return dict(verified_pairs=len(pairs)-len(failed_prior),selector_pairs=len(usb)-len(failed_usb),
        failed_previous=failed_prior,failed_usb=failed_usb,pcb_sha256=sha(folder/NAME),islands=sum(map(len,new.values())),assigned_pads=len(names)-sum(not p.GetNetCode() for p in b.GetPads()),
        changed_objects=sorted(changed),pad_partition_changes=delta,CC_group=[sorted(names[u] for u in g) for g in new[CC]],
        open_by_net=counts(r),opens=len(r['unconnected_items']),nets=len(counts(r)),retained_signatures=sum((s0&s1).values()),
        added_signatures=extra,missing_signatures=sorted((s0-s1).elements()),signatures=sorted(s1.elements()))

def drills(folder):
    seq=gerber.commands(folder/'drill','PTH')
    tools={t:d for t,d in (s.split('C') for s in seq if re.fullmatch(r'T\d+C[.\d]+',s))}
    assert 'METRIC' in seq
    hits=Counter()
    for s in seq:
        if s in tools:
            tool=tools[s]
        elif s.startswith('X'):
            hits[(tool,s)]+=1
    return hits

def margins(folder, net, site, diameter):
    gerber.POINT=(site[0],-site[1])
    gerber.RAIL=net
    layers={}
    for l in gerber.LAYERS:
        path=folder/'gerber'/f'phy-joint-{l}_Cu.gbr'
        # Use the project macro parser with this specific flash and drill.
        original_scan=gerber.scan
        try:
            gerber.scan=lambda p,d,h: original_scan(p,diameter,.100)
            layers[l]=cam.measure_layer(path)
        finally:
            gerber.scan=original_scan
    return dict(layers=layers,land_copper_um=min(v['foreign_min']['land_to_copper_um'] for v in layers.values()),
                hole_land_um=min(v['by_feature'][k]['hole_to_copper_um'] for v in layers.values()
                    for k in ('component_pad','via_land') if k in v['by_feature']))

def metrology_coupon():
    # Build a separate via-only reference at the same XY using the same plotter,
    # zone settings and project rules. U4's remote ground pad anchors the zones.
    dest=ROOT/'calibration'
    dest.mkdir()
    for f in FILES:
        shutil.copyfile(POSE/f,dest/f)
    source=(POSE/NAME).read_text()
    header=source[:source.index('\n\t(footprint ')]
    outline=re.findall(r'^\t\(gr_line\n.*?^\t\)\n',source,re.M|re.S)
    zones=[z.split('\n\t\t(filled_polygon')[0]+'\n\t)\n'
           for z in re.findall(r'^\t\(zone\n.*?^\t\)\n',source,re.M|re.S) if '(net "GND")' in z]
    copper=records(source)
    anchor=[f for f in copper.values() if f.startswith('\t(footprint ') and '(property "Reference" "U4"' in f]
    assert len(outline)==4 and len(zones)==2 and len(anchor)==1
    (dest/NAME).write_text(header+'\n'+''.join(outline+anchor+[copper[VIA]]+zones)+')\n')
    drc(dest)
    run.cli('pcb','export','gerbers','--no-protel-ext','--layers','In1.Cu,In4.Cu',
            '-o',str(dest/'gerber')+'/',dest/NAME)

def containing_hole(fill,site):
    rings=[fill.CHole(i,j) for i in range(fill.OutlineCount()) for j in range(fill.HoleCount(i))
           if fill.CHole(i,j).PointInside(point(*site))]
    assert len(rings)==1
    return rings[0]

def terminal_void(fill,track,site,limit,layer):
    hole=containing_hole(fill,site)
    def max_radius(ring):
        return max(math.dist(tuple(ring.CPoint(k)),tuple(point(*site)))/1e6 for k in range(ring.PointCount()))
    radius=max_radius(hole)
    if site==NEW:
        isolated=artwork.plotted_ground(ROOT/'calibration/gerber'/f'phy-joint-{layer}_Cu.gbr')
        hole=containing_hole(isolated,site)
    own_radius=max_radius(hole)
    assert limit<own_radius<limit+.006
    own=pcb.SHAPE_POLY_SET()
    own.AddOutline(hole)
    void=shape(track)
    void.BooleanSubtract(fill)
    total=void.Area()/1e6
    void.BooleanSubtract(own)
    outside=void.Area()/1e6
    return dict(total_void_um2=total,terminal_void_um2=total-outside,outside_own_antipad_um2=outside,
                own_antipad_radius_mm=own_radius,actual_hole_max_radius_mm=radius)

def plane_checks(source,folder,added):
    old,new=load(source),load(folder)
    artwork.verify_strokes(old,source)
    artwork.verify_strokes(new,folder)
    refs={**REF,pcb.In1_Cu:pcb.In4_Cu,pcb.In4_Cu:pcb.In1_Cu}
    result={}
    for layer,name in ((pcb.In1_Cu,'In1'),(pcb.In4_Cu,'In4')):
        paths=[d/'gerber'/f'phy-joint-{name}_Cu.gbr' for d in (source,folder)]
        prev,fill=map(artwork.plotted_ground,paths)
        lost=pcb.SHAPE_POLY_SET(prev)
        lost.BooleanSubtract(fill)
        hits=[]
        count=0
        for t in old.GetTracks():
            if isinstance(t,pcb.PCB_VIA) or key(t) in added or refs[t.GetLayer()]!=layer:
                continue
            count+=1
            if lost.OutlineCount() and lost.BBox().Intersects(t.GetBoundingBox()):
                p=shape(t)
                p.BooleanIntersection(lost)
                if p.Area():
                    hits.append(dict(uuid=key(t),net=t.GetNetname(),loss_um2=p.Area()/1e6))
        moves={}
        joined=pcb.SHAPE_POLY_SET()
        for uid in sorted(added):
            t=objects(new)[uid]
            if not isinstance(t,pcb.PCB_VIA) and refs[t.GetLayer()]==layer:
                site,limit=(SITE,.425) if uid==run.TRACK else (NEW,.45)
                moves[uid]=terminal_void(fill,t,site,limit,name)
                if t.GetNetname()==CC:
                    joined.BooleanAdd(shape(t))
        witness=cc_artwork.area(*(cc_artwork.edges(p) for p in paths))
        full_cc=None
        if joined.OutlineCount():
            isolated=artwork.plotted_ground(ROOT/'calibration/gerber'/f'phy-joint-{name}_Cu.gbr')
            pad_hole=pcb.SHAPE_POLY_SET()
            pad_hole.AddOutline(containing_hole(isolated,NEW))
            joined.BooleanSubtract(fill)
            total=joined.Area()/1e6
            joined.BooleanSubtract(pad_hole)
            outside=joined.Area()/1e6
            full_cc=dict(total_void_um2=total,terminal_void_um2=total-outside,outside_own_antipad_um2=outside)
        result[name]=dict(cc_lead=full_cc,fixed_tracks=count,losses=sorted(hits,key=lambda row:row['uuid']),changed_tracks=moves,
                          strip_loss_um2=str(witness))
    return result

def cam_checks(source,folder,added):
    export(folder)
    a,b=map(drills,(source,folder))
    assert gerber.commands(source/'drill','NPTH')==gerber.commands(folder/'drill','NPTH')
    if added==CC_CHANGED:
        assert a-b=={('0.300','X14.6Y-18.6'):1}
        assert b-a=={('0.200','X14.55Y-18.6'):1}
    else:
        assert not a-b and b-a=={('0.200','X19.481Y-18.625'):1}
    before,after=(gerber.commands(p/'drill','PTH') for p in (source,folder))
    for changes,commands in ((a-b,before),(b-a,after)):
        for tool,hit in changes.elements():
            assert commands.count(hit)==1
            commands.remove(hit)
    assert before==after
    data={CC:margins(folder,CC,NEW,.5),'MUX_TX1_P':margins(folder,'MUX_TX1_P',(18.45,18.1),.45)}
    if added==N_IDS:
        data['MUX_TX1_N']=margins(folder,'MUX_TX1_N',SITE,.45)
    planes=plane_checks(source,folder,added)
    ok=all(row['land_copper_um']>=200 and row['hole_land_um']>=250 for row in data.values())
    ok &= all((p['cc_lead'] is None or p['cc_lead']['outside_own_antipad_um2']==0) and not p['losses'] and p['strip_loss_um2']=='0' and
        all(v['outside_own_antipad_um2']==0 for v in p['changed_tracks'].values()) for p in planes.values())
    return dict(margins=data,planes=planes,passes=ok,drill_removed=sorted((a-b).elements()),drill_added=sorted((b-a).elements()))

def main():
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    assert sha(INPUT/NAME)==P_INPUT and sha(LAYOUT/'runs/c1612-r1503'/NAME)==coupon.PARENT
    assert sha(LAYOUT/'layout-c1612-r1503.json')=='808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277'
    table=INPUT/'fp-lib-table'
    table.write_text(table.read_text().replace('${KIPRJMOD}/../../../..',str(run.EXPERIMENTS.parent)))
    drc(INPUT)
    assert sha(INPUT/NAME)==P_INPUT
    batch.check_parent()
    export(INPUT)
    def worker(step,bent=False):
        subprocess.run([sys.executable,'-B',__file__,step]+(['--bent'] if bent else []),check=True)
    worker('cut')
    worker('pose')
    worker('calibration')
    worker('check-pose')
    worker('launch')
    worker('check-double')
    worker('undo')
    subprocess.run([sys.executable,'-B',str(ROOT/'bends.py')],check=True)
    for step in ('pose','check-pose','launch','check-double','undo'):
        worker(step,bent=True)
    report={'cut':read(ROOT/'cut/check.json')}
    stages=[POSE,DOUBLE,ROOT/'bent-pose',ROOT/'bent-double']
    for folder in stages:
        report[folder.name]=read(folder/'check.json')
    assert not report['pose']['passes'] and not report['double']['combined_passes']
    assert report['bent-pose']['passes'] and report['bent-double']['combined_passes']
    files={p.name:p.read_bytes() for p in (ROOT/'parent.json',ROOT/'bend-screen.json')}
    nets=read(ROOT/'parent.json')['parent_window']
    for folder in [LAYOUT/'runs/c1612-r1503',INPUT,*stages]:
        board=load(folder)
        opens=counts(read(folder/'drc.json'))
        for label,box in [('cc',CC_BOX),('n',run.WINDOW)]:
            batch.WINDOW=box
            files[f'{folder.name}/window-{label}.json']=encode(batch.window(board,nets,opens))
    for stage,data in report.items():
        files[stage+'/checks.json']=encode(data)
    for p in ROOT.glob('*/before.json'):
        files[str(p.relative_to(ROOT))]=p.read_bytes()
    archive(ROOT/'checks.zip',files)
    plots={}
    for folder in [INPUT,*stages]:
        for p in [*folder.glob('gerber/*.gbr'),*folder.glob('drill/*.drl')]:
            plots[str(p.relative_to(ROOT))]=b''.join(line for line in p.read_bytes().splitlines(keepends=True)
                if not any(t in line for t in (b'TF.CreationDate,',b'G04 Created by KiCad',b'; DRILL file KiCad')))
    for p in (ROOT/'calibration/gerber').glob('*.gbr'):
        plots[str(p.relative_to(ROOT))]=b''.join(line for line in p.read_bytes().splitlines(keepends=True) if b'TF.CreationDate,' not in line and b'G04 Created by KiCad' not in line)
    archive(ROOT/'artwork.zip',plots)
    for stage in ('double','bent-double'):
        assert sha(ROOT/('bent-undo' if stage=='bent-double' else 'undo')/NAME)==P_INPUT
    for data in report.values():
        for k in ('signatures','open_by_net'):
            del data[k]
        for m in data.get('margins',{}).values():
            del m['layers']
    write(ROOT/'summary.json',dict(stages=report,input_sha256=P_INPUT,parent_sha256=coupon.PARENT,inverse_sha256=sha(UNDO/NAME),
        bend_inverse_sha256=sha(ROOT/'bent-undo'/NAME),checks_sha256=sha(ROOT/'checks.zip'),artwork_sha256=sha(ROOT/'artwork.zip')))

def measure_double():
    data=connectivity(DOUBLE,CC_CHANGED|N_IDS,double=True)
    board=load(DOUBLE)
    length={}
    tracks=objects(board)
    for pin in ('16','17'):
        pad=board.FindFootprintByReference('U6').FindPadByNumber(pin)
        via=tracks[new_id(pin+'-via')]
        assert via.IsOnLayer(pcb.B_Cu) and key(via) in {key(o) for o in board.GetConnectivity().GetConnectedItems(pad)}
        length[pin]=sum(t.GetLength()/1e6 for u,t in tracks.items() if u in {new_id(pin+'-0'),new_id(pin+'-1')})
    assert abs(length['16']-length['17'])<=.020
    data.update(length_mm=length,**cam_checks(POSE,DOUBLE,N_IDS))
    data['planes_against_input']=plane_checks(INPUT,DOUBLE,CC_CHANGED|N_IDS)
    data['combined_passes']=data['passes'] and read(POSE/'check.json')['passes'] and all(
        not row['losses'] and row['strip_loss_um2']=='0' and
        all(t['outside_own_antipad_um2']==0 for t in row['changed_tracks'].values())
        for row in data['planes_against_input'].values())
    write(DOUBLE/'check.json',data)

def measure_pose():
    if not BENT:
        write(ROOT/'cut/check.json',connectivity(ROOT/'cut',CC_IDS,cut=True))
    data=connectivity(POSE,CC_CHANGED)
    data.update(cam_checks(INPUT,POSE,CC_CHANGED))
    write(POSE/'check.json',data)

if __name__=='__main__':
    commands={'calibration':metrology_coupon,'cut':cut_original,'pose':restore_pose,'check-pose':measure_pose,
              'launch':launch,'check-double':measure_double,'undo':lambda:undo(DOUBLE)}
    if len(sys.argv)>1:
        commands[sys.argv[1]]()
    else:
        main()
