"""Generate and validate the single-diagonal In3 experiment on private copies."""
from collections import Counter
import itertools
import shutil
import sys
import uuid

import pcbnew as pcb

import coupon
import replay as cad

original = coupon.removed[0]
reset = [(36.775, 7.350), (36.775, 6.975), (37.175, 6.575), (37.800, 6.575),
         (38.225, 7.000), (39.300, 7.000), (44.900, 6.400)]
clock = [(37.250, 6.750), (37.250, 7.025), coupon.site]
exit_point = (37.425, 7.675)
window = (36.4, 6.4, 39.45, 7.9)
pairs = cad.read(cad.layout / 'layout-c1612-r1503.json')['verified_pairs']
parent_sha = '4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2'
prior_sha = '7bbade4a5d0a87b1b085b2b1382171df4645a76dc0258a88d828a00fdbc0e9dd'
assert cad.sha(cad.source) == parent_sha and cad.sha(cad.root/'prior-combined'/cad.source.name) == prior_sha

def key(label):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'phoenix/section-storage/reset-in3/' + label))

def tracks(prefix, net, layer, vertices):
    return [{'uuid':key(f'{prefix}-{i}'), 'net':net, 'layer':layer,
             'start':a, 'end':b, 'width':.2} for i,(a,b) in enumerate(itertools.pairwise(vertices))]

reroute = tracks('reset','EMMC_RESET_N','In3.Cu',reset)
access = tracks('launch','EMMC_CLK','B.Cu',clock) + [
    {'uuid':key('via'),'net':'EMMC_CLK','center':coupon.site,'diameter':.45,'drill':.2}
] + tracks('exit','EMMC_CLK','In3.Cu',[coupon.site,exit_point])

def path(name):
    return cad.root / name / cad.source.name

def snapshot(board):
    box = pcb.BOX2I(cad.point(window[0],window[1]),cad.point(window[2]-window[0],window[3]-window[1]))
    items = list(board.GetTracks()) + [p for f in board.GetFootprints() for p in f.Pads()]
    return sorted((cad.geometry(board,t) | {'copper_layers':[board.GetLayerName(layer)
                       for layer in coupon.layers if t.IsOnLayer(layer)],
                       'layer':board.GetLayerName(t.GetParentFootprint().GetLayer()
                                   if isinstance(t,pcb.PAD) else t.GetLayer())}
                   for t in items if t.GetBoundingBox().Intersects(box)
                   or t.GetNetname() in ('EMMC_RESET_N','EMMC_CLK')),key=lambda row:row['uuid'])

def prepare(name):
    source = {'cut':cad.source,'reset':path('cut'),'m6':path('reset'),
              'rollback':path('m6'),'reset-usb':cad.root/'prior-combined'/cad.source.name,
              'm6-usb':path('reset-usb')}[name]
    out = path(name)
    out.parent.mkdir()
    config = cad.selector if 'usb' in name else cad.root
    for filename in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):
        shutil.copyfile(config/filename,out.parent/filename)
    board = cad.load(source)
    remove = {'cut':[original], 'reset-usb':[original],
              'rollback':[s['uuid'] for s in reroute+access]}.get(name,[])
    add = {'reset':reroute,'reset-usb':reroute,'m6':access,'m6-usb':access}.get(name,[])
    items = {cad.uid(t):t for t in board.GetTracks()}
    if original in remove:
        assert cad.geometry(board,items[original]) == dict(uuid=original,net='EMMC_RESET_N',
              layer='In3.Cu',width=.2,start=[36.5,7.3],end=[44.9,6.4])
    cad.write(out.with_name('before.json'),dict(source_sha256=cad.sha(source),objects=snapshot(board),
              remove=remove,add=add,restore=[original] if name=='rollback' else []))
    remap = {}
    for k in remove:
        board.Remove(items[k])
    if name=='rollback':
        baseline = cad.load(cad.source)
        obj = next(t for t in baseline.GetTracks() if cad.uid(t)==original).Duplicate()
        remap[cad.uid(obj)] = original
        board.Add(obj)
        obj.SetNet(cad.pad(board,coupon.reset[0]).GetNet())
    for spec in add:
        if 'drill' in spec:
            item = pcb.PCB_VIA(board)
            item.SetViaType(pcb.VIATYPE_THROUGH)
            item.SetLayerPair(pcb.F_Cu,pcb.B_Cu)
            item.SetWidth(450000)
            item.SetDrill(200000)
            item.SetPosition(cad.point(*spec['center']))
        else:
            item = pcb.PCB_TRACK(board)
            item.SetStart(cad.point(*spec['start']))
            item.SetEnd(cad.point(*spec['end']))
            item.SetWidth(200000)
            item.SetLayer(board.GetLayerID(spec['layer']))
        remap[cad.uid(item)] = spec['uuid']
        board.Add(item)
        item.SetNet(board.FindNet(spec['net']))
    pcb.SaveBoard(str(out),board)
    text = out.read_text()
    for temporary,fixed in remap.items():
        assert text.count(temporary)==1
        text = text.replace(temporary,fixed)
    out.write_text(text)

