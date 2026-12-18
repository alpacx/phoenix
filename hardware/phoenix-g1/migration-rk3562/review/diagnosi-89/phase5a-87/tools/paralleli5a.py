"""Native DRC evidence on isolated, disposable, single-via coupons only."""
from n5 import *
cases=read(p4/'pad-cad.json')['limits']
def ordered(diffs):
 for row in diffs:row['items'].sort(key=lambda i:(i['uuid'],i['pos']['x'],i['pos']['y']))
 return sorted(diffs,key=lambda d: (d['type'],json.dumps(d,sort_keys=True)))
def test():
 rows=[]
 with tempfile.TemporaryDirectory(dir=root)as td:
  rt=Path(td)
  for sub in ('experiments','kicad'):(rt/sub).symlink_to(m/sub,target_is_directory=True)
  orig=scratch(rt,'ref');shutil.copyfile(parent,orig)
  baseline=drc(orig)
  trial=scratch(rt,'test')
  for name in ['N2','C4','N5']:
   b0=k.LoadBoard(str(parent));p=b0.FindFootprintByReference('U8001').FindPadByNumber(name)
   assert p.GetNetname()=='GND'
   xy=tuple(p.GetPosition())
   shutil.copyfile(parent,trial)
   rec=apply_copy5(trial,xy);raw=drc(trial)
   plus=signs(raw)-signs(baseline)
   diff=[r for r in raw['violations']if any(it['uuid']==via_id for it in r['items'])]
   assert len(diff)==sum(plus.values()) and not signs(baseline)-signs(raw)
   assert diff
   print(name,[(d['type'],[x['uuid'][:8]for x in d['items']])for d in diff],flush=True)
   rows.append(dict(site=name,xy_nm=xy,rejected=ordered(diff)))
 (root/'respinte.json').write_text(json.dumps(rows,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
if __name__=='__main__':test()
