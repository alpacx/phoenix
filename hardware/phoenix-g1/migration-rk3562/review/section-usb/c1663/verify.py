"""Audit reloaded board, native DRC, original pad partitions and both fixed rail branches."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys

import pcbnew as pcb

from coupon import BRANCHES, CAP, GND_VIA, NAME, OLD_GND, inventory, key, new_id, sha

def groups(board):
    c = board.GetConnectivity()
    seen = set()
    result = defaultdict(list)
    for pad in board.GetPads():
        if not pad.GetNetCode() or key(pad) in seen:
            continue
        members = {key(pad)} | {key(o) for o in c.GetConnectedItems(pad) if isinstance(o, pcb.PAD)}
        assert not members & seen
        seen.update(members)
        result[pad.GetNetname()].append(sorted(members))
    return {net:sorted(islands) for net,islands in result.items()}

def sig(row):
    return row['type'],row['severity'],tuple(sorted((i['uuid'], i['pos']['x'], i['pos']['y']) for i in row['items']))

def read(path):
    return json.loads(path.read_text())

def counts(drc):
    return Counter(re.search(r'\[([^]]+)\]', row['items'][0]['description'])[1] for row in drc['unconnected_items'])

def main(root, stage):
    folder = root/stage
    with_selector = stage.startswith('combined')
    source = root/'selector' if with_selector else root
    layout = root/'hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel'
    sys.path.insert(0,str(layout.parent/'usb-current-selector'))
    from verify_layout_delta import check_connectivity, records
    base_path, path = source/NAME, folder/NAME
    base, board = (pcb.LoadBoard(str(f)) for f in (base_path,path))
    base.BuildConnectivity()
    board.BuildConnectivity()
    old, new = groups(base), groups(board)
    changes = {net:dict(before=old.get(net), after=new.get(net))
               for net in sorted(old.keys() | new.keys()) if old.get(net) != new.get(net)}
    pads = {key(p):p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in board.GetPads()}
    diff = {}
    for net,change in changes.items():
        diff[net] = {k:[sorted(pads[i] for i in group) for group in change[k]] for k in ('before','after')}
    r0 = read(source/('fresh.json' if source==root else 'drc.json'))
    r1 = read(folder/'drc.json')
    before, after = (Counter(map(sig,r['violations'])) for r in (r0,r1))
    first, last = counts(r0),counts(r1)
    tracks = {key(t):t for t in board.GetTracks()}
    con = board.GetConnectivity()
    cap = board.FindFootprintByReference('C1663')
    def linked(p):
        return {key(o) for o in con.GetConnectedItems(p)}
    rail = linked(cap.FindPadByNumber("1"))
    gnd = linked(cap.FindPadByNumber("2"))
    pairs = read(layout/'layout-c1612-r1503.json')['verified_pairs']
    if with_selector:
        check_connectivity(board,pairs)
        previous_ok = len(pairs)
    else:
        islands = {u:frozenset(group) for gs in new.values() for group in gs for u in group}
        byname = {name:u for u,name in pads.items()}
        failed = [(a,b) for a,b in pairs if byname[b] not in islands[byname[a]]]
        previous_ok = len(pairs)-len(failed)
    olditems,newitems = records(base_path.read_text()),records(path.read_text())
    changed = sorted(k for k in olditems.keys() | newitems.keys() if olditems.get(k)!=newitems.get(k))
    loc = inventory(board)
    mux = board.FindFootprintByReference('U6')
    launches = {}
    for pin in ('17','16'):
        k = new_id(pin+'-via')
        if k not in tracks:
            continue
        length = sum(t.GetLength()/1e6 for u,t in tracks.items() if u in {new_id(pin+'-0'),new_id(pin+'-1')})
        launches[pin] = dict(via_uuid=k, through_to_B=tracks[k].IsOnLayer(pcb.B_Cu) and k in linked(mux.FindPadByNumber(pin)),
                             length_mm=length)
    result = dict(stage=stage, pcb_sha256=sha(path), reference_sha256=sha(base_path),
                  previous_pairs_passed=previous_ok, previous_pairs_tested=len(pairs), selector_pairs_passed=4 if with_selector else 0,
                  retained_drc=sum((before & after).values()), missing_drc=list((before-after).elements()),
                  added_drc=[r for r in r1['violations'] if sig(r) in (after-before)],
                  open_items=sum(last.values()), open_nets=len(last), open_increase=last-first, open_decrease=first-last,
                  assigned_pad_count=sum(bool(p.GetNetCode()) for p in board.GetPads()),
                  failed_previous_pairs=[] if with_selector else failed,
                  after_islands=sum(map(len,new.values())), before_islands=sum(map(len,old.values())),
                  partition_changes=diff, rail_branches_at_pad1={k:k in rail for k in BRANCHES},
                  fixed_via_at_pad2=GND_VIA in gnd, launches=launches,
                  return_length_mm=tracks[new_id('return')].GetLength()/1e6 if new_id('return') in tracks else None,
                  explicit_deltas={u:loc.get(u) for u in changed})
    if len(launches)==2:
        result['skew_mm']=abs(launches['17']['length_mm']-launches['16']['length_mm'])
    expected=set(OLD_GND+[CAP])
    if stage not in ('cut','reverse'):
        expected.add(new_id('return'))
    for pin in launches:
        expected.update(new_id(s) for s in [pin+'-via',pin+'-0'])
        if pin=='17':
            expected.add(new_id('17-1'))
    assert set(changed)==(set() if stage=='reverse' else expected)
    if stage=='cut':
        assert set(changes)=={'GND'} and last-first=={'GND':1} and not first-last
        assert first['GND']+1==last['GND'] and all(k in rail for k in BRANCHES) and GND_VIA not in gnd
        assert before==after and len(failed)==1 and 'C1663.2' in failed[0]
    print(json.dumps(result,sort_keys=True,indent=2))
    if stage != 'cut':
        assert not changes and all(k in rail for k in BRANCHES) and GND_VIA in gnd
        assert first==last and previous_ok==len(pairs)==921 and sum(before.values())==121 and not (before-after)
        if launches:
            added = list((after-before).elements())
            assert sorted((s[0],s[2][0][0]) for s in added)==sorted(('via_dangling',v['via_uuid']) for v in launches.values())
            assert all(v['through_to_B'] for v in launches.values()) and result.get('skew_mm',0)<=.020
        else:
            assert before==after
        if stage=='reverse':
            assert not changed and sha(path)==sha(base_path)
        else:
            assert result['return_length_mm']<=1.370

if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2])
