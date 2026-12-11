"""Measure the changed tracks, lands and drills, then validate the selector copy."""
import re
from math import dist
import copper_plot as plot
from measure_return import *

def export(folder):
    for kind,flags,dest in [
        ('gerbers',['--no-protel-ext','--layers','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu'],'gerber'),
        ('drill',['--excellon-separate-th'],'drill')
    ]:
        subprocess.run(['kicad-cli','pcb','export',kind,*flags,'-o',str(folder/dest)+'/',str(folder/NAME)],check=True)

def holes(folder):
    result=Counter()
    for kind in ('PTH','NPTH'):
        lines=(folder/'drill'/f'phy-joint-{kind}.drl').read_text().splitlines()
        assert 'METRIC' in lines
        tools=dict(line.split('C') for line in lines if re.fullmatch(r'T\d+C[.\d]+',line))
        for line in lines:
            if line in tools:
                radius=float(tools[line])/2
            elif line.startswith('X'):
                ends=[(float(x),float(y)) for x,y in re.findall(r'X([-0-9.]+)Y([-0-9.]+)',line)]
                assert len(ends)==(2 if 'G85' in line else 1)
                result[ends[0],ends[-1],radius,kind]+=1
    return result

def metrology(before,path,board,segments=None,barrel_changes=None, *, barrel_uuids=False):
    if segments is None:
        segments=[(new_id(n,l,i),n,l,width,a,z)
                  for n,l,width,_,points in routes
                  for i,(a,z) in enumerate(zip(points,points[1:]))]
    if barrel_changes is None:
        barrel_changes=[(u,at,to,n) for (u,at,to),n in zip(vias,['USB_CC2','GND'])]
    for side in (before.parent,path.parent):
        export(side)
    drill=holes(path.parent)
    old=holes(before.parent)
    def hit(site):return ((site[0],-site[1]),(site[0],-site[1]),.1,'PTH')
    assert drill-old==Counter(hit(to) for _,at,to,_ in barrel_changes if to!=at)
    assert old-drill==Counter(hit(at) for _,at,to,_ in barrel_changes if at is not None and at!=to)
    layers={l:plot.parse(path.parent/'gerber'/f'phy-joint-{l}_Cu.gbr') for l in ['F','In1','In2','In3','In4','B']}
    tracks=[]
    for track_uuid,n,l,width,a,z in segments:
        arts=layers[l.split('.')[0]]
        aa,zz=(a[0],-a[1]),(z[0],-z[1])
        assert any(f.kind=='track' and f.net==n and set(f.vertices)=={aa,zz} and f.radius==width/2 for f in arts)
        gap=plot.nearest(arts,n,a,z,width/2)
        assert gap['gap_um']>=199.999
        tracks.append(dict(uuid=track_uuid,net=n,layer=l,start=a,end=z,width_mm=width,length_mm=dist(a,z),foreign_copper=gap))
    barrel={}
    via_by_id={uid(t):t for t in board.GetTracks() if isinstance(t,pcb.PCB_VIA)}
    for u,at,site,n in barrel_changes:
        g=(site[0],-site[1])
        measures={}
        for l,art in layers.items():
            flash,=[f for f in art if f.kind=='ViaPad' and f.net==n and f.vertices==[g]]
            radius=via_by_id[u].GetWidth(pcb.F_Cu)/2e6
            assert flash.radius==radius
            foreign=[f for f in art if f.net!=n]
            copper=min(plot.distance(g,g,f)-radius for f in foreign)
            land=min(plot.distance(g,g,f)-.100 for f in foreign if f.kind!='track')
            hole=min(plot.distance(a,z,flash)-r for a,z,r,kind in drill if (a,z)!=(g,g))
            if n!='GND' and l in ('In1','In4'):
                fill=reference(board,board.GetLayerID(l+'.Cu'))
                assert not fill.Contains(point(site))
                plane_gap=min(plot.point_segment(site,(a[0]/1e6,a[1]/1e6),(z[0]/1e6,z[1]/1e6))
                           for a,z in edges(board,board.GetLayerID(l+'.Cu')))
                copper=min(copper,plane_gap-radius)
            assert copper>=.199999 and land>=.249999 and hole>=.249999,(n,l,copper,land,hole)
            measures[l]=dict(foreign_copper_um=1000*copper,drill_to_foreign_land_um=1000*land,other_drill_to_land_um=1000*hole)
        barrel[u if barrel_uuids else n]=dict(uuid=u,old_xy=at,new_xy=site,diameter_mm=2*radius,drill_mm=.2,layers=measures)
    return dict(barrels=barrel,tracks=tracks,dp_length_mm=sum(t['length_mm'] for t in tracks if t['net']=='USB_DP'))

def main():
    before=W/'combined'/NAME
    path=build()
    a,b=load(before),load(path)
    joins=[('J1.B6','J1.A6')]
    parent=islands(a)
    assert islands(b)==with_joins(parent,a,joins)
    rec,after=[records(p.read_text()) for p in (before,path)]
    delta={k for k in rec.keys()|after.keys() if rec.get(k)!=after.get(k)}
    expected={u for u,_,_ in vias}
    for n,l,_,remove,points in routes:
        expected.update(remove)
        expected.update(new_id(n,l,i) for i in range(len(points)-1))
    assert delta==expected
    baseline=read(before.with_suffix('.drc.json'))
    signatures=Counter(map(signature,baseline['violations']))
    result=check_joins(drc(path),signatures,282)
    result['references']=measure(a,b)
    result['geometry']=metrology(before,path,b)
    assert result['geometry']['dp_length_mm']<=1.755
    prev=read(P/'layout-c1612-r1503.json')['verified_pairs']
    inherited=read(W/'combined.json')['joins']
    fresh=project('selector')
    write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,path,S/NAME,fresh)
    check_connectivity(load(fresh),prev+inherited+joins)
    result['selector']=dict(**check_joins(drc(fresh),signatures,282),previous=len(prev),private_pairs=len(inherited)+1,selector_pairs=4,sha256=sha(fresh))
    for ext in ('.kicad_dru','.kicad_pro'):
        assert sha(path.with_suffix(ext))==sha(before.with_suffix(ext))==sha(fresh.with_suffix(ext))
    result.update(native_layout_pairs=native_pairs(b,prev),native_private_pairs=native_pairs(b,inherited+joins),parent_sha256=sha(before),pcb_sha256=sha(path),groups_before=len(parent),
                  groups_after=len(islands(b)), joins=joins,changed_objects={k:{'before':rec.get(k),'after':after.get(k)} for k in sorted(delta)})
    (W/'b6.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')

if __name__=='__main__':
    main()
