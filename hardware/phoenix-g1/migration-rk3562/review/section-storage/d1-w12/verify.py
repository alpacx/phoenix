"""Reload the cut and repair. Compare all physical pad groups with the parent."""
from collections import Counter
import hashlib

import pcbnew as pcb

import coupon
import delta as d
import groups
import replay as cad
from reference_paths import projection
from reset_checks import invariant


def digests(partitions):
    return hashlib.sha256(repr(sorted(partitions)).encode()).hexdigest()


def describe(board, groupset):
    pads={cad.uid(p):p for fp in board.GetFootprints() for p in fp.Pads()}
    return [sorted(pads[k].GetParentFootprint().GetReference()+'.'+pads[k].GetNumber()
                   for k in group) for group in sorted(groupset)]


def controls(board, pairs):
    via=next(o for o in board.GetTracks() if cad.uid(o)==d.VIA)
    assert via.GetViaType()==pcb.VIATYPE_THROUGH and via.IsOnLayer(pcb.In3_Cu)
    assert cad.xy(via.GetPosition())==[34.2,16.6]
    connected=board.GetConnectivity().GetConnectedItems(cad.pad(board,'U8001.A4'))
    assert d.VIA in {cad.uid(o) for o in connected}
    assert cad.retained(board,[('U8001.A4','U1.J26')])==0
    assert cad.retained(board,pairs)==len(pairs)


def run():
    parent=cad.load(d.path('A'))
    project=cad.read(cad.layout/'layout-c1612-r1503.json')
    assert cad.sha(cad.source)==project['sha256']
    pairs=project['verified_pairs']
    inherited=cad.read(cad.root/'d1-batch.json')['checks']
    assert len(pairs)==921 and inherited['board_sha256']==cad.sha(d.path('A'))==d.SHA
    local=inherited['local_pairs']+inherited['local_controls']
    baseline=cad.read(d.path('A').with_name('drc.json'))
    signatures=cad.signatures(baseline)
    opens=Counter(map(cad.net,baseline['unconnected_items']))
    assert (sum(signatures.values()),sum(opens.values()),len(opens))==(122,287,189)
    expected=Counter((k,level,tuple(map(tuple,items))) for k,level,items in inherited['baseline_drc'])
    expected.update({('via_dangling','warning',((d.VIA,34.2,16.6),)):1})
    assert signatures==expected and opens==Counter(inherited['open_counts'])
    assert ('via_dangling','warning',((d.VIA,34.2,16.6),)) in signatures
    original=coupon.groups(parent)
    raw=d.path('A').read_text()
    old=cad.records(raw)
    reports={}
    groups.t.WINDOW=d.WINDOW
    previous_edges=groups.classify('A')
    for case in ('A','cut','B','inverse'):
        board=cad.load(d.path(case))
        current=coupon.groups(board)
        data={}
        assert len(original)==900
        cad.check_connectivity(board,[] if case=='cut' else pairs)
        controls(board,local)
        data['layout_pairs_retained']=cad.retained(board,[['R1104.1' if pin=='U14.2' else pin for pin in pair] for pair in pairs])
        data['w12_to_c1647']=bool(cad.retained(board,[d.PADS[:2]]))
        assert data['w12_to_c1647']==(case!='cut')
        missing=original-current
        split=current-original
        if case=='cut':
            assert len(missing)==1 and len(split)==2
            assert set(next(iter(missing)))==set().union(*split)
        else:
            assert not missing and not split
        data.update(partitions=len(current),pad_partition_sha256=digests(current),
                    split_into=describe(board,split),usb_passed=4,storage_controls_passed=len(local),
                    A4_to_In3=True)
        for label in ('drc',) if case=='A' else ('refill','drc'):
            doc=cad.read(d.path(case).with_name(label+'.json'))
            sig=cad.signatures(doc)
            num=Counter(map(cad.net,doc['unconnected_items']))
            if case!='cut':
                assert sig==signatures and num==opens
            else:
                assert num==opens+Counter({d.RAIL:1})
            data[label]=dict(added=sorted((sig-signatures).elements()),removed=sorted((signatures-sig).elements()),
                             joins=sum(num.values()),nets=len(num))
        if case=='cut':
            assert ['U2.W12'] in data['split_into'] and data['layout_pairs_retained']==920
        assert invariant(raw)==invariant(d.path(case).read_text())
        if case=='B':
            new=cad.records(d.path(case).read_text())
            assert old.keys()-new.keys()=={d.OLD} and new.keys()-old.keys()==set(d.IDS)
            assert all(old[k]==new[k] for k in old.keys() & new.keys())
            tracks={cad.uid(o):o for o in board.GetTracks()}
            all_sections=[tracks[k] for k in d.IDS]
            for obj,a,b in zip(all_sections,d.POINTS,d.POINTS[1:]):
                assert (cad.xy(obj.GetStart()),cad.xy(obj.GetEnd()))==(list(a),list(b))
                assert obj.GetWidth()==200000 and obj.GetLayer()==pcb.F_Cu and obj.GetNetname()==d.RAIL
            losses={}
            for pl in (pcb.In1_Cu,pcb.In4_Cu):
                before=coupon.ground(parent,pl)
                after=coupon.ground(board,pl)
                lost=before.CloneDropTriangulation()
                lost.BooleanSubtract(after)
                gained=after.CloneDropTriangulation()
                gained.BooleanSubtract(before)
                assert lost.Area()==gained.Area()==0
                losses[board.GetLayerName(pl)]=dict(loss_mm2=lost.Area()/1e12,gain_mm2=gained.Area()/1e12)
            area={}
            for label,items in [('deviation',all_sections[1:-1]),('whole_branch',all_sections)]:
                shape=projection(items)
                projected=shape.Area()/1e12
                shape.BooleanSubtract(coupon.ground(board,pcb.In1_Cu))
                area[label]=dict(projected_mm2=projected,uncovered_mm2=shape.Area()/1e12)
            assert all(v['uncovered_mm2']==0 for v in area.values())
            data.update(planes=losses,In1_reference=area)
            assert groups.classify('B')==previous_edges
        reports[case]=data
    assert cad.sha(d.path('inverse'))==d.SHA
    cad.write(cad.root/'checks.json',dict(cases=reports,section_edges=previous_edges,
              signatures=sorted(signatures.elements()),open_counts=opens,
              adopted_sha256=project['sha256'],candidate_sha256=cad.sha(d.path('B')),
              inverse_sha256=d.SHA))

if __name__=='__main__':
    run()
