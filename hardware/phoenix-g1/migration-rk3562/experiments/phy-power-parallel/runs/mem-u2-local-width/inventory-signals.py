from pathlib import Path
from collections import Counter
import sys,json,re
import pcbnew as p
run=Path(sys.argv[1])
b=p.LoadBoard(str(run/'phy-joint.kicad_pcb')); b.BuildConnectivity(); c=b.GetConnectivity()
mm=lambda point: [p.ToMM(x) for x in point]
fp=lambda ref:b.FindFootprintByReference(ref)
pad_key=lambda pad:f'{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}'
uid=lambda o:o.m_Uuid.AsString()
layer=p.F_Cu
track_map={uid(t):t for t in b.GetTracks()}
markers={row['items'][0]['uuid'] for row in json.loads((run/'drc.json').read_text())['violations'] if row['type']=='via_dangling'}
rows=[]
for pad in sorted(fp('U2').Pads(), key=lambda pad:pad.GetNetname()):
 net=pad.GetNetname()
 match=re.fullmatch(r'LPDDR4_(DQ\d+|DM\d+|DQS\d+[NP]|CLK[NP]|A\d+|CS0N|CKE0)_([AB])',net)
 if not match:continue
 signal,channel=match.groups()
 if signal.startswith("DQS"): group="byte-"+signal[3]
 elif signal.startswith("DQ"): group=f"byte-{int(signal[2:])//8}"
 elif signal.startswith("DM"): group="byte-"+signal[2:]
 else: group="clock" if signal.startswith("CLK") else "command"
 u1=[q for q in fp('U1').Pads() if q.GetNetname()==net]
 assert len(u1)==1
 u1=u1[0]
 all_items=lambda start:{uid(o):track_map.get(uid(o),o) for o in c.GetConnectedItems(start)}
 local=all_items(pad); remote=all_items(u1)
 connected=uid(u1) in local
 def vias(objects):
  return sorted([dict(uuid=k,xy_mm=mm(o.GetPosition()),drc_via_dangling=k in markers)
                 for k,o in objects.items() if isinstance(o,p.PCB_VIA)],key=lambda d:d['xy_mm'])
 local_vias=vias(local)
 remote_vias=vias(remote)
 if not connected:
  assert len(local_vias)==1 and local_vias[0]['drc_via_dangling'],(net,local_vias)
  assert all(isinstance(o,(p.PCB_TRACK,p.PCB_VIA,p.PAD)) for o in local.values())
 def xmin(objects):
  return min(p.ToMM(o.GetBoundingBox().GetX()) for o in objects.values())
 rows.append(dict(remote_group_min_x_mm=xmin(remote),net=net,group=group+'-'+channel,pad_u2=pad_key(pad),pad_u2_xy_mm=mm(pad.GetPosition()),
                  pad_u1=pad_key(u1),pad_u1_xy_mm=mm(u1.GetPosition()),
                  connected=connected,u2_group_vias=local_vias,u1_group_vias=remote_vias,
                  u2_group_tracks=[dict(layer=o.GetLayerName(), a_mm=mm(o.GetStart()),b_mm=mm(o.GetEnd()),width_mm=p.ToMM(o.GetWidth()))
                                   for o in local.values() if isinstance(o,p.PCB_TRACK) and not isinstance(o,p.PCB_VIA)]))
out=dict(window_mm=[25.2,1.25,34.8,16.25], open_nets_by_group=dict(Counter(r['group'] for r in rows if not r['connected'])), rows=rows)
assert len(rows)==64
assert all(r['pad_u1_xy_mm'][0]>34.8 for r in rows)
assert sum(out['open_nets_by_group'].values())==63
Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n')
print(out['open_nets_by_group'])
print('U1 pad min x', min(r['pad_u1_xy_mm'][0] for r in rows)); print('U1 open group min x', min(r['remote_group_min_x_mm'] for r in rows if not r['connected']))
