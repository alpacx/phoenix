"""Reproduce the centred microvia coupon, including an independent USB overlay."""
from n5 import *
from hashlib import sha256
import re
pin=(36760581,6225238)
tid='bded5af3-3225-4c00-bbc4-65f413d9eed6'
end=(36243000,6376000)
def candidate(pth):
 assert root in pth.resolve().parents and sha(pth)==sha(parent)
 rec=apply_copy5(pth,pin,False)
 txt=pth.read_text();ref=replay4g.records(txt)[tid]
 assert '(net "EMMC_IO_1V8")' in ref and '(width 0.35)' in ref and '(locked yes)'not in ref
 pth.write_text(txt.replace(ref,ref.replace('(end 36.25336 6.317497)','(end 36.243 6.376)')))
 # A KiCad save can shift text coordinates by 1 nm. Preserve the
 # exact footprint bytes and fail rather than accept any real geometry drift.
 before=replay4g.records(pth.read_text())
 replay4g.fill(pth)
 after=pth.read_text()
 import difflib
 for i,r in replay4g.records(after).items():
  if r!=before[i] and r.startswith('\t(footprint'):
   changes=[line for line in difflib.ndiff(before[i].splitlines(),r.splitlines())if line.startswith(('+ ','- '))]
   print('footprint serialization',i,changes[:6],flush=True)
   assert i=='f6e1db3f-4c12-45b7-8503-5032c911e06f'
   assert r==before[i].replace('0.524998','0.524997')
   after=after.replace(r,before[i])
 pth.write_text(after)
 return rec
def continuity(br,usb):
 br.BuildConnectivity()
 lookup={uid(t):t for t in br.GetPads()}
 conn=br.GetConnectivity()
 cache={}
 def group(identifier):
  if identifier not in cache:
   r=({uid(t) for t in conn.GetConnectedItems(lookup[identifier])}|{identifier})&lookup.keys()
   for idx in r:cache[idx]=r
  return cache[identifier]
 def label(s):
  ref,id0=s.split('.')
  return uid(br.FindFootprintByReference(ref).FindPadByNumber(id0))
 count=0
 for n0,rows in data('controls').items():
  for left,right,_,_ in rows:
   if usb:left,right=['R1104.1' if name=='U14.2'else name for name in (left,right)]
   assert lookup[label(left)].GetNetname()==lookup[label(right)].GetNetname()==n0
   assert label(left)in group(label(right)),(left,right)
   count+=1
 assert count==3382
 selector=[]
 if usb:
  for left,right in read(pcb.parent/'selector.json')['entries']:
   assert label(left)in group(label(right))
   selector.append([left,right])
  assert len(selector)==4
 closed=[]
 for key0,row in sorted(data('anchors').items()):
  a,c=row['pair']
  if a in lookup and c in lookup and c in group(a):closed.append(key0)
 assert closed==['E04','E59','E60'],closed
 assert label('U8001.M4')in group(label('U8001.N4'))
 assert label('U8001.N5')in group(label('C441.2'))
 return dict(checks=count,selector=selector,closed=closed)
def cam(pth):
 dest=pth.parent/'plot';dest.mkdir()
 for args in [['gerbers','--no-protel-ext','--layers','F.Mask,F.Paste,B.Mask,B.Paste'],['drill']]:
  subprocess.run([CLI,'pcb','export',*args,'-o',str(dest)+'/',str(pth)],check=True,capture_output=True)
 report={}
 for f0 in sorted(dest.iterdir()):
  if f0.suffix not in ('.gbr','.drl'):continue
  rows=[t for t in f0.read_text().splitlines() if not any(k0 in t for k0 in ('CreationDate','Created by','ProjectId','Created on','GenerationSoftware','MD5','DRILL file KiCad'))]
  if f0.suffix=='.drl':print(f0.name,rows[:5],rows[-8:],flush=True)
  if f0.name=='phy-joint-in4-back.drl':
   assert any('FileFunction,Plated,5,6,Blind' in r for r in rows)
   assert [r for r in rows if re.match('T[0-9]+C',r)]==['T1C0.100']
   assert [r for r in rows if r.startswith('X')]==['X36.761Y-6.225']
  report[f0.name]=sha256(('\n'.join(rows)+'\n').encode()).hexdigest()
 return report
