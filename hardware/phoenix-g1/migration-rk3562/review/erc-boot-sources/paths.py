"""Reconcile ERC items with explicit physical-source handoffs and PCB continuity."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import pcbnew as p

MIG=Path(__file__).resolve().parents[2]
PCB=MIG/'experiments/phy-power-parallel/runs/eth-cfg-ext-lcsc/phy-joint.kicad_pcb'
APPROVED=MIG/'review/erc-lcsc-parity/verification.json'
SHA='8718a38e1e87f4ee904bc4c44f7e61400e3cdc4a355beb5f13829ee874233255'
# Each tuple represents copper on a single named net. Between tuples
# the indicated device (e.g. inductor or 0 ohm strap) supplies the handoff.
PATHS={
 'DS1.8':[('J1.A1','DS1.8')],
 'U8001.E6':[('U4.55','R8007.1'),('R8007.2','U8001.E6')],
 'U5.11':[('U4.55','R530.1'),('R530.2','U5.11')],
 'U5.3':[('U5.30','L501.1'),('L501.2','U5.3')],
 'U2.F1':[('U4.53','L405.1'),('L405.2','U2.F1')],
 'U4.4':[('U17.1','L1301.1'),('L1301.2','U4.4')],
 'U1.1D6':[('U4.25','L403.1'),('L403.2','U1.1D6')],
 'U1.1E12':[('U4.9','L402.1'),('L402.2','U1.1E12')],
 'U1.1F14':[('U4.53','L405.1'),('L405.2','R8006.1'),('R8006.2','U1.1F14')],
 'U1.1G10':[('U4.12','L401.1'),('L401.2','U1.1G10')],
 'U1.1G3':[('U4.65','L404.1'),('L404.2','U1.1G3')],
 'U1.1G8':[('U10.D3','L1001.1'),('L1001.2','U1.1G8')],
 'U1.1L14':[('U4.21','R1601.1'),('R1601.2','U1.1L14')],
 'U1.1M15':[('U4.3','R1602.1'),('R1602.2','U1.1M15')],
 'U24.9':[('J1.A4','U24.9')],
 'U25.23':[('U25.21','L2001.1'),('L2001.2','U25.23')],
 'U25.9':[('U26.1','L2201.1'),('L2201.2','FB2001.1'),('FB2001.2','U25.9')],
 'USB_SHIELD':[('J1.SH',)],
}
UPSTREAM=[
 ('U24.4','U15.3'),('U15.5','U26.13'),('U15.5','U26.10'),
 ('U15.5','U17.10'),('U15.5','U10.D1'),('U26.4','U17.13'),
 ('U26.4','R2201.1'),('R2201.2','U26.14'),('U4.31','R1002.1'),
 ('R1002.2','U10.A2'),('U1.AF23','U10.A1'),('U1.AF23','U4.49'),
 ('R410.1','U4.4'),('R410.2','U4.61'),('U4.52','C412.1'),
 ('U4.67','U1.1P12'),('U4.26','L403.2'),('U4.59','L405.2'),
 ('U4.24','L1301.2'),('U4.22','L1301.2'),('U4.10','L1301.2'),
 ('U4.11','L1301.2'),('U4.57','L1301.2'),('U4.54','L1301.2'),
 ('U4.30','L1301.2'),('U2.F1','U2.F12'),('U2.F1','U2.G4'),
 ('U2.F1','U2.T4'),('U2.F1','U2.U1'),('U8001.C6','U1.1F14'),
 ('U8001.K5','R8003.2'),('U5.12','R515.2'),('U25.12','U1.1J14'),
 ('U11.5','U12.5'),('U12.1','U19.2'),('U14.4','U19.1'),
 ('U19.4','U15.2'),('U6.25','U14.1'),('U6.26','U14.2'),
 ('U4.55','R530.1'),('R530.2','R527.2'),('U4.25','L403.1'),
 ('L403.2','R431.1'),('R431.2','U4.27'),('U17.1','L1301.1'),
 ('U4.66','L1301.2'),('U4.11','L1301.2'),('U4.10','L1301.2'),
 ('R8007.2','U8001.F5'),('R8007.2','U8001.J10'),('R8007.2','U8001.K9'),
 ('J1.A9','U24.9'),('J1.B4','U24.9'),('J1.B9','U24.9'),
]


def read_nodes(xml):
    root=ET.parse(xml)
    nodes={}
    for net in root.findall('./nets/net'):
        for node in net:
            key=node.get('ref')+'.'+node.get('pin')
            assert key not in nodes
            nodes[key]={'net':net.get('name'),'function':node.get('pinfunction',''),
                        'pin_type':node.get('pintype')}
    return nodes


def read_erc(report):
    result=[]
    for sheet in report['sheets']:
        for row in sheet['violations']:
            result.append((row['type'],row['severity'],sheet['path'],
                         tuple((p['pos']['x'],p['pos']['y']) for p in row['items'])))
    return sorted(result)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('netlist',type=Path)
    parser.add_argument('erc',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    assert hashlib.sha256(PCB.read_bytes()).hexdigest()==SHA
    nodes=read_nodes(args.netlist)
    source=json.loads(APPROVED.read_text())
    legacy=sorted((r['type'],r['severity'],r['sheet'],
                   tuple((p['position_mm']['x'],p['position_mm']['y']) for p in r['items']))
                  for r in source['erc_violations'])
    assert read_erc(json.loads(args.erc.read_text()))==legacy
    markers={p['ref']+'.'+p['pin']:p['net'] for row in source['erc_violations'] for p in row['items']
             if 'ref' in p}
    assert set(PATHS)==set(markers)|{'USB_SHIELD'}
    board=p.LoadBoard(str(PCB))
    board.BuildConnectivity()
    native={}
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            native.setdefault(fp.GetReference()+'.'+pad.GetNumber(),[]).append(pad)
    con=board.GetConnectivity()
    def probe(pair):
        a,b=(pair if len(pair)==2 else (pair[0],pair[0]))
        assert nodes[a]['net']==nodes[b]['net'],pair
        left,right=native.get(a,[]),native.get(b,[])
        net=nodes[pair[0]]['net']
        assert all(pad.GetNetname()==net for pad in left+right)
        instances=[]
        for start in left:
            group={i.m_Uuid.AsString() for i in con.GetConnectedItems(start)}
            group.add(start.m_Uuid.AsString())
            instances.append(sorted(i.m_Uuid.AsString() for i in right if i.m_Uuid.AsString() in group))
        return {"pins":[a,b],"net":nodes[a]['net'],"schematic_types":[nodes[a]['pin_type'],nodes[b]['pin_type']],
                "physical_pads":[len(left),len(right)],"connected_physical_pairs":sum(map(len,instances)),
                "all_same_net_connected":all(instances) and all(len(i)==len(right) for i in instances)
                                         if left and right else None}
    siblings={}
    for marker,net in markers.items():
        anchor=PATHS[marker][-1][0]
        if marker=='DS1.8':
            continue
        ref=marker.split('.')[0]+'.'
        siblings[marker]={
            terminal:probe((anchor,terminal))['all_same_net_connected']
            for terminal,info in nodes.items() if terminal.startswith(ref)
            and info['net']==net and info['pin_type']=='power_in'}
    output={'pcb_sha256':SHA,'erc_marker_count':len(legacy),
            'markers':{r:{'net':markers.get(r,r),'segments':[probe(pair) for pair in path]}
                       for r,path in PATHS.items()},
            'upstream':[probe(pair) for pair in UPSTREAM],
            'same_device_supply_pins_from_local_source_node':siblings,
            'usb_shield_nodes':sorted(k for k,v in nodes.items() if v['net']=='USB_SHIELD')}
    assert output['usb_shield_nodes']==['J1.SH']
    args.output.write_text(json.dumps(output,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    main()
