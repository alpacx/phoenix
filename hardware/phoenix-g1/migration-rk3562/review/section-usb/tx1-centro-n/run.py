"""Generate each prescribed trial from the same reloaded combined P input."""
from collections import Counter
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pcbnew as pcb

import coupon
from coupon import NAME, inventory, key, new_id, sha, xy
from coupon_verify import counts, groups, sig
from mechanical import immutable

ROOT = Path('/work')
EXPERIMENTS = ROOT/'hardware/phoenix-g1/migration-rk3562/experiments'
LAYOUT = EXPERIMENTS/'phy-power-parallel'
sys.path.insert(0, str(EXPERIMENTS/'usb-current-selector'))
from verify_layout_delta import check_connectivity, records

P_INPUT = '6e40a38080e1a3f8bad3db8d560e3e090bee33e234dac4b3806a35cb947cf71f'
INPUT = ROOT/'input'
WINDOW = (18.69, 18.39, 19.72, 18.91)
CENTRES = [(19.481, 18.625), (19.487, 18.650), (19.491, 18.670)]
VIA = new_id('16-via')
TRACK = new_id('16-0')

def write(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2)+'\n')

def read(path):
    return json.loads(path.read_text())

def load(folder):
    board = pcb.LoadBoard(str(folder/NAME))
    board.BuildConnectivity()
    return board

def cli(*args):
    subprocess.run(['kicad-cli', *map(str, args)], check=True)

def drc(folder):
    cli('pcb','drc','--refill-zones','--save-board','--format','json','-o',folder/'drc.json',folder/NAME)

def export(folder):
    cli('pcb','export','gerbers','--no-protel-ext','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu','-o',str(folder/'gerber')+'/',folder/NAME)
    cli('pcb','export','drill','--excellon-separate-th','-o',str(folder/'drill')+'/',folder/NAME)

def snapshot(folder, source, site, reverse):
    # The source has completed DRC and has no KiCad lock or live writer.
    assert not list(source.glob('~*.lck'))
    target = str(source/NAME)
    for fd in Path('/proc').glob('[0-9]*/fd/*'):
        try:
            if os.readlink(fd) == target:
                flags = (fd.parent.parent/'fdinfo'/fd.name).read_text().split('flags:')[1].split()[0]
                assert int(flags, 8) & os.O_ACCMODE == os.O_RDONLY
        except (FileNotFoundError, PermissionError):
            continue
    board = load(source)
    coupon.WINDOW = WINDOW
    rows = inventory(board)
    # Include the unchanged P launch, capacitor terminals and remote TX1 pads.
    coupon.WINDOW = (17.45,16.55,20,19.10)
    adjacent = inventory(board)
    fixed_ids = {new_id(label) for label in ('17-0','17-1','17-via','return')}
    for uid,row in adjacent.items():
        if uid in fixed_ids or row.get('ref')=='C1663' or row.get('pad','').startswith(('C1663.','U6.17')):
            rows[uid]=row
    for ref in ('C601','C602'):
        for pad in board.FindFootprintByReference(ref).Pads():
            rows[key(pad)] = dict(pad=f'{ref}.{pad.GetNumber()}',net=pad.GetNetname(),
                                  xy=xy(pad.GetPosition()),layer=board.GetLayerName(pad.GetLayer()))
    coupon.WINDOW = WINDOW
    for obj in board.GetTracks():
        if obj.GetNetname() == 'CC_OUT1_N':
            rows[key(obj)] = dict(net=obj.GetNetname(), layer=obj.GetLayerName(), start=xy(obj.GetStart()),
                                  end=xy(obj.GetEnd()), width_mm=(obj.GetWidth(obj.TopLayer()) if isinstance(obj,pcb.PCB_VIA) else obj.GetWidth())/1e6)
    for pad in board.GetPads():
        row=rows.get(key(pad))
        if row is not None:
            row.pop('layer',None)
            row['copper_layers']=[board.GetLayerName(layer) for layer in board.GetEnabledLayers().CuStack()
                                  if pad.IsOnLayer(layer)]
    planned=dict(action='remove' if reverse else 'add', net='MUX_TX1_N', track_uuid=TRACK,
                 track_start_mm=[18.8,18.8], track_end_mm=site, width_mm=.2, layer='F.Cu',
                 via_uuid=VIA, via_xy_mm=site, via_span=['F.Cu','B.Cu'], via_diameter_mm=.45, drill_mm=.2)
    write(folder/'before.json', dict(source_sha256=sha(source/NAME), window_mm=WINDOW, objects=rows,
                                    planned=planned))
    return board

