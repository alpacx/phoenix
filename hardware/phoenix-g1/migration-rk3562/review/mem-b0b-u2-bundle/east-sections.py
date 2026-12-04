"""Dense, native-fill horizontal and slanted strip scan of the east DQS exit."""
import argparse
import json
import math
from pathlib import Path
import sys
import subprocess

import numpy as np
import pcbnew as p

from bundle import BOX, CHECKPOINT, GUARD, LAYERS, N, P, grid_masks, launch_records, r, uid, xy
from sections import polysets, ref_at
from bundle import REFERENCE

PITCH = .40
WIDTH = .20
REF_STEP = .0125
ANGLE = (-45,0,45)
X = 28.70
LAYER_NAMES = {p.In2_Cu:"In2.Cu",p.In3_Cu:"In3.Cu"}

def available_ref(planes, center, normal):
    missing = []
    for side in (-WIDTH/2,-WIDTH/4,0.,WIDTH/4,WIDTH/2):
        sample = tuple(a+side*k for a,k in zip(center,normal))
        if not ref_at(planes,sample):
            missing.append(tuple(round(i,6) for i in sample))
    return missing

def cause(board, known_launches, misses):
    out = {}
    for pt in misses:
        candidates = []
        for obj in board.GetTracks():
            if not isinstance(obj,p.PCB_VIA) or obj.GetNetname()=="GND":
                continue
            distance = math.dist(pt,xy(obj.GetPosition()))
            radius = p.ToMM(obj.GetWidth(p.F_Cu))/2 + .20
            if distance <= radius + .035:
                candidates.append({"uuid":uid(obj),"net":obj.GetNetname(),"xy_mm":xy(obj.GetPosition()),
                                   "distance_mm":round(distance,6),"nominal_antipad_mm":round(radius,6),
                                   "scope":known_launches.get(uid(obj),"fixed")})
        out[str(pt)] = sorted(candidates,key=lambda row:row["distance_mm"])
    return out

def available_copper(grid,masks,li,point):
    # A track centre is also checked halfway between raster vertices using
    # every neighboring vertex to conservatively handle the continuous step.
    x,y=point
    i,j=(x-grid.x0)/grid.g,(y-grid.y0)/grid.g
    xs={math.floor(i+1e-8),math.ceil(i-1e-8)}
    ys={math.floor(j+1e-8),math.ceil(j-1e-8)}
    return all(0<=a<grid.nx and 0<=b<grid.ny and
               not masks[li,a,b] for a in xs for b in ys)

def measure(planes,grid,masks,li,theta,y):
    angle=math.radians(theta)
    backward=(-math.cos(angle),-math.sin(angle))
    normal=(-math.sin(angle),math.cos(angle))
    dy=PITCH/math.cos(angle)
    starts=((X,y),(X,y+dy))
    if starts[1][1]>BOX[3]-.10:
        return None
    limit=0
    missed=[]
    for k in range(math.ceil(5/REF_STEP)):
        d=k*REF_STEP
        positions=[tuple(v+d*t for v,t in zip(start,backward)) for start in starts]
        if not all(available_copper(grid,masks,li,pt) for pt in positions):
            break
        missed=[(i,s) for i,pt in enumerate(positions)
                for s in available_ref(planes,pt,normal)]
        if missed:
            break
        limit=k
    return {"theta_deg":theta,"exit_y_mm":[round(v[1],6) for v in starts],
            "supported_along_pair_mm":round(limit*REF_STEP,6),
            "supported_x_projection_mm":round(limit*REF_STEP*math.cos(angle),6),
            "common_parallel_mm":round(max(0.,limit*REF_STEP-abs(dy*math.sin(angle))),6),
            "next_missing_samples_xy_mm":[list(p) for _,p in missed],
            "next_obstacle":"ground" if missed else "copper_or_reservation"}

def build_relief(target, removed):
    from replay import load_project
    board = p.LoadBoard(str(CHECKPOINT))
    records,_ = launch_records(board)
    ids = {records[f"LPDDR4_{item}_B"]["via_uuid"] for item in removed}
    for item in list(board.GetTracks()):
        if uid(item) in ids:
            board.Remove(item)
    load_project(CHECKPOINT,target)
    filler = p.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    p.SaveBoard(str(target),board)


def reference_relief(board, records, grid, masks, scratch):
    cases = ((),("DQ5",),("DQ6",),("DQ5","DQ6"),("DQ7",),
             ("DQ5","DQ6","DQ7"))
    out = {}
    for case in cases:
        trial = board
        label = "+".join(case) if case else "baseline"
        if case:
            folder = scratch / label
            folder.mkdir(exist_ok=True)
            target = folder / CHECKPOINT.name
            subprocess.run([sys.executable,"-B",str(Path(__file__).resolve()),str(target),
                            "--build-relief",*case],check=True,capture_output=True)
            trial = p.LoadBoard(str(target))
        out[label] = {}
        for li,layer in enumerate(LAYERS[1:],1):
            planes = polysets(trial,REFERENCE[layer])
            out[label][LAYER_NAMES[layer]] = [
                measure(planes,grid,masks,li,0,y) for y in (13.35,13.50,15.30)
            ]
    return out


def run(output, relief_directory):
    board=p.LoadBoard(str(CHECKPOINT))
    records,removed=launch_records(board)
    fixed=[item for item in board.GetTracks() if uid(item) not in removed]
    grid=r.Grid(board,BOX,.025)
    masks=grid_masks(board,fixed,grid,{k:records[k] for k in (N,P)},WIDTH,.20)
    combined=masks[N][0] | masks[P][0]
    known={r["via_uuid"]:("DQS" if n in (N,P) else "movable_DQ_DM") for n,r in records.items()}
    result={}
    for li,layer in enumerate(LAYERS[1:],1):
        planes=polysets(board,REFERENCE[layer])
        for angle in ANGLE:
            tested=[]
            for n in range(round((BOX[3]-BOX[1])/REF_STEP)):
                y=BOX[1]+.10+n*REF_STEP
                row=measure(planes,grid,combined,li,angle,y)
                if row:
                    tested.append(row)
            best=max(row["supported_along_pair_mm"] for row in tested)
            leaders=[row for row in tested if row["supported_along_pair_mm"]==best]
            for row in leaders:
                row["near_ground_void_vias"]=cause(board,known,row["next_missing_samples_xy_mm"])
            result[f"{LAYER_NAMES[layer]} {angle}"]={"samples":len(tested),
                                                     "best":best,"leaders":leaders}
    if relief_directory is not None:
        relief_directory.mkdir(exist_ok=True,parents=True)
        result["antipad_relief"] = reference_relief(board,records,grid,combined,relief_directory)
    output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--relief-directory",type=Path)
    parser.add_argument("--build-relief",nargs="+")
    args = parser.parse_args()
    if args.build_relief:
        build_relief(args.output,args.build_relief)
    else:
        run(args.output,args.relief_directory)
