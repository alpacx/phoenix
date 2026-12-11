"""Screen additional straight F.Cu launches on the exported final artwork."""
import json
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile

KIT=Path(__file__).resolve().parent
sys.path.insert(0,str(KIT.parent/'tx1-ritorno-comune'))
import copper_plot as plot

def main(folder):
    with ZipFile(folder/'evidence.zip') as h:
        inventory=json.loads(h.read('combined/usb.json'))
    window=(8.54,15.56,12.16,18.67)
    with tempfile.TemporaryDirectory() as work, ZipFile(folder/'artwork.zip') as h:
        p=Path(work)/'phy-joint-F_Cu.gbr'
        p.write_bytes(h.read('combined/gerber/'+p.name))
        front=plot.parse(p)
    # Other copper layers and the drill files are byte-identical between A and B.
    # Remeasure the one changed layer for both D+ holes and their lands.
    via_gaps={}
    for site in ((8.97,-19.68),(8.65,-16.05)):
        via,=[p for p in front if p.kind=='ViaPad' and p.net=='USB_DP' and p.vertices==[site]]
        assert via.radius==.225
        other=[p for p in front if p.net!='USB_DP']
        hole_gap=min(plot.distance(site,site,p)-.1 for p in other if p.kind!='track')
        copper_gap=min(plot.distance(site,site,p)-via.radius for p in other)
        via_gaps[str(site)]=dict(F_Cu_hole_to_foreign_land_um=round(1000*hole_gap,6),
                                 F_Cu_land_to_foreign_copper_um=round(1000*copper_gap,6))
        assert hole_gap>=.250 and copper_gap>=.200-1e-9
    probes={}
    for net,start,end in [('USB_DP','J1.B6','J1.A6'),('USB_DM','J1.A7','U9.2'),
                          ('USB_TX1_P','U7.1','C601.2'),('USB_TX1_N','U7.2','C602.2'),
                          ('USB_TX2_P','U8.1','C603.2'),('USB_TX2_N','U8.2','C604.2')]:
        pads={p['pin']:p for row in inventory[net] for p in row['pads']}
        a,b=[pads[pin]['xy_mm'] for pin in (start,end)]
        probes[start+'-'+end]=dict(net=net,endpoints=[pads[start],pads[end]],
            F_Cu_projection=plot.nearest(front,net,a,b,.1),
            both_centres_inside=all(window[0]<=x<=window[2] and window[1]<=y<=window[3] for x,y in (a,b)))
    # An opening can only be closed in this window if both pad groups have accessible copper.
    opened={n:[dict(pads=[p['pin'] for p in row['pads']],objects_in_window=row['window_objects'])
               for row in rows] for n,rows in inventory.items() if len(rows)>1}
    accessible={n:sum(bool(g['objects_in_window']) for g in groups) for n,groups in opened.items()}
    assert len(inventory)==45 and len(opened)==23 and max(accessible.values())==1
    assert sum(len(groups)-1 for groups in opened.values())==33
    result=dict(final_Dplus_vias=via_gaps,window_mm=window,open_groups=opened,groups_reaching_window=accessible,
                candidate_front_projections_0200_mm=probes,closed_nets=sorted(set(inventory)-set(opened)))
    (folder/'remaining.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')

if __name__=='__main__':
    main(Path(sys.argv[1]))