def delta(folder, source, site, reverse=False):
    folder.mkdir()
    for name in ('phy-joint.kicad_pro','phy-joint.kicad_dru','fp-lib-table'):
        shutil.copyfile(source/name, folder/name)
    board = snapshot(folder, source, site, reverse)
    tracks = {key(t):t for t in board.GetTracks()}
    mux = board.FindFootprintByReference('U6')
    assert xy(mux.FindPadByNumber('16').GetPosition()) == [18.8,18.8]
    if reverse:
        for uid in (TRACK,VIA):
            assert tracks[uid].GetNetname() == 'MUX_TX1_N'
            board.Remove(tracks[uid])
    else:
        assert sha(source/NAME) == P_INPUT and TRACK not in tracks and VIA not in tracks
        coupon.PINS['16'] = site
        coupon.launch(board,['16'])
        for t in board.GetTracks():
            if key(t) in (TRACK,VIA):
                box=t.GetBoundingBox()
                for x,y in (xy(box.GetOrigin()),xy(box.GetEnd())):
                    assert WINDOW[0]<=x<=WINDOW[2] and WINDOW[1]<=y<=WINDOW[3]
    pcb.SaveBoard(str(folder/NAME), board)

def verify(folder, site):
    base, trial = load(INPUT), load(folder)
    old, new = (records((d/NAME).read_text()) for d in (INPUT,folder))
    assert new.keys()-old.keys() == {TRACK,VIA} and all(new[k]==v for k,v in old.items())
    assert immutable(folder/NAME)==immutable(INPUT/NAME)
    for project_file in ('phy-joint.kicad_dru','phy-joint.kicad_pro'):
        assert sha(folder/project_file)==sha(INPUT/project_file)
    pairs=read(LAYOUT/'layout-c1612-r1503.json')['verified_pairs']
    check_connectivity(trial,pairs)
    islands=groups(trial)
    assert islands==groups(base)
    a,b=(read(d/'drc.json') for d in (INPUT,folder))
    old_sigs,new_sigs=(Counter(map(sig,r['violations'])) for r in (a,b))
    extra = list((new_sigs-old_sigs).elements())
    assert sum(old_sigs.values())==122 and not (old_sigs-new_sigs)
    assert extra == [('via_dangling','warning',((VIA,*site),))]
    assert counts(a)==counts(b) and len(b['unconnected_items'])==287 and len(counts(b))==189
    for field in ('schematic_parity','ignored_checks'):
        assert a.get(field)==b.get(field)
    tracks={key(t):t for t in trial.GetTracks()}
    lengths={}
    for pin in ('16','17'):
        pad=trial.FindFootprintByReference('U6').FindPadByNumber(pin)
        via=tracks[new_id(pin+'-via')]
        assert via.IsOnLayer(pcb.B_Cu) and key(via) in {key(o) for o in trial.GetConnectivity().GetConnectedItems(pad)}
        lengths[pin]=sum(tracks[new_id(k)].GetLength()/1e6 for k in ([pin+'-0',pin+'-1'] if pin=='17' else [pin+'-0']))
    skew=abs(lengths['16']-lengths['17'])
    assert skew<=.020 and len(pairs)==921
    return dict(pcb_sha256=sha(folder/NAME), input_sha256=P_INPUT, added_drc=extra, retained_drc=122,
                open_items=287,open_nets=189,open_by_net=counts(b), verified_previous=len(pairs), verified_usb=4,
                all_pad_partitions_identical=True, assigned_pads=sum(len(g) for n in islands.values() for g in n),
                islands=sum(map(len,islands.values())), B_Cu_access=['U6.16','U6.17'], length_mm=lengths,skew_mm=skew)
