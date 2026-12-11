"""Measure routed copper, reference planes and Excellon geometry from A and B."""
from collections import Counter
import re
import shutil
import pcbnew as pcb

import artwork
import copper_plot as plot
import trial
from a6 import BOX, CC, DP, CC_PATH, DP_PATH, FINAL, INPUT, JOIN, RELAY, ROOT, SITES
from audit import plane_screen
from audit_u7 import normalized, pad
from coupon import NAME, key, point, xy
from measure import plane
from package import archive
from planes import shape
from run import cli, drc, export, load, records
from verify_tx2 import drill_shapes, hole_gap

def isolated_antipads():
    folder=ROOT/'calibration'
    folder.mkdir(exist_ok=True)
    for f in trial.FILES:
        shutil.copyfile(FINAL/f,folder/f)
    raw=(FINAL/NAME).read_text()
    objects=records(raw)
    header=raw[:raw.index('\n\t(footprint ')]
    outline=re.findall(r'^\t\(gr_line\n.*?^\t\)\n',raw,re.M|re.S)
    zones=[z.split('\n\t\t(filled_polygon')[0]+'\n\t)\n'
           for z in re.findall(r'^\t\(zone\n.*?^\t\)\n',raw,re.M|re.S) if '(net "GND")' in z]
    anchor=[f for f in objects.values() if f.startswith('\t(footprint ') and '(property "Reference" "U4"' in f]
    assert len(outline)==4 and len(zones)==2 and len(anchor)==1
    vias=[objects[u] for u,v in JOIN.items() if v['layer']=='PTH']
    vias.append(objects['4b352c41-58d4-4276-a34f-6cade39070fc'])
    (folder/NAME).write_text(header+'\n'+''.join(outline+anchor+vias+zones)+')\n')
    drc(folder)
    cli('pcb','export','gerbers','--no-protel-ext','--layers','In1.Cu,In4.Cu',
        '-o',str(folder/'gerber')+'/',folder/NAME)
    return folder

def coverage(b,folder,net,sites):
    name='In1' if net==DP else 'In4'
    fill=plane(folder,name)
    swept=pcb.SHAPE_POLY_SET()
    tracks=trial.objects(b)
    for u,v in {**JOIN,**RELAY}.items():
        if v['net']==net and v['layer']!='PTH':
            swept.BooleanAdd(shape(tracks[u]))
    swept.BooleanSubtract(fill)
    total=swept.Area()/1e6
    isolated=plane(ROOT/'calibration',name)
    for s in sites:
        ring=trial.containing_hole(isolated,s)
        radii=[(ring.CPoint(i)-point(*s)).EuclideanNorm()/1e6 for i in range(ring.PointCount())]
        assert min(radii)>=.4249 and max(radii)<.431
        own=pcb.SHAPE_POLY_SET()
        own.AddOutline(ring)
        swept.BooleanSubtract(own)
    return dict(reference=name,total_uncovered_um2=total,outside_terminal_antipads_um2=swept.Area()/1e6)

