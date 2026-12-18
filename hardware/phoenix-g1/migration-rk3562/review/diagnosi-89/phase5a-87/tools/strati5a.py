"""Is an inner-layer reroute even possible with reference and adjacent nets frozen?"""
from finestra5a import *
def measure(name,l,site,q,retain,mask_safe=False):
 ends=[s for s in b.shapes[5]if s.net==name and s.kind=='T']
 positions=[pt for pt,d in Counter(p0 for s in ends for p0 in s.axis.coords).items()if d==1]
 ids=[uid for uid,t in b.vias.items()if t[1]==name and m.xy(t[2])in positions]
 assert len(ids)==len(positions)==2
 window=box(24,.0,44,20)
 node=m.Node('test',name,tuple(ids),positions,())
 old=sh.union_all([s.axis for s in ends])
 obs=[]
 for s in b.near(l,window,1.3):
  if s.net==name and s.kind=='V'and s.uuid in ids:continue
  if s.net==name and l==5:continue
  if s.kind not in ('P','V','T','G'):continue
  if s.kind=='V':w=max(.35,(b.o[s.uuid][3]/1e6+.0762 if l in b.o[s.uuid][5]else 0))
  elif s.kind=='T':w=b.o[s.uuid][4]/1e6+.0762
  elif mask_safe and s.kind=="P":w=max(.0762,min(.09,s.axis.distance(old)-.0381-.0002))
  else:w=.0762
  obs.append(s.axis.buffer(w+.0381-.00001,quad_segs=q))
 if retain:obs.append(b.voids(node,l,window.buffer(.8)).buffer(.0381-.00001,quad_segs=q))
 if l==5:
  center=next(s.axis.centroid for s in b.shapes[l]if footprint(s)==site)
  obs.append(center.buffer(.33809,quad_segs=q))
 free=window-sh.union_all(obs)
 areas=[sh.union_all([part for part in sh.get_parts(free)if Point(pt).distance(part)<.26311])for pt in positions]
 return dict(mask_safe=mask_safe,signal=name,layer=m.LAYERS[l],anchors=ids,via_xy=positions,ref=retain,joins=areas[0].intersects(areas[1]),edge=[a.intersects(window.boundary)for a in areas],q=q,components=[a.bounds if not a.is_empty else None for a in areas])
if __name__=='__main__':
 recenter();data=[]
 for name in ['LPDDR4_DM1_A','LPDDR4_DQ12_A','LPDDR4_DQ9_A']:
  for l in [2,3,5]:
   for retain in (True,False):
    for q in (24,48):
     v=measure(name,l,'U8001.N2'if 'DM' in name else 'U8001.C4',q,retain)
     data.append(v)
     if q==48:print(name,l,retain,v['joins'],v['edge'],flush=True)
  for q in (48,96):
   v=measure(name,5,'U8001.N2'if 'DM' in name else 'U8001.C4',q,True,True)
   data.append(v)
   print('hold mask',name,q,v['joins'],v['edge'],flush=True)
 write('strati',dict(parent=readl('centro-cad')['replay'],tests=data))
