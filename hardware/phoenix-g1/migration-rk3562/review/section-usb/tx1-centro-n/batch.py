"""Cross-check the checkpoint and package the Gerber, drill and incremental evidence."""
from collections import Counter
from fractions import Fraction
import shutil
import subprocess

import pcbnew as pcb

import coupon
from coupon import NAME, key, new_id, inventory
from coupon_verify import counts, groups, sig
from package import archive, encode
from artwork import audit
from run import (CENTRES, EXPERIMENTS, INPUT, LAYOUT, P_INPUT, ROOT, WINDOW, delta, drc, export,
                 load, read, sha, verify, write)

def window(board, nets, opens):
    coupon.WINDOW = WINDOW
    local = set(inventory(board))
    seen = set()
    result = {net:[] for net in sorted(nets)}
    con = board.GetConnectivity()
    for pad in board.GetPads():
        net=pad.GetNetname()
        if net not in nets or key(pad) in seen:
            continue
        members={key(obj):obj for obj in con.GetConnectedItems(pad)}
        members[key(pad)]=pad
        assert not any(isinstance(obj,pcb.ZONE) for obj in members.values())
        pads={uid:obj for uid,obj in members.items() if isinstance(obj,pcb.PAD)}
        seen.update(pads)
        result[net].append(dict(pads=sorted(p.GetParentFootprint().GetReference()+'.'+p.GetNumber() for p in pads.values()),
                                objects_in_window=sorted(local & members.keys())))
    for net,rows in result.items():
        rows.sort(key=lambda r:r['pads'])
        assert len(rows)==opens[net]+1
        assert sum(bool(r['objects_in_window']) for r in rows)<=1
    return result

def check_parent():
    folder=LAYOUT/'runs/c1612-r1503'
    shutil.copyfile(INPUT/'fp-lib-table',folder/'fp-lib-table')
    archived=read(folder/'drc.json')
    drc(folder)
    assert sha(folder/NAME)==coupon.PARENT
    parent,input_board=load(folder),load(INPUT)
    original,combined=groups(parent),groups(input_board)
    # Compare every original same-net pad relation across the selector operation.
    changes={}
    for net in sorted(original.keys()|combined.keys()):
        old,new=original.get(net,[]),combined.get(net,[])
        if old==new:
            continue
        old_ids={u for island in old for u in island}
        new_ids={u for island in new for u in island}
        common=old_ids&new_ids
        def common_groups(rows):
            return {frozenset(row)&common for row in rows}-{frozenset()}
        assert common_groups(old)==common_groups(new)
        changes[net]=dict(added=sorted(new_ids-old_ids),removed=sorted(old_ids-new_ids))
    assert set(changes)=={'CC_OUT2_N','USB_CURRENT_SEL_N','GND'}
    p,a=read(folder/'drc.json'),read(INPUT/'drc.json')
    before,after=(Counter(sig(r) for r in d['violations']) for d in (p,a))
    assert before==Counter(sig(r) for r in archived['violations']) and sum(before.values())==121
    assert list((after-before).elements())==[('via_dangling','warning',((new_id('17-via'),18.45,18.1),))]
    assert not (before-after) and counts(p)==counts(a)==counts(archived)
    opens=counts(p)
    nets=set(read(ROOT/'prior-usb.json')['dedicated_pad_groups']) & opens.keys()
    assert len(nets)==23 and sum(opens[n] for n in nets)==34
    write(ROOT/'parent.json',dict(parent_sha256=coupon.PARENT, input_sha256=sha(INPUT/NAME),
        manifest_sha256=sha(LAYOUT/'layout-c1612-r1503.json'),parent_signatures=sorted(before.elements()),
        open_by_net=opens,selector_pad_changes=changes,window_mm=WINDOW,
        parent_window=window(parent,nets,opens), input_window=window(input_board,nets,opens)))