def measure():
    art={}
    for folder in (INPUT,FINAL):
        export(folder)
        artwork.verify_strokes(load(folder),folder)
        for sub,ext,count in [('gerber','gbr',6),('drill','drl',2)]:
            files=sorted((folder/sub).glob('*.'+ext))
            assert len(files)==count
            for f in files:
                art[f'{folder.name}/{sub}/{f.name}']=normalized(f.read_bytes())
    archive(ROOT/'artwork.zip',art)
    holes=drill_shapes(FINAL)
    a,z=Counter(drill_shapes(INPUT)),Counter(holes)
    expected=Counter(((x,-y),(x,-y),.1,'PTH') for x,y in SITES)
    assert not a-z and z-a==expected
    assert art['input/drill/phy-joint-NPTH.drl']==art['combined/drill/phy-joint-NPTH.drl']
    via_metrics={str(s):trial.margins(FINAL,DP,s,.45) for s in SITES}
    board=load(FINAL)
    tracks=trial.objects(board)
    layers={l:plot.parse(FINAL/'gerber'/f'phy-joint-{l}_Cu.gbr') for l in ('B','F','In2','In1','In3','In4')}
    B=layers['B']
    def land(net,s):
        v,=[p for p in B if p.net==net and p.kind=='ViaPad' and p.vertices==[(s[0],-s[1])]]
        return v
    def cc_distance(p):
        return min(plot.distance((a[0],-a[1]),(z[0],-z[1]),p)-.1 for a,z in zip(CC_PATH,CC_PATH[1:]))
    critical=[round(cc_distance(p)*1000,6) for p in (land(DP,SITES[0]),land('VBUS_RAW',(9,18.5)))]
    fixed={name:plane_screen(board,FINAL,INPUT,name,l,JOIN.keys()|RELAY.keys(),[]) for name,l in (('In1',pcb.In1_Cu),('In4',pcb.In4_Cu))}
    isolated_antipads()
    reference={DP:coverage(board,FINAL,DP,SITES),CC:coverage(board,FINAL,CC,[CC_PATH[0]])}
    detail={}
    dp_length=0
    for u,v in {**JOIN,**RELAY}.items():
        if v['layer']=='PTH': continue
        t=tracks[u]
        assert t.GetWidth()==200000 and t.GetNetname()==v['net'] and t.GetLayerName()==v['layer']
        a,z=v['start'],v['end']
        assert [xy(t.GetStart()),xy(t.GetEnd())]==[list(a),list(z)]
        gap=plot.nearest(layers[v['layer'].split('.')[0]],v['net'],a,z,.1)
        if v['net']==DP: dp_length+=t.GetLength()/1e6
        detail[u]=dict(net=v['net'],layer=v['layer'],length_mm=t.GetLength()/1e6,nearest=gap)
    drill_to_land={}
    for s in SITES:
        p=land(DP,s)
        drill_to_land[str(s)]=hole_gap(p,holes,{(x,-y) for x,y in SITES})
    cu=min([v['land_copper_um'] for v in via_metrics.values()]+[v['nearest']['gap_um'] for v in detail.values()])
    hole=min([v['hole_land_um'] for v in via_metrics.values()]+[v['gap_um'] for v in drill_to_land.values()])
    # Probe the remaining local pad groups on B without committing extra copper.
    # These straight 0.200 mm sweeps also identify interference with fixed nets.
    probes={}
    for net,start,end in [(DP,'J1.B6','J1.A6'),('USB_DM','J1.A7','U9.2'),
                          ('USB_TX1_P','J1.A2','U7.1'),('USB_TX1_N','J1.A3','U7.2'),
                          ('USB_TX1_P','U7.1','C601.2'),('USB_TX1_N','U7.2','C602.2')]:
        p,q=[xy(pad(board,k).GetPosition()) for k in (start,end)]
        probes[start+'-'+end]=plot.nearest(layers['F'],net,p,q,.1)
    straight=plot.nearest(layers['In2'],DP,*SITES,.1)
    # J1 keepout is a rectangle on F.Cu. Compare its complete extent to all edited shapes.
    keepout,=[z for z in board.FindFootprintByReference('J1').Zones() if z.GetIsRuleArea()]
    poly=keepout.Outline()
    right=poly.BBox().GetRight()/1e6
    assert key(keepout)=='8d7af7aa-0eed-440e-8f83-52f34269749a' and right==5.63
    left=min(tracks[u].GetBoundingBox().GetLeft()/1e6 for u in RELAY.keys()|JOIN.keys())
    assert left>right
    tests=dict(critical=critical[0]>=230 and critical[1]>=215,clearance=cu>=200,
               hole_land=hole>=250,length=dp_length<=8.55,
               reference=all(v['outside_terminal_antipads_um2']==0 for v in reference.values()),
               fixed_reference=not any(v['loss_under_fixed_um2'] for v in fixed.values()))
    return dict(local_FCu_probes=probes,direct_In2_chord=straight,J1_keepout_x_gap_lower_bound_mm=left-right,criteria=tests,passes=all(tests.values()),dp_axis_mm=dp_length,
                critical_A6_CC2_and_CC2_VBUS_um=critical,via_margins=via_metrics,
                tracks=detail,min_copper_um=cu,min_hole_to_land_um=hole,existing_drill_to_new_land=drill_to_land,
                references=reference,fixed_reference=fixed,PTH_added=SITES,NPTH_identical=True)

if __name__=='__main__':
    from run import write
    write(ROOT/'geometry.json',measure())
