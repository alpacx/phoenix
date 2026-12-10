"""Read-only checks on Gerber return lands, J1 service space and remaining islands."""
import json
from pathlib import Path
import sys
import zipfile

root=Path(sys.argv[1])
sys.path.insert(0,str(root))
import copper_plot as plot

summary=json.loads((root/'summary.json').read_text())
evidence=zipfile.ZipFile(root/'evidence.zip')
result={}
for stage in ('combined','p','n'):
    folder=root/stage
    rows={}
    for layer in ('F','In1','In2','In3','In4','B'):
        copper=plot.parse(folder/'gerber'/f'phy-joint-{layer}_Cu.gbr')
        rows[layer]={}
        for pin,site in [('U8.3',(11.2,24.8)),('U8.8',(11.27,27.14))]:
            land,=[o for o in copper if o.kind=='ViaPad' and o.vertices==[(site[0],-site[1])]]
            assert land.net=='GND' and land.radius==.225
            g=plot.nearest(copper,'GND',site,site,land.radius)
            assert g['gap_um']>=200
            rows[layer][pin]=g
    # Conservative common right boundary for the four J1 bottom tools,
    # including radial misalignment. Includes the shifted circular trial.
    right=max(7.13+2.90/2+.25,7.13+3.440/2+.25,7.13+2.00/2+.35,1.77+4.040/2+.25)
    clear={ref:round(c['bounds_mm'][0][0]-right,6) for ref,c in summary[stage]['cam']['courtyards'].items()}
    assert min(clear.values())>0
    result[stage]=dict(return_land_clearance_um=rows,J1_tool_right_bound_mm=right,
                       moved_bodies_east_clearance_mm=clear)
islands=json.loads(evidence.read('combined/usb-islands.json'))
local={n:[g for g in groups if g['window_objects']] for n,groups in islands.items()}
assert {n for n,rows in local.items() if len(rows)>1}=={'USB_RX2_P'}
objects=json.loads(evidence.read('inverse/before.json'))['objects']
for row in local['USB_RX2_P']:
    assert len(row['window_objects'])==1
    obj=objects[row['window_objects'][0]]
    assert obj['copper_layers']=={'U8.4':['B.Cu'],'J1.A11':['F.Cu']}[obj['pad']]
result['residual_groups']={n:dict(open=len(rows)-1,accessible_pads=[[p['pin'] for p in g['pads']] for g in local[n]]) for n,rows in islands.items()}
(root/'interfaces.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
