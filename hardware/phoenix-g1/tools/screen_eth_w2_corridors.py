"""Replay the bounded U1.W2 access and fixed-layer power/signal detour screens.

This diagnostic prints geometry. It keeps the parent PCB and project files intact.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import pcbnew as p

import route_open_join as r
from pcb_bounds import inflated_box
from pcb_power_leg import make, barrel

D = (Path(__file__).resolve().parents[1]
     / "migration-rk3562/experiments/phy-power-parallel")
BASE = D / "runs/eth-rxd2-strap/phy-joint.kicad_pcb"
CHECKPOINT_SHA256 = "0e53e2d6db129e6a80131e5e06d34a22ea74e3e25eb4090569c2e4f655907cd1"
GROUPS = {
    "gpu": ((34.725, 24.125), [("44d2dbac",), ("e46b7e5a",)]),
    "npu": ((36.525, 22.975), [("087bb679", "2b4a31a8"), ("748cfed8",)]),
}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("site", choices=GROUPS)
parser.add_argument("mode", choices=("front", "rail", "tee", "width", "assemble"))
parser.add_argument("--center", type=float, nargs=2)
parser.add_argument("--tee-y", type=float)
parser.add_argument("--rail-width", type=float)
args = parser.parse_args()
name = args.site
mode = args.mode
site, groups = GROUPS[name]
if args.center is not None:
    assert math.dist(args.center, site) <= .25
    site = tuple(args.center)
if mode == "tee":
    assert name == "gpu" and args.tee_y is not None and 22.5 <= args.tee_y <= 26.45
if mode == "width":
    assert name == "npu" and args.rail_width is not None and .5 <= args.rail_width <= .8
assert hashlib.sha256(BASE.read_bytes()).hexdigest() == CHECKPOINT_SHA256
board=p.LoadBoard(str(BASE))
pad=board.FindFootprintByReference('U1').FindPadByNumber('W2')
N=lambda q:tuple(round(x*1e6) for x in q)
xy=lambda q:tuple(map(p.ToMM,q))
def metric(a,z):
    return math.dist(a,z)
def walk(net,layer,width,ends,window,startpad=None):
    point=ends[0]
    aligned=[min(x,y) for x,y in zip(window[:2],point)]+window[2:]
    aligned[:2]=[x-.025*math.ceil((x-y)/.025-1e-8) for x,y in zip(point,aligned)]
    grid=r.Grid(board,aligned,.025)
    track,via,own=r.build(board,grid,net,width,.2,[layer],.2,0)
    def legal(q,allow):
        i,j=grid.cell(*q)
        return [(layer,a,b) for a in range(i-allow,i+allow+1) for b in range(j-allow,j+allow+1)
                if 0<=a<grid.nx and 0<=b<grid.ny and not track[layer][a,b]]
    src=legal(ends[0],0) if startpad is None else r.island_cells(grid,[startpad],track,[layer],width/2)
    dst=legal(ends[1],1 if startpad is None else 0)
    if not src or not dst:return {'result':'blocked_terminal','frontiers':[len(src),len(dst)]}
    found,cost=r.route(track,via,own,grid,src,dst,999,[layer])
    if not found:return {'result':'no_path','frontiers':[len(src),len(dst)]}
    pts=[grid.world(i,j) for _,i,j in found]
    compressed=[pts[0]]
    for i in range(1,len(pts)-1):
        a,b,c=(N(q) for q in pts[i-1:i+2])
        if tuple(y-x for x,y in zip(a,b))!=tuple(z-y for y,z in zip(b,c)):compressed.append(pts[i])
    compressed.append(pts[-1])
    if startpad is None:
        compressed=[ends[0]]+compressed+[ends[1]]
    return {'result':'path','points':compressed,'length_mm':sum(metric(a,z) for a,z in zip(compressed,compressed[1:]))}
def append(net,layer,width,pts):
    for a,z in zip(pts,pts[1:]):
        if N(a)!=N(z):board.Add(make(board,N(a),N(z),round(width*1e6),board.GetNetcodeFromNetname(net),layer))
def interpolate(a,z,s):
    return tuple(round(x+(y-x)*s,6) for x,y in zip(a,z))
def crop(a,z):
    dx,dy=z[0]-a[0],z[1]-a[1]
    d=math.hypot(dx,dy)
    t=((site[0]-a[0])*dx+(site[1]-a[1])*dy)/(d*d)
    lo=max(0,t-1.10/d);hi=min(1,t+1.10/d)
    return interpolate(a,z,lo),interpolate(a,z,hi)
profiles=[]
net=pad.GetNetname()
if mode=='front':
    local=[t for t in board.GetTracks() if t.GetLayer()==p.F_Cu and inflated_box(t,3600000).Contains(pad.GetPosition())]
    removed=[]
    for label,nets in [('fixed',set()),('txclock',{'ETH_TXCLK'}),('eth',{'ETH_TXCLK','ETH_TXD0','ETH_RXD1'}),('eth-ground',{'GND','ETH_TXCLK','ETH_TXD0','ETH_RXD1'})]:
        for t in local:
            if t not in removed and t.GetNetname() in nets:board.Remove(t);removed.append(t)
        result=walk(net,p.F_Cu,.2,[xy(pad.GetPosition()),site],[33.5,20,39.5,26.5],pad)
        profiles.append(dict(case=label,removed=[t.m_Uuid.AsString() for t in removed],**result))
else:
    by=[t for t in board.GetTracks()]
    groups=[[next(t for t in by if t.m_Uuid.AsString().startswith(id)) for id in group] for group in groups]
    cuts=[]
    for pieces in groups:
        a,z=xy(pieces[0].GetStart()),xy(pieces[-1].GetEnd())
        if mode=='tee' and name=='gpu' and pieces[0].GetNetname()=='VDD_GPU':
            first,last=a,(34,args.tee_y)
            z=last
        elif len(pieces)==1:
            # Keep copper outside a 2.2 mm neighborhood along the segment.
            first,last=crop(a,z)
        else:
            first,last=interpolate(a,xy(pieces[0].GetEnd()),.36),z
        cuts.append((pieces,a,z,first,last,pieces[0].GetNetname(),pieces[0].GetLayer(),p.ToMM(pieces[0].GetWidth())))
        for t in pieces:board.Remove(t)
    via=barrel(board,N(site),pad.GetNetCode());board.Add(via)
    for pieces,a,z,first,last,net_id,layer,width in cuts:
        append(net_id,layer,width,[a,first])
        append(net_id,layer,width,[last,z])
        x,y=site
        route_width=args.rail_width if mode=='width' and net_id=='VDD_NPU' else width
        result=walk(net_id,layer,route_width,[first,last],[x-3,y-3,x+3,y+3])
        profiles.append(dict(net=net_id,layer=board.GetLayerName(layer),width_mm=width,original_endpoints=[a,z],
                             detour_width_mm=route_width,cut_endpoints=[first,last],removed=[t.m_Uuid.AsString() for t in pieces],**result))
        if result['result']=='path':append(net_id,layer,route_width,result['points'])
if mode=='assemble':
    local=[t for t in board.GetTracks() if t.GetLayer()==p.F_Cu and t.GetNetname()=='ETH_TXCLK'
           and inflated_box(t,3600000).Contains(pad.GetPosition())]
    for t in local:board.Remove(t)
    profile=walk(pad.GetNetname(),p.F_Cu,.2,[xy(pad.GetPosition()),site],[33.5,20,39.5,26.5],pad)
    profiles.append(dict(net=pad.GetNetname(),removed=[t.m_Uuid.AsString() for t in local],**profile))
    if profile['result']=='path' and all(v['result']=='path' for v in profiles):
        # Keep the short physical overlap at the selected toe for native DRC.
        append(pad.GetNetname(),p.F_Cu,.2,profile['points'])
print(json.dumps(dict(site=site,mode=mode,results=profiles),indent=2),flush=True)
