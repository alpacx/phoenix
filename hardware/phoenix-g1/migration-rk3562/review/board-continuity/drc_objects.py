"""Publish DRC deltas independently of KiCad's choice of ratsnest endpoints."""
import re
from check_board import *

def markers(data,category):
    rows=Counter()
    for entry in data[category]:
        nets={m.group(1) for obj in entry['items'] if (m:=re.search(r'\[([^]]+)\]',obj['description']))}
        if category=='unconnected_items':
            assert len(nets)==1
        rows[tuple(sorted(nets)),signature(entry)]+=1
    return rows

def details(counts):
    return [dict(nets=nets,type=kind,severity=severity,items=[dict(uuid=k,x=x,y=y) for k,x,y in objects])
            for nets,(kind,severity,objects) in sorted(counts.elements())]

def counts_by_net(rows):
    out=Counter()
    for (nets,_),count in rows.items():
        out[nets[0]]+=count
    return out

def add_stages(result,before,changes):
    for stage,closed in changes.items():
        after=read((W/stage/NAME).with_suffix('.drc.json'))
        assert all(before[k]==after[k] for k in ('ignored_checks','schematic_parity','included_severities'))
        sig=markers(after,'violations')
        assert sig==markers(before,'violations')
        old,new=[markers(report,'unconnected_items') for report in (before,after)]
        n0,n1=map(counts_by_net,(old,new))
        assert n0-n1==Counter(closed) and not n1-n0
        result['stages'][stage]=dict(
            pcb_sha256=sha(W/stage/NAME),open_nets=len(n1),opens=sum(n1.values()),closed_by_net=closed,
            violations_added=details(sig-markers(before,'violations')),violations_removed=details(markers(before,'violations')-sig),
            unconnected_markers_added=details(new-old),unconnected_markers_removed=details(old-new))
        before=after
    return n1

NEXT_STAGES={'u8-tx2':{'USB_TX2_P':1,'USB_TX2_N':1},'mux-tx1':{'MUX_TX1_P':1,'MUX_TX1_N':1},'u8-returns':{}}

def main():
    before=drc(W/'adopted'/NAME)
    assert len(before['violations'])==121 and len(before['unconnected_items'])==287
    prior=markers(before,'violations')
    result={'coordinate_units':before['coordinate_units'],'adopted_signatures':details(prior),'stages':{}}
    changes={'combined':{'USB_DP':1,'+1V1_LPDDR4':3},'b6':{'USB_DP':1},'dm':{'USB_DM':1},'ritorno':{}}
    changes.update(NEXT_STAGES)
    n1=add_stages(result,before,changes)
    result['final_selector_open_count_by_net_matches']=counts_by_net(markers(read((W/'selector'/NAME).with_suffix('.drc.json')),'unconnected_items'))==n1
    assert result['final_selector_open_count_by_net_matches']
    (W/'drc-objects.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')

if __name__=='__main__':
    main()