def verify(name):
    file = path(name)
    ref = cad.root/'prior-combined'/cad.source.name if 'usb' in name else cad.source
    for ext in ('.kicad_pro','.kicad_dru'):
        assert cad.sha(file.with_suffix(ext)) == cad.sha(ref.with_suffix(ext))
    board, parent = cad.load(file),cad.load(ref)
    baseline = cad.read(cad.root/'fresh.json')
    report = cad.read(file.with_name('drc.json'))
    signatures = cad.signatures(report)
    archived = cad.signatures(cad.read(cad.root/'drc.json'))
    assert cad.signatures(baseline) == archived and sum(archived.values())==121
    assert signatures == cad.signatures(cad.read(file.with_name('refill.json')))
    diff = list((signatures-archived).elements())
    old,new = (cad.records(p.read_text()) for p in (ref,file))
    cut,restored,has_m6 = name=='cut',name=='rollback',name.startswith('m6')
    assert set(old)-set(new) == (set() if restored else {original})
    expected = ([] if cut or restored else reroute) + (access if has_m6 else [])
    assert set(new)-set(old) == {s['uuid'] for s in expected}
    assert all(old[k]==new[k] for k in old.keys() & new.keys())
    groups_before, groups_after = coupon.groups(parent),coupon.groups(board)
    expected_open=Counter(map(cad.net,baseline['unconnected_items']))
    if cut:
        expected_open['EMMC_RESET_N']+=1
    assert Counter(map(cad.net,report['unconnected_items']))==expected_open
    reset_ok = cad.retained(board,[coupon.reset])
    assert reset_ok == int(not cut) and not cad.retained(board,[coupon.clock])
    if 'usb' in name:
        cad.check_connectivity(board,pairs)
        preserved=len(pairs)
    else:
        preserved=cad.retained(board,pairs)
    assert preserved==921-int(cut)
    assert not archived-signatures
    if cut:
        assert len(groups_before-groups_after)==1 and len(groups_after-groups_before)==2
        ends={cad.uid(cad.pad(board,pin)) for pin in coupon.reset}
        assert set(next(iter(groups_before-groups_after)))==ends
    else:
        assert groups_before==groups_after
    if has_m6:
        island={cad.uid(t) for t in board.GetConnectivity().GetConnectedItems(cad.pad(board,coupon.clock[0]))}
        assert {s['uuid'] for s in access} <= island
        assert len(diff)==1 and diff[0][0]=='track_dangling' and diff[0][2][0][0]==access[-1]['uuid'],diff
    elif not cut:
        assert not diff,diff
    nets=Counter(map(cad.net,report['unconnected_items']))
    assert sum(nets.values())==287+int(cut) and len(nets)==189+int(cut)
    assert sum(cad.select(v) for v in report['unconnected_items'])==19+int(cut)
    if restored:
        assert cad.sha(file)==parent_sha
    cad.write(file.with_name('checks.json'),dict(sha256=cad.sha(file),baseline=cad.sha(ref),
              physical_groups=len(groups_after),lost_groups=sorted(groups_before-groups_after),
              resulting_groups=sorted(groups_after-groups_before),reset=reset_ok,clk_to_R8004=0,
              M6_through_exit=has_m6,preserved_pairs=preserved,USB_pairs=4 if 'usb' in name else 0,
              opens=sum(nets.values()),open_nets=len(nets),storage_opens=19+int(cut),
              DRC_signatures=sum(signatures.values()),added=diff,removed=[],
              new_violations=[v for v in report['violations'] if cad.signatures({'violations':[v]})-archived],
              planes_unchanged=cad.plane(board)==cad.plane(parent)))
    if not has_m6:
        assert cad.plane(board)==cad.plane(parent)

if __name__=='__main__':
    {'prepare':prepare,'verify':verify}[sys.argv[1]](sys.argv[3])
