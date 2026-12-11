"""Integrate plotted differences inside a stroke on the Gerber's 1 nm grid."""
from fractions import Fraction as Q
import pcbnew as pcb

import cc_artwork as bands

def trace_edges(trace,error):
    outline=pcb.SHAPE_POLY_SET()
    trace.TransformShapeToPolygon(outline,trace.GetLayer(),0,10,error)
    assert outline.OutlineCount()==1 and not outline.HoleCount(0)
    ring=outline.COutline(0)
    vertices=[tuple(ring.CPoint(i)) for i in range(ring.PointCount())]
    edges=[]
    for (x,y),(xx,yy) in zip(vertices,vertices[1:]+vertices[:1]):
        if y!=yy:
            slope=Q(xx-x,yy-y)
            edges.append((min(y,yy),max(y,yy),slope,x-y*slope))
    return edges

def overlap(first,last):
    return [(max(x,a),min(y,b)) for x,y in first for a,b in last if max(x,a)<min(y,b)]

def integrate(track,before,after,error):
    trace=trace_edges(track,error)
    bb=track.GetBoundingBox()
    bands.LEFT=bb.GetLeft()-100
    bands.RIGHT=bb.GetRight()+100
    bands.LOW=bb.GetTop()-100
    bands.HIGH=bb.GetBottom()+100
    first,last=bands.edges(before),bands.edges(after)
    events={Q(bands.LOW),Q(bands.HIGH)}
    local=[]
    for lo,hi,m,b in first+last+trace:
        lo,hi=max(bands.LOW,lo),min(bands.HIGH,hi)
        if lo>=hi: continue
        x1,x2=m*lo+b,m*hi+b
        if min(x1,x2)>bands.RIGHT or max(x1,x2)<bands.LEFT: continue
        local.append((lo,hi,m,b))
        events.update([lo,hi])
        if m:
            for x in (bands.LEFT,bands.RIGHT):
                y=(x-b)/m
                if lo<y<hi: events.add(y)
    for i,(lo,hi,m,b) in enumerate(local):
        for l,h,n,d in local[:i]:
            if m!=n:
                y=(d-b)/(m-n)
                if max(l,lo)<y<min(h,hi): events.add(y)
    levels=sorted(map(Q,events))
    total=Q(0)
    support=[]
    for low,high in zip(levels,levels[1:]):
        y=(low+high)/2
        expected=overlap(bands.sections(trace,y),bands.sections(first,y))
        covered=overlap(expected,bands.sections(last,y))
        width=sum(z-a for a,z in expected)-sum(z-a for a,z in covered)
        if width:
            support.append((low,high))
        total+=(high-low)*width
    assert isinstance(total,Q)
    return total/1000000, ([float(support[0][0]/1000000),float(support[-1][1]/1000000)] if support else [])

def compare(track,before,after):
    inner,inner_y=integrate(track,before,after,pcb.ERROR_INSIDE)
    outer,outer_y=integrate(track,before,after,pcb.ERROR_OUTSIDE)
    assert 0<=inner<=outer
    return dict(lower_um2=float(inner),upper_um2=float(outer),
                exact_lower_um2=str(inner),exact_upper_um2=str(outer), inner_y_bounds_mm=inner_y,outer_y_bounds_mm=outer_y)
