"""Measure reference loss from the plotted GND regions against full-width tracks."""
from collections import Counter
import re

import pcbnew as pcb

import cam
import cc_artwork
import export_geometry as gerber
from coupon import NAME, key, new_id
from planes import REF, shape, terminal

def plotted_ground(path):
    data=path.read_text()
    assert '%FSLAX46Y46*%' in data and '%MOMM*%' in data and '%LPD*%' in data
    assert not re.search(r'^%LPC|^G0[23]|^%L[MRS]|^%SR',data,re.M)
    outlines=re.findall(r'%TO.N,GND\*%\s*G36\*(.*?)G37\*',data,re.S)
    # KiCad plots a fractured zone with paired seams around its holes.
    assert len(outlines)==data.count('G36*')==1
    vertices=[]
    for line in outlines[0].strip().splitlines():
        if line=='G01*':
            continue
        x,y,op=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([12])\*',line).groups()
        assert (op=='2')==(not vertices)
        vertices.append((int(x),-int(y)))
    assert vertices[0]==vertices[-1]
    # Remove only exactly coincident outward/return seams. Avoid simplifying
    # a zone with a generic unfracture operation at the 1 nm plotting grid.
    edges=Counter()
    for a,b in zip(vertices,vertices[1:]):
        if a!=b:
            edges[tuple(sorted((a,b)))]+=1 if a<b else -1
    successors={}
    for (a,b),direction in edges.items():
        if not direction:
            continue
        assert abs(direction)==1
        if direction<0:
            a,b=b,a
        assert a not in successors
        successors[a]=b
    rings=[]
    while successors:
        origin=next(iter(successors))
        at=origin
        ring=pcb.SHAPE_LINE_CHAIN()
        twice_area=0
        while True:
            ring.Append(*at)
            nxt=successors.pop(at)
            twice_area+=at[0]*nxt[1]-nxt[0]*at[1]
            at=nxt
            if at==origin:
                break
        ring.SetClosed(True)
        rings.append((twice_area,ring))
    rings.sort(key=lambda pair:abs(pair[0]),reverse=True)
    outer,outline=rings[0]
    poly=pcb.SHAPE_POLY_SET()
    poly.AddOutline(outline)
    for area,hole in rings[1:]:
        assert outer*area<0
        poly.AddHole(hole)
    exact_area=abs(sum(a for a,r in rings))/2
    assert abs(poly.Area()-exact_area)<100
    return poly

def strokes(path):
    apertures={}
    aperture=None
    region=False
    out=Counter()
    for line in path.read_text().splitlines():
        if line.startswith('%ADD'):
            ident,shape,args=re.fullmatch(r'%ADD(\d+)(\w+),([^*]+)\*%',line).groups()
            apertures[int(ident)] = (int(round(float(args)*1e6)) if shape=='C' else None)
        elif line.startswith('%TO.N,'):
            net=line[6:-2]
        elif re.fullmatch(r'D\d+\*',line):
            aperture=apertures[int(line[1:-1])]
        elif line in ('G36*','G37*'):
            region=line=='G36*'
        elif not region and line.startswith('X'):
            x,y,op=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*',line).groups()
            at=(int(x),-int(y))
            if op=='1':
                out[(net,aperture,tuple(sorted([prev,at])))]+=1
            prev=at
    return out

def verify_strokes(board,folder):
    for layer in gerber.LAYERS:
        tracks=Counter((t.GetNetname(), t.GetWidth(), tuple(sorted((tuple(t.GetStart()),tuple(t.GetEnd())))))
                       for t in board.GetTracks() if not isinstance(t,pcb.PCB_VIA) and t.GetLayerName()==layer+'.Cu')
        assert tracks==strokes(folder/'gerber'/f'phy-joint-{layer}_Cu.gbr')

