"""Find the continuous PMIC escape window at actual track size and test the first
plated hole against all drilling constraints. All dimensions in millimetres."""
from pmic4l import *
import csv,math
root=Path(__file__).resolve().parents[1]
def write(name,data):
 (root/(name+'.json')).write_text(json.dumps(data,sort_keys=True,allow_nan=False,indent=1)+'\n')
def xy(t):return [v/1e6 for v in t]
def footprint(s):return b.o[s.uuid][3]if s.kind=='P'else ''
def local(s):
 return s.kind=='T'and s.net=='+3V3_SYS'and s.axis.intersects(box(57.0,12,62.2,14))
def geometry(s):
 if footprint(s).startswith('U4.')and footprint(s)!='U4.69':
  x,y=xy(b.o[s.uuid][2])
  if abs(y-12.41)<.00001:return LineString([(x,y-.295),(x,y+.295)]),.075
 r=b.o[s.uuid]
 return s.axis,(r[4 if s.kind=='T'else 3]/1e6 if s.kind!='P'else 0)
def gap(s):
 if s.net.startswith('LPDDR4_')or footprint(s).startswith('U1.'):return .0762
 if footprint(s).startswith('U2.'):return .1
 return .2
def extent(g,c):
 if g.is_empty:return 0
 return max(c.distance(Point(t))for t in sh.get_coordinates(g))
def summary(g,c):
 return dict(area=g.area,bounds=list(g.bounds)if not g.is_empty else None,radius=extent(g,c),parts=len(sh.get_parts(g)))
def test(tag,release,skip,q):
 pad=next(s for s in b.shapes[0] if footprint(s)==tag)
 pt=pad.axis.centroid
 scale=1/math.cos(math.pi/(4*q))
 axis,r=geometry(pad)
 win=box(pt.x-3,pt.y-3,pt.x+3,pt.y+3)
 track=[];hole=[];first=[];objects=set()
 terminal={tag.split('.')[1]:tag}
 for layer in (0,5,2,3):
  for s in b.near(layer,win,1.3):
   if s.kind not in ('P','V','T') or s.uuid in objects or s.uuid[:8] in skip:continue
   objects.add(s.uuid)
   if 'all' in release and s.kind=='T':continue
   if 'sys' in release and local(s)and layer==0:continue
   eq=pad.net==s.net
   shape,size=geometry(s)
   extra=gap(s)
   if layer==0 and not eq:
    dist=max(size+extra,.35 if s.kind=='V'else 0)
    track.append(shape.buffer(dist+.10-.00001,quad_segs=q))
   # Even an unflashed intermediate annulus must preserve hole-to-copper.
   if s.kind=='P':
    d=.225 if eq else (.35 if layer else max(.35,.225+extra))
   elif s.kind=='V':
    d=.45 if eq else max(.575,.35+size)
    if layer==0 and not eq:d=max(d,size+.225+extra)
   elif eq:continue
   else:d=(.35 if layer else max(.35,.225+extra))+size
   if eq or s.kind=='V':rad=d
   else:rad=d+size if s.kind=='P'else d
   hole.append(shape.buffer(rad-.00001,quad_segs=q))
   if eq and s.kind=='P':first.append(shape.buffer(size+.225-.00001,quad_segs=q))
 free=win-sh.union_all(track)
 reached=sh.union_all([g for g in sh.get_parts(free) if g.distance(axis)<=r+.10001])
 # Favour a via location even for a trace only brushing its annulus.
 via=sh.union_all([axis.buffer((r+.22501)*scale,quad_segs=q),reached.buffer(.32501*scale,quad_segs=q)])
 available=via-sh.union_all(hole+first)
 return dict(pin=tag,skip=skip,removed=release,q=q,front=summary(reached,pt),first_hole=summary(available,pt),edge=reached.intersects(win.boundary))
if __name__=='__main__':
 recenter()
 data=[]
 for tag,a0,b0 in [('U4.29','51fcd7f0','f80f7854'),('U4.21','5b58fb2b','39217336')]:
  for release,skip in [('',[]),('sys',[]),('sys',[a0]),('sys',[b0]),('sys',[a0,b0]),('all',[]),('all',[a0]),('all',[b0]),('all',[a0,b0])]:
   for q in (48,96):
    t=test(tag,release,skip,q)
    data.append(t)
    if q==96:print(tag,release,skip,round(t['front']['radius'],4),t['edge'],round(t['first_hole']['area'],6),str(t['first_hole']['bounds'])[:59],flush=True)
 write('pmic',dict(parent=readl('centro-cad')['replay'],tests=data))
