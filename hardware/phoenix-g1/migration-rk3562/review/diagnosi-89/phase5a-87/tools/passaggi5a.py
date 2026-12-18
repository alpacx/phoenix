"""Measure reachable regions for the traces interfering with other GND anchors."""
from finestra5a import *
def joining(target,name,level,free,release,standards):
 width=0.2 if name=='ETH_TXD1'else .0762
 axis=width/2
 q=48
 obj=[s for s in b.shapes[level] if s.kind=='T'and s.net==name]
 # The unchanged ends of the branch are its actual through-vias, not the nearest pads.
 if obj:
  ends=[Point(x) for x,v in Counter(z for s in obj for z in s.axis.coords).items()if v==1]
  assert len(ends)==2
  ids=[s.uuid for s in b.shapes[level]if s.kind=='V'and s.net==name and s.axis in ends]
  assert len(ids)==2
  contact=[s.axis.buffer(.225+axis+.00002)for s in b.shapes[level]if s.uuid in ids]
  window=box(26,.0,43,18)
 else:
  assert name=='ETH_TXD1'
  ends=[s.axis for s in b.shapes[level]if s.kind=='P' and s.net==name]
  contact=[p0.buffer(axis+.00002)for p0 in ends]
  ids=[]
  window=box(28,18,44,32)
 def dist(s):
  if s.kind=='P':return .0762 if not standards else (.09 if name!='ETH_TXD1' else gap(s))
  if s.kind=='G':return .0762 if not standards else .2
  if s.kind=='V':return max(.35,b.o[s.uuid][3]/1e6+(.0762 if not standards else gap(s)))
  return b.o[s.uuid][4]/1e6+(.0762 if not standards else (.18 if s.net.startswith('LPDDR4_') else (.0762 if name!='ETH_TXD1'else .2)))
 obstacles=[]
 for s in b.near(level,window,1.3):
  if s.net==name or s.kind not in ('P','V','T','G')or (s.kind=='T' and s.net in release):continue
  # The N5 coupon only shortens this segment. Here we recheck trials on the
  # 4L geometry, separately from the retained coupon.
  obstacles.append(s.axis.buffer(dist(s)+axis-.00001,quad_segs=q))
 if not free:
  center=next(s.axis.centroid for s in b.shapes[level]if footprint(s)==target)
  obstacles.append(center.buffer(.3+axis-.00001,quad_segs=q))
 if standards and level==5:
  node=m.Node('study',name,tuple(ids),[list(t.coords[0]) for t in ends],())
  obstacles.append(b.voids(node,3,window.buffer(.8)).buffer(axis,quad_segs=q))
 surface=window-sh.union_all(obstacles)
 sides=[sh.union_all([g for g in sh.get_parts(surface)if g.intersects(c)])for c in contact]
 return dict(site=target,net=name,window=window.bounds,layer=level,join=bool(sides[0].intersects(sides[1])),boundary=[g.intersects(window.boundary)for g in sides],other_removed=sorted(release),baseline=free,reference=standards and level==5,refined=standards,axial=[g.bounds if not g.is_empty else None for g in sides])
if __name__=='__main__':
 recenter()
 rows=[]
 for target,names,level in [('U8001.N2',['LPDDR4_DM1_A'],5),('U8001.C4',['LPDDR4_DQ12_A','LPDDR4_DQ9_A'],5),('R502.1',['ETH_TXD1'],0)]:
  for name in names:
   for baseline,release,refined in [(True,[],False),(False,[],False),(False,[],True)]+([(False,[j for j in names if j!=name],False)]if len(names)>1 else []):
    if level==0:
     if baseline:continue
     baseline=True
    v=joining(target,name,level,baseline,release,refined)
    rows.append(v)
    print(target,name,baseline,refined,release,v['join'],v['boundary'],flush=True)
 write('passaggi',dict(parent=readl('centro-cad')['replay'],tests=rows))