def compare(base,trial,usb):
 pre,post=drc(base),drc(trial)
 a,c=signs(pre),signs(post)
 print('DRC',usb,len(a),len(c),'new',list(c-a)[:3],'gone',list(a-c)[:3],stats(pre)-stats(post),flush=True)
 assert not(c-a) and c==a and sum(a.values())==65
 assert stats(pre)==stats(post)+collections.Counter({'GND':1})
 status=inspect5(trial)
 assert status['active']==status['contacts']==[4,5] and status['pad_connected'] and status['position']==status['pad']==list(pin)
 br,k0=k.LoadBoard(str(trial)),k.LoadBoard(str(base))
 k0.BuildConnectivity()
 check=continuity(br,usb)
 assert masklog(k0)==masklog(br)
 ids={uid(t)for t in br.GetPads()}; old={uid(t) for t in k0.GetPads()}
 assert ids==old
 def partitions(board):
  keys={uid(t):t for t in board.GetPads() if t.GetNetname()}
  groups=set(); seen=set()
  for i,t in keys.items():
   if i in seen:continue
   g=({i}|{uid(q)for q in board.GetConnectivity().GetConnectedItems(t)})&keys.keys()
   seen.update(g);groups.add(tuple(sorted(g)))
  return groups
 oldgroups,newgroups=partitions(k0),partitions(br)
 x=oldgroups-newgroups;y=newgroups-oldgroups
 assert len(x)==2 and len(y)==1 and set.union(*(set(g)for g in x))==set(next(iter(y)))
 assert (uid(br.FindFootprintByReference('U8001').FindPadByNumber('N5')),) in x
 oldrec=replay4g.records(base.read_text());newrec=replay4g.records(trial.read_text())
 changed=sorted(i for i in oldrec.keys()&newrec.keys() if oldrec[i]!=newrec[i])
 assert changed==[tid] and newrec.keys()-oldrec.keys()=={via_id} and not oldrec.keys()-newrec.keys(),changed
 for ext in ('.kicad_pro','.kicad_dru'):assert sha(base.with_suffix(ext))==sha(trial.with_suffix(ext))==sha(parent.with_suffix(ext))
 tr=next(t for t in br.GetTracks()if uid(t)==tid)
 assert tuple(tr.GetEnd())==end and tr.GetWidth()==350000
 pl=[plane(k0,l)==plane(br,l)for l in (1,4)]
 print('planes',pl,'groups',len(oldgroups),len(newgroups),flush=True)
 return dict(**check,via=status,changed=changed,planes=pl,drc_same=sum(a.values()),added=[],removed=[],groups=[len(oldgroups),len(newgroups)],networks=[len(stats(pre)),len(stats(post))],opens=[sum(stats(pre).values()),sum(stats(post).values())],sha=sha(trial))
def full():
 with tempfile.TemporaryDirectory(dir=root)as td:
  rt=Path(td)
  for sub in ('experiments','kicad'):(rt/sub).symlink_to(m/sub,target_is_directory=True)
  orig,trial,rep,usb0,usb1=[scratch(rt,x)for x in ('ref','test','replay','usb-ref','usb')]
  for file0 in [orig,trial,rep]:shutil.copyfile(parent,file0)
  rec=candidate(trial)
  assert candidate(rep)==rec and sha(trial)==sha(rep)
  report=dict(technology='Test only, copper-filled capped laser via L6-L5',parent=sha(parent),sha=sha(trial),replay=sha(rep),candidate=compare(orig,trial,False),via=rec)
  before=cam(orig);after=cam(trial)
  print('CAM',list(before),list(after),[x for x in before if before[x]!=after.get(x)],flush=True)
  assert sum(s.endswith('.gbr')for s in before)==4
  report.update(cam_parent=before,cam_candidate=after)
  write_combined_layout(src,sel/pcb.name,orig,usb0)
  write_combined_layout(src,sel/pcb.name,trial,usb1)
  report['usb']=compare(usb0,usb1,True)
  assert all(after.get(f)==v for f,v in before.items()) and after.keys()-before.keys()=={'phy-joint-in4-back.drl'}
  dest=root/'studio-hdi';dest.mkdir(exist_ok=True)
  for ext in ('.kicad_pcb','.kicad_pro','.kicad_dru'):shutil.copyfile(trial.with_suffix(ext),dest/trial.with_suffix(ext).name)
  shutil.copyfile(parent.parent/'fp-lib-table',dest/'fp-lib-table')
  (root/'verifica-hdi.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':full()
