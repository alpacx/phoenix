"""Read-only screening of other CC2 placements with fixed lands, joints and D+ artwork."""
import json
import math
import sys
from collections import Counter
from pathlib import Path
from zipfile import Path as ArchivePath, ZipFile

KIT=Path(__file__).resolve().parent
sys.path[:0]=[str(KIT.parent/'tx1-ritorno-comune'),str(KIT.parent/'c1663')]
import copper_plot as plot
import cc_artwork as bands

# Coordinates here follow the Gerber Y axis.
ORIGIN=(7.05,-20.55)
JOINTS={'F':(6.85,-20.75),'B':(7.2,-20.55)}
FIXED={'F':((6.25,-20.75),JOINTS['F']),'B':(JOINTS['B'],(8.63,-19.12))}
START,END=(6.39,-20.25),(7.94,-19.5)

def throat(front):
    b7,=[p for p in front if p.kind=='SMDPad' and p.net=='USB_DM' and plot.distance((6.24,-19.75),(6.24,-19.75),p)<=0]
    via,=[p for p in front if p.net=='USB_CC2' and p.kind=='ViaPad' and p.vertices==[ORIGIN]]
    corner=min(b7.vertices,key=lambda p:math.dist(p,ORIGIN))
    d=math.dist(corner,ORIGIN)
    assert b7.radius==0 and via.radius==.225
    axis=[(b-a)/d for a,b in zip(corner,ORIGIN)]
    assert plot.cross(corner,ORIGIN,START)*plot.cross(corner,ORIGIN,END)<0
    # The centre line must cross this infinite separator. Both clearance disks
    # overlap. Outside their union, convexity bounds length by the exit point.
    ends=[]
    for base,r,sign in [(corner,.3,-1),(ORIGIN,.525,1)]:
        q=[p+sign*r*v for p,v in zip(base,axis)]
        distances=[math.dist(q,f) for f in (START,END)]
        slope=sum(sum((a-b)*v for a,b,v in zip(q,f,axis))/dist for f,dist in zip((START,END),distances))
        assert sign*slope>0
        ends.append(dict(gerber_xy=q,min_detour_mm=sum(distances)))
    assert d<.825 and min(e['min_detour_mm'] for e in ends)>1.755
    return dict(B7_CC2_gap_mm=d-via.radius,needed_mm=.600,escape_bounds=ends)

def witnesses(layer,path,features):
    a,b=FIXED[layer]
    assert sum(f.net=='USB_CC2' and f.kind=='track' and f.radius==.1 and set(f.vertices)=={a,b} for f in features)==1
    bands.LEFT,bands.RIGHT,bands.LOW,bands.HIGH=6_300_000,7_850_000,19_900_000,21_100_000
    edges=bands.edges(path)
    inside=[]
    for j in range(1991,2110):
        y=j/100
        sections=bands.sections(edges,j*10000)
        for i in range(631,785):
            q=(i/100,-y)
            if plot.point_segment(q,a,b)>=.099 or math.dist(q,ORIGIN)>.75: continue
            if any(lo+10<i*10000<hi-10 for lo,hi in sections): inside.append(q)
    return inside

