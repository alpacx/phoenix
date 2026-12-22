"""Offline screen of KiCad vias and track segments, units mm. Not a CAM approval."""
from pathlib import Path
import math,collections,re,json,sys,itertools
f=Path(sys.argv[1])
raw=f.read_text()
layers=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
def field(s,key):
    return re.search(r'\('+key+r' ([^\)]*)\)',s)[1].replace('"','')
def xy(s,key):return tuple(float(v)for v in field(s,key).split())
vias=[]
for v in re.findall(r'\n\t\(via\b.*?\n\t\)',raw,re.S):
    a,b=sorted(layers.index(l) for l in field(v,'layers').split())
    vias.append((xy(v,'at'),a,b,field(v,'net'),float(field(v,'drill')),float(field(v,'size')),field(v,'uuid')))
tracks=collections.defaultdict(list)
for s in re.findall(r'\n\t\(segment\b.*?\n\t\)',raw,re.S):
    tracks[layers.index(field(s,'layer'))].append((xy(s,'start'),xy(s,'end'),field(s,'net'),float(field(s,'width')),field(s,'uuid')))
laser=[v for v in vias if v[2]-v[1]==1]
assert len(laser)==raw.count('(via micro') and len(vias)==len(laser)+raw.count('\n\t(via\n')
def gap(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy or 1)))
    return math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dy*t)
def rounded(d):return round(d,6)
minimum={}; flagged=collections.defaultdict(list)
def update(key,d,limit,detail):
    if d<minimum.get(key,9999):minimum[key]=d
    if d+1e-8<limit:flagged[key].append([rounded(d),*detail])
for (p,a,b,n,d,z,u),(q,x,y,m,h,l,w) in itertools.combinations(vias,2):
    if min(b-a,y-x)!=1 or p==q and n==m:continue
    shared=min(b,y)>=max(a,x)
    key=('same' if n==m else 'different')+('_common_layer' if shared else '_disjoint_layers_xy')
    update(key,math.dist(p,q)-(d+h)/2,.13 if n==m else .24,[n,m,p,q,[a+1,b+1],[x+1,y+1]])
for p,a,b,n,d,z,u in vias:
    for layer in range(a,b+1):
        for start,end,m,width,tid in tracks[layer]:
            if n==m:continue
            if min(start[0],end[0])-p[0]>.8 or p[0]-max(start[0],end[0])>.8:continue
            dist=gap(p,start,end)-(width+d)/2
            update('laser_trace' if b-a==1 else 'mechanical_trace',dist,.15,[n,m,u,tid,layer+1])
result=dict(units='mm',holes=len(vias),adjacent=len(laser),mechanical=len(vias)-len(laser),adjacent_by_span=dict(collections.Counter(f'L{v[1]+1}-L{v[2]+1}' for v in laser)),width_min=min(s[3] for li in tracks.values() for s in li),minimum={k:rounded(v)for k,v in minimum.items()},flags=dict(flagged),stack_heights=dict(collections.Counter(collections.Counter(v[0]for v in laser).values())),type_counts=dict(collections.Counter(f'{v[4]} / {v[5]}' for v in vias)))
print(result['minimum'], {k:len(v)for k,v in flagged.items()},result['width_min'])
Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