def reference(input_dir,trial,site):
    previous=pcb.LoadBoard(str(input_dir/NAME))
    board=pcb.LoadBoard(str(trial/NAME))
    verify_strokes(previous,input_dir)
    verify_strokes(board,trial)
    # Tracks routed on one reference layer can only overlap GND on the other.
    references={**REF, pcb.In1_Cu:pcb.In4_Cu, pcb.In4_Cu:pcb.In1_Cu}
    new_track=next(t for t in board.GetTracks() if key(t)==new_id('16-0'))
    result={}
    for layer,name in ((pcb.In1_Cu,'In1'),(pcb.In4_Cu,'In4')):
        paths=[d/'gerber'/f'phy-joint-{name}_Cu.gbr' for d in (input_dir,trial)]
        before,after=map(plotted_ground,paths)
        lost=pcb.SHAPE_POLY_SET(before)
        lost.BooleanSubtract(after)
        hits=[]
        cc=[]
        count=0
        for trace in previous.GetTracks():
            if isinstance(trace,pcb.PCB_VIA) or references[trace.GetLayer()]!=layer:
                continue
            count+=1
            area=0
            if lost.OutlineCount() and trace.GetBoundingBox().Intersects(lost.BBox()):
                intersection=shape(trace)
                intersection.BooleanIntersection(lost)
                area=intersection.Area()/1e6
            if area:
                hits.append(dict(uuid=key(trace),net=trace.GetNetname(),layer=trace.GetLayerName(),loss_um2=area))
            if trace.GetNetname()=='CC_OUT1_N':
                cc.append(dict(uuid=key(trace),layer=trace.GetLayerName(),loss_um2=area))
        # Rational-area witness on the straight section of the historic CC tracks.
        witness=cc_artwork.area(*(cc_artwork.edges(p) for p in paths))
        row=dict(fixed_tracks_checked=count, fixed_losses=sorted(hits,key=lambda r:r['uuid']),
                 cc_out1=sorted(cc,key=lambda r:r['uuid']), cc_strip_exact_loss_um2=str(witness))
        if layer==pcb.In1_Cu:
            projected=shape(new_track)
            projected.BooleanSubtract(after)
            hole,radius=terminal(after,site)
            projected.BooleanSubtract(hole)
            row.update(new_N_uncovered_outside_antipad_um2=projected.Area()/1e6, antipad_max_radius_mm=radius)
        result[name]=row
    return result

def audit(input_dir,trial,site):
    cam_data={}
    for net,pos in [('MUX_TX1_N',site),('MUX_TX1_P',(18.45,18.1))]:
        gerber.POINT=(pos[0],-pos[1])
        gerber.RAIL=net
        layers={layer:cam.measure_layer(trial/'gerber'/f'phy-joint-{layer}_Cu.gbr') for layer in gerber.LAYERS}
        copper=min(row['foreign_min']['land_to_copper_um'] for row in layers.values())
        land=min(row['by_feature'][kind]['hole_to_copper_um'] for row in layers.values()
                 for kind in ('component_pad','via_land') if kind in row['by_feature'])
        cam_data[net]=dict(layers=layers,min_land_to_foreign_copper_um=copper,min_hole_to_foreign_land_um=land)
    hit=f'X{site[0]}Y{-site[1]}'
    plated=gerber.commands(trial/'drill','PTH')
    assert plated.count(hit)==1
    tool=next(s for s in reversed(plated[:plated.index(hit)]) if re.fullmatch(r'T\d+',s))
    assert 'METRIC' in plated and tool+'C0.200' in plated
    plated.remove(hit)
    assert plated==gerber.commands(input_dir/'drill','PTH')
    assert gerber.commands(trial/'drill','NPTH')==gerber.commands(input_dir/'drill','NPTH')
    planes=reference(input_dir,trial,site)
    passed=all(not r['fixed_losses'] and r['cc_strip_exact_loss_um2']=='0' for r in planes.values())
    passed &= planes['In1']['new_N_uncovered_outside_antipad_um2']==0
    passed &= all(r['min_land_to_foreign_copper_um']>=200 and r['min_hole_to_foreign_land_um']>=250 for r in cam_data.values())
    return dict(planes=planes,cam=cam_data,only_added_drill=hit,passes=passed)
