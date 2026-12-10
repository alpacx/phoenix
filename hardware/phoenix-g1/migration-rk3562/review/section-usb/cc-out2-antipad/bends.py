"""Look for a 0.20 mm two-segment CC_OUT2_N replacement inside its reserved window."""
import pcbnew as pcb

from artwork import plotted_ground
from coupon import NAME, point
from planes import shape
from run import ROOT, load, write
from trial import CC_BOX, INNER, NEW, POSE, bounds, containing_hole

def line(board, start, end):
    track=pcb.PCB_TRACK(board)
    track.SetLayer(pcb.In3_Cu)
    track.SetWidth(200000)
    track.SetStart(point(*start))
    track.SetEnd(point(*end))
    return track

def screen():
    board=load(POSE)
    fill=plotted_ground(POSE/'gerber/phy-joint-In4_Cu.gbr')
    isolated=plotted_ground(ROOT/'calibration/gerber/phy-joint-In4_Cu.gbr')
    own=pcb.SHAPE_POLY_SET()
    own.AddOutline(containing_hole(isolated,NEW))
    rectangle=pcb.SHAPE_LINE_CHAIN()
    x0,y0,x1,y1=CC_BOX
    for xy in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]:
        rectangle.Append(point(*xy))
    rectangle.SetClosed(True)
    bad=pcb.SHAPE_POLY_SET()
    bad.AddOutline(rectangle)
    bad.BooleanSubtract(fill)
    bad.BooleanSubtract(own)
    start=(14.6,17.75)
    tried=0
    best=None
    good=[]
    for ix in range(14395,14601,5):
        for iy in range(17800,18581,5):
            bend=(ix/1000,iy/1000)
            a,b=line(board,start,bend),line(board,bend,NEW)
            assert bounds(a,CC_BOX) and bounds(b,CC_BOX)
            path=shape(a)
            path.BooleanAdd(shape(b))
            path.BooleanIntersection(bad)
            area=path.Area()/1e6
            length=(a.GetLength()+b.GetLength())/1e6
            tried+=1
            if best is None or (area,length,bend)<best:
                best=(area,length,bend)
            if area==0:
                # Favor lateral clearance to the foreign void, then shorter length.
                copper=shape(a)
                copper.BooleanAdd(shape(b))
                good.append((copper.GetClearance(bad)/1e6,length,bend))
    best_route=min(good,key=lambda r:(-r[0],r[1],r[2])) if good else None
    write(ROOT/'bend-screen.json',dict(input_stage='pose',source_track=INNER,grid_um=5,
        bend_domain_mm=[14.395,17.8,14.6,18.58],tried=tried,zero_area=len(good),
        best_by_loss_length=best,selected_by_clearance=best_route))

if __name__=='__main__':
    screen()