def screen(root):
    def features(side,l): return plot.parse(root/side/'gerber'/f'phy-joint-{l}_Cu.gbr')
    entry=features('control','F')
    planes={'F':'In1','B':'In4'}
    points={}
    for l,name in planes.items():
        points[l]=witnesses(l,root/'control'/'gerber'/f'phy-joint-{name}_Cu.gbr',features('control',l))
    # All centers in the window, reduced only by the PTH land envelope and the J1
    # F.Cu keepout. Every crossing uses the actual exported final foreign copper.
    rect=(5.855,-20.985,8.935,-16.565)
    nearby={}
    middle=((rect[0]+rect[2])/2,(rect[1]+rect[3])/2)
    radius=math.dist(middle,rect[:2])
    for l in ('F','B','In2','In3','In1','In4'):
        nearby[l]=[p for p in features('combined',l) if p.net!='USB_CC2' and plot.distance(middle,middle,p)<radius+.6]
    # Also test the necessary bottleneck for *any* D+ curve within the length budget.
    # Every such curve crosses the separator through the B7 corner and the old CC2
    # centre. Its length is at least the sum of distances from the crossing to the pins.
    corner=(6.59,-19.9)
    axis=tuple((b-a)/math.dist(corner,ORIGIN) for a,b in zip(corner,ORIGIN))
    def along(t): return tuple(x+t*d for x,d in zip(corner,axis))
    def budget(t): return sum(math.dist(along(t),p) for p in (START,END))
    assert budget(-.3)>1.755 and budget(.3)<1.755 and budget(2)>1.755
    lo,hi=.3,2
    for _ in range(50):
        mid=(lo+hi)/2
        if budget(mid)>1.755: hi=mid
        else: lo=mid
    gates=[along(.3),along(hi)]
    def identity(p): return (p.net,p.kind,tuple(p.vertices),p.radius,p.closed)
    entry_objects={identity(p) for l in nearby for p in features('control',l)}
    def mobile(p):
        return p.kind=='track' and p.net=='USB_DP' and identity(p) not in entry_objects
    all_cu=list(set((p.net,p.kind,tuple(p.vertices),p.radius,p.closed) for fs in nearby.values() for p in fs))
    copper=[plot.Primitive(*p) for p in sorted(all_cu,key=str)]
    statistics=Counter()
    unresolved=[]
    def visit(box,free_plus):
        x,y,X,Y=box
        q=((x+X)/2,(y+Y)/2)
        r=math.dist(q,(x,y))
        # Moving the center by r moves a flash or a straight stub by at most r.
        # Each strict rejection therefore applies to the whole subrectangle.
        if free_plus and max(math.dist(q,g) for g in gates)+r<.525-1e-10:
            statistics['B7_CC2_throat']+=1
            return
        for p in copper:
            if free_plus and mobile(p): continue
            limit=.425
            if plot.distance(q,q,p)+r<limit-1e-10:
                statistics['via_copper']+=1
                return
        for l,joint in JOINTS.items():
            if any(plot.distance(joint,q,p)+r<.300-1e-10 for p in nearby[l] if not (free_plus and mobile(p))):
                statistics['stub_copper']+=1
                return
        for l,v in points.items():
            if any(math.dist(q,p)+r<.424-1e-10 for p in v):
                statistics['fixed_'+l]+=1
                return
        if r<.0005:
            unresolved.append(box)
            return
        for xl,xr in [(x,q[0]),(q[0],X)]:
            for yl,yr in [(y,q[1]),(q[1],Y)]:
                visit((xl,yl,xr,yr),free_plus)
    visit(rect,False)
    first=dict(rejected_cells=dict(statistics),unresolved_cells=unresolved.copy())
    statistics.clear()
    unresolved.clear()
    visit(rect,True)
    return dict(original_CC2=throat(entry),center_envelope_gerber_mm=rect,
            fixed_reference_witness_count={l:len(p) for l,p in points.items()},
            prescribed_tracks=first,relaxed_tracks=dict(rejected_cells=statistics,
                unresolved_count=len(unresolved), unresolved_bbox=([min(b[0] for b in unresolved),min(b[1] for b in unresolved),
                max(b[2] for b in unresolved),max(b[3] for b in unresolved)] if unresolved else None)),
            necessary_crossing_gate_gerber_mm=gates,
            maximum_unresolved_radius_mm=.0005,conservative_void_radius_mm=.424)

def main():
    with ZipFile(KIT/'artwork.zip') as archive:
        data=screen(ArchivePath(archive))
    encoded=json.dumps(data,sort_keys=True,indent=2)+'\n'
    if sys.argv[1:]==['--save']: (KIT/'corridor-screen.json').write_text(encoded)
    else: assert (KIT/'corridor-screen.json').read_text()==encoded

if __name__=='__main__': main()