def package_results(results):
    baseline=read(ROOT/'parent.json')
    files={'parent.json':encode(baseline)}
    sigs=sorted(sig(row) for row in read(INPUT/'drc.json')['violations'])
    files['input-signatures.json']=encode(sigs)
    stages=['input',*results]
    for stage in results:
        folder=ROOT/stage
        board=load(folder)
        openings=counts(read(folder/'drc.json'))
        files[stage+'/islands.json']=encode(window(board,baseline['parent_window'],openings))
        for path in (folder/'before.json',ROOT/stage.replace('n','undo')/'before.json',folder/'checks.json'):
            files[str(path.relative_to(ROOT))]=path.read_bytes()
    archive(ROOT/'checks.zip',files)
    artwork={}
    for stage in stages:
        for directory in ('gerber','drill'):
            for path in (ROOT/stage/directory).iterdir():
                if path.suffix not in ('.gbr','.drl'):
                    continue
                # Strip only export timestamps so independent runs are comparable.
                data=b''.join(line for line in path.read_bytes().splitlines(keepends=True)
                              if not any(t in line for t in (b'TF.CreationDate,', b'G04 Created by KiCad', b'; DRILL file KiCad')))
                artwork[str(path.relative_to(ROOT))]=data
    assert len(artwork)==8*len(stages)
    archive(ROOT/'artwork.zip',artwork)
    stages={}
    for name,row in results.items():
        stages[name]={key:row[key] for key in ('site_mm','pcb_sha256','inverse_sha256','retained_drc','added_drc',
            'open_items','open_nets','assigned_pads','islands','verified_previous','verified_usb',
            'only_added_drill','length_mm','skew_mm','passes')}
        stages[name]['reference_loss_um2']={layer:float(Fraction(data['cc_strip_exact_loss_um2']))
                                             for layer,data in row['planes'].items()}
        stages[name]['fixed_tracks_checked']={layer:data['fixed_tracks_checked'] for layer,data in row['planes'].items()}
        stages[name]['N_uncovered_outside_antipad_um2']=row['planes']['In1']['new_N_uncovered_outside_antipad_um2']
        stages[name]['N_min_gap_um']={k:v for k,v in row['cam']['MUX_TX1_N'].items() if k!='layers'}
    write(ROOT/'summary.json',dict(manifest_sha256=baseline['manifest_sha256'],
         parent_sha256=coupon.PARENT, input_sha256=P_INPUT, stages=stages,
         evidence_sha256={f:sha(ROOT/f) for f in ('artwork.zip','checks.zip')}))

def main():
    assert subprocess.check_output(['kicad-cli','version'],text=True).strip()=='10.0.7'
    assert sha(INPUT/NAME)==P_INPUT and sha(LAYOUT/'runs/c1612-r1503'/NAME)==coupon.PARENT
    assert sha(LAYOUT/'layout-c1612-r1503.json')=='808776e652e81b466809a0ec9071aef042cd54105e73fc8eb568171d21fee277'
    table=INPUT/'fp-lib-table'
    # Rebase the delivered project's library paths into the extracted private tree.
    table.write_text(table.read_text().replace('${KIPRJMOD}/../../../..',str(EXPERIMENTS.parent)))
    drc(INPUT)
    assert sha(INPUT/NAME)==P_INPUT
    check_parent()
    export(INPUT)
    results={}
    for i,site in enumerate(CENTRES,1):
        trial=ROOT/f'n{i}'
        delta(trial,INPUT,site)
        drc(trial)
        checks=verify(trial,site)
        export(trial)
        checks.update(audit(INPUT,trial,site))
        undo=ROOT/f'undo{i}'
        delta(undo,trial,site,reverse=True)
        drc(undo)
        assert sha(undo/NAME)==P_INPUT
        checks.update(site_mm=site, inverse_sha256=sha(undo/NAME))
        write(trial/'checks.json',checks)
        results[trial.name]=checks
        if checks['passes']:
            break
    package_results(results)

if __name__=='__main__':
    main()
