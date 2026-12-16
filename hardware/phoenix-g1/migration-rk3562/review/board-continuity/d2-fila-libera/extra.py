"""Check all recovered historical pairs on both private boards."""
from check_c1643_banco import *
from collections import defaultdict
r=read(W/'route.json')
s,p=[ROOT/r[k]for k in ('stage','source')]
a,b,c=[load(f/NAME)for f in (p,s,ROOT/'overlay')]
report=read(s/'verifica.json')
m=read(s/'margini.json')
assert sha(s/NAME)==report['sha256']==m['sha256']
assert sha((ROOT/'overlay')/NAME)==read(s/'selector.json')['sha256']
assert sha(p/NAME)==r['sha256']
br=a
file=p/NAME
trial=s/NAME

previous=read(W/'recuperi.json')
missing={('U1.B1','U2.E11'),('U1.B2','U2.F11'),('U1.D2','U1.E3')}

trial=ROOT/r['stage']/NAME
assert sha(trial)==report['sha256']
checks={}
for label,board,opened in [('parent',br,missing),('trial',b,missing-{('U1.D2','U1.E3')}),('selector',c,missing-{('U1.D2','U1.E3')})]:
 groups=islands(board)
 index={i:h for h in groups for i in h}
 def group(x):
  f,k=x.split('.')
  return index[uid(board.FindFootprintByReference(f).FindPadByNumber(k))]
 rows={}
 for name,row in previous.items():
  lost=[pair for pair in row['pairs']if group(pair[0])!=group(pair[1])]
  assert set(map(tuple,lost))==set(map(tuple,row['pairs']))&opened
  rows[name]=dict(matches=len(row['pairs'])-len(lost),missing=lost)
 assert len(previous['dq5-dm']['pairs'])==14
 assert rows['cs0-isolato']['matches']==1
 checks[label]=rows
assert checks['trial']==checks['selector']
save(trial.parent/'continuita.json',dict(before=sha(file),after=sha(trial),results=checks))
