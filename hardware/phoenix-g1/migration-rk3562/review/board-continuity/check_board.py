"""Rebuild private copper on the adopted project and check the reloaded native result."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

import pcbnew as pcb

W = Path('/work')
D = W/'hardware/phoenix-g1/migration-rk3562'
E = D/'experiments'
P = E/'phy-power-parallel'
S = E/'usb-current-selector'
sys.path.insert(0, str(S))
from verify_layout_delta import check_connectivity, records, write_combined_layout

NAME = 'phy-joint.kicad_pcb'
INPUTS = {
    'adopted': '4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2',
    'usb': '2f27eb913068ec10514b6aa940fa704cc9379f373399719d7641f4b34d7417c3',
    'memory': '702a7af646e836559fd4c724b105e260711bf984865c42b873668ae4db93370d',
}
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text())

def uid(obj):
    return obj.m_Uuid.AsString()

def project(stage):
    folder = W/stage
    folder.mkdir(exist_ok=True)
    for ext in ('kicad_pro', 'kicad_dru'):
        src = W/'adopted'/f'phy-joint.{ext}'
        if folder != src.parent:
            shutil.copyfile(src, folder/src.name)
    (folder/'fp-lib-table').write_text((W/'fp-lib-table.in').read_text().replace('${KIPRJMOD}/../../../..', str(D)))
    return folder/NAME

def load(path):
    board = pcb.LoadBoard(str(path))
    board.BuildConnectivity()
    return board

def islands(board):
    conn = board.GetConnectivity()
    seen = set()
    groups = set()
    for pad in board.GetPads():
        if not pad.GetNetCode() or uid(pad) in seen:
            continue
        members = frozenset({uid(pad)} | {uid(o) for o in conn.GetConnectedItems(pad) if isinstance(o, pcb.PAD)})
        assert not members & seen
        groups.add(members)
        seen.update(members)
    return groups

def native_pairs(board,pairs):
    groups=islands(board)
    owner={k:g for g in groups for k in g}
    def key(label):
        ref,number=label.split('.')
        return uid(board.FindFootprintByReference(ref).FindPadByNumber(number))
    for src,dst in pairs:
        assert owner[key(src)]==owner[key(dst)], (src,dst)
    return len(pairs)

def with_joins(groups, board, pairs):
    expected = groups.copy()
    for a,b in pairs:
        objects = [board.FindFootprintByReference(label.split('.')[0]).FindPadByNumber(label.split('.')[1]) for label in (a,b)]
        left,right = [next(g for g in expected if uid(obj) in g) for obj in objects]
        assert left != right, (a,b)
        expected -= {left,right}
        expected.add(left|right)
    return expected

def signature(r):
    return (r['type'],r['severity'],tuple(sorted((i['uuid'],i['pos']['x'],i['pos']['y']) for i in r['items'])))

def drc(path):
    out = path.with_suffix('.drc.json')
    subprocess.run(['kicad-cli','pcb','drc','--format','json','-o',str(out),str(path)],check=True)
    return read(out)

def check_joins(report, prior, expected):
    sig = Counter(map(signature,report['violations']))
    added,removed = sig-prior,prior-sig
    assert not added and not removed, (added,removed)
    assert len(report['unconnected_items']) == expected
    return dict(open=expected, signatures=sum(sig.values()), added=list(added.elements()),removed=list(removed.elements()))

def reference(board,layer):
    zones = [z for z in board.Zones() if z.GetNetname()=='GND' and z.HasFilledPolysForLayer(layer)]
    assert len(zones)==1
    return zones[0].GetFilledPolysList(layer)

def edges(board,layer):
    fill = reference(board,layer)
    assert fill.OutlineCount()==1
    contours = [fill.COutline(0)] + [fill.CHole(0,i) for i in range(fill.HoleCount(0))]
    result = set()
    for ring in contours:
        points = [tuple(ring.CPoint(i)) for i in range(ring.PointCount())]
        result.update(zip(points,points[1:]+points[:1]))
    return result

def main():
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    manifest = P/'layout-c1612-r1503.json'
    assert sha(manifest)=='808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277'
    for k,h in INPUTS.items():
        assert sha(project(k))==h
    a,m,u=[project(k) for k in ('adopted','memory','usb')]
    path=project('combined')
    previous=read(manifest)['verified_pairs']
    assert read(manifest)['sha256']==sha(a)
    write_combined_layout(a,m,u,path)
    geometry=[records(p.read_text()) for p in (a,m,u,path)]
    base,mem,usb,combined=geometry
    def difference(x,y):
        return {k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)}
    md,ud=difference(base,mem),difference(base,usb)
    assert not md & ud
    assert difference(usb,combined)==md and all(combined.get(k)==mem.get(k) for k in md)
    assert difference(mem,combined)==ud and all(combined.get(k)==usb.get(k) for k in ud)
    ba,bm,bu,bc=[load(p) for p in (a,m,u,path)]
    p0=islands(ba)
    usb_pair=[('J1.A6','U9.1')]
    rail=[(f'U2.{n}','L403.2') for n in ('F3','U3','K3')]
    assert islands(bu)==with_joins(p0,ba,usb_pair)
    assert islands(bm)==with_joins(p0,ba,rail)
    assert islands(bc)==with_joins(p0,ba,usb_pair+rail)
    planes={}
    for layer in (pcb.In1_Cu,pcb.In4_Cu):
        old,left,right,both=[edges(b,layer) for b in (ba,bm,bu,bc)]
        assert not (old^left)&(old^right)
        assert both == (left ^ right ^ old)
        planes[bc.GetLayerName(layer)]={'memory_changed_edges':len(old^left),'usb_changed_edges':len(old^right),'unexplained_edges':0}
    with zipfile.ZipFile(W/'prior.zip') as archive:
        signatures=json.loads(archive.read('adopted/signatures.json'))
    prior=Counter((k,v,tuple(map(tuple,items))) for k,v,items in signatures)
    result=check_joins(drc(path),prior,283)
    selector=project('selector')
    common=P/'runs/pmic-image-ldo-c468'/NAME
    config=read(S/'verification.json')
    assert sha(common)==config['parent'] and sha(S/NAME)==config['pcb_sha256']
    write_combined_layout(common,path,S/NAME,selector)
    check_connectivity(load(selector),previous+usb_pair+rail)
    sel=check_joins(drc(selector),prior,283)
    result.update(native_layout_pairs=native_pairs(bc,previous),native_private_pairs=native_pairs(bc,usb_pair+rail),inputs=INPUTS,pcb_sha256=sha(path),planes=planes,groups_before=len(p0),groups_after=len(islands(bc)),joins=usb_pair+rail,
                  usb_selector=dict(**sel,layout_pairs=len(previous),new_pairs=4,selector_pairs=4,sha256=sha(selector)),
                  delta_memory=sorted(md),delta_usb=sorted(ud),rules_sha256=sha(path.with_suffix('.kicad_dru')),project_sha256=sha(path.with_suffix('.kicad_pro')))
    (W/'combined.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    main()
