"""Reapply inherited breaks with KiCad on the native candidate.
For each break, obtain the full partition of the affected nets incrementally.
All other pad groups come from the full native build. Check the digest from the
parent with the new, disjoint signal joins factored out, then restore each break.
"""
from check_c1643_banco import *
from collections import defaultdict
import hashlib,json,sys
r=read(W/'route.json')
p=ROOT/r['source']/NAME
q=ROOT/r['stage']/NAME
assert sha(p)==r['sha256'] and sha(q)==read(q.parent/'verifica.json')['sha256']
a,b=load(p),load(q)
before,after=islands(a),islands(b)
assert with_joins(before,a,r['joins'])==after
def digest(groups):
    return hashlib.sha256(json.dumps(sorted(sorted(g) for g in groups),separators=(',',':')).encode()).hexdigest()
def named(pad):
    return pad.GetParentFootprint().GetReference()+'.'+pad.GetNumber()
def pad(br,s):
    ref,num=s.split('.')
    return br.FindFootprintByReference(ref).FindPadByNumber(num)
signals={pad(a,x).GetNetname() for x,_ in r['joins']}
def index(br):
    return {uid(t):t for t in br.GetTracks()}
def keyset(br):
    return {uid(t) for t in br.GetTracks()}
old,now=index(a),index(b)
groups=defaultdict(set)
lands=defaultdict(dict)
for t in b.GetPads():
    if t.GetNetCode():lands[t.GetNetname()][uid(t)]=t
owners={k:n for n,v in lands.items() for k in v}
for group in after:
    net,={owners[k] for k in group}
    groups[net].add(group)
parent_lands=defaultdict(dict)
for t in a.GetPads():
    if t.GetNetCode():parent_lands[t.GetNetname()][uid(t)]=t
parent_groups=defaultdict(set)
for group in before:
    net,={owners[k]for k in group}
    parent_groups[net].add(group)
def query(br,net,lands=lands):
    conn=br.GetConnectivity()
    seen=set()
    rows=set()
    for i,t in lands[net].items():
        if i in seen:continue
        row=frozenset({i}|{uid(z) for z in conn.GetConnectedItems(t) if isinstance(z,pcb.PAD)})
        assert not row & seen and row<=lands[net].keys()
        seen.update(row)
        rows.add(row)
    assert seen==lands[net].keys()
    return rows
def full(br,base,table,keys):
    items=[table[k] for k in keys]
    assert all(not t.IsLocked() for t in items)
    for t in items:br.Remove(t)
    br.BuildConnectivity()
    cut=islands(br)
    for t in items:br.Add(t)
    assert islands(br)==base and keyset(br)==table.keys()
    return cut
def incremental(keys,b=b,now=now,after=after,lands=lands,groups=groups):
    affected={now[i].GetNetname() for i in keys}
    items=[now[i] for i in keys]
    assert all(not t.IsLocked() for t in items)
    result=after.copy()
    for t in items:b.Remove(t)
    for net in affected:
        result.difference_update(groups[net])
        result.update(query(b,net,lands))
    for t in items:b.Add(t)
    assert all(query(b,net,lands)==groups[net] for net in affected)
    return result
def full_check():
    b.BuildConnectivity()
    assert islands(b)==after and keyset(b)==now.keys()
pair_tests={}
def compare(name,keys,newkeys=None):
    if newkeys is None:newkeys=keys
    tag=(tuple(keys),tuple(newkeys))
    if tag in pair_tests:return dict(pair_tests[tag],name=name)
    if name.startswith(('parent','PHY')):
        previous=incremental(keys,a,old,before,parent_lands,parent_groups)
        result=incremental(newkeys)
        if len(pair_tests)%10==0:
            assert previous==full(a,before,old,keys) and result==full(b,after,now,newkeys)
    else:
        previous=full(a,before,old,keys)
        result=full(b,after,now,newkeys)
    expected=with_joins(previous,a,r['joins'])
    assert expected==result,(name,keys)
    pair_tests[tag]=dict(name=name,current=newkeys,previous=keys,groups=[len(previous),len(result)],
                expected=digest(expected),observed=digest(result),all_pads_match=True)
    return pair_tests[tag]
prior=read(p.parent/'local.json')
assert prior['sha256']==sha(p)
original=read(p.parent/'inherited.json')
cases=prior['touched']+prior['gains']+prior['retained']
# Published signatures include all previous cuts. Cache repeated sets of UUIDs.
cache={}
def inherited(case):
    keys=case['current']
    tag=tuple(sorted(keys))
    if tag not in cache:
        assert all(i in old and i in now for i in keys)
        nets={now[i].GetNetname() for i in keys}
        assert not nets&signals
        result=incremental(keys)
        # Reconstruct the parental partition before the independent signal joins.
        prior_groups=result-(after-before)
        prior_groups.update(before-after)
        assert after-before<=result and (prior_groups-(before-after))|(after-before)==result
        assert digest(prior_groups)==case['observed'],(case['name'],keys)
        if len(cache)%100==0:
            print('retested',len(cache),case['name'],flush=True)
            assert result==full(b,after,now,keys)
            full_check()
        cache[tag]=dict(previous=keys,current=keys,groups=[len(prior_groups),len(result)],
                        previous_observed=digest(prior_groups),observed=digest(result),all_pads_match=True)
    row=cache[tag]
    assert row['previous_observed']==case['observed']
    return dict(row,name=case['name'],expected=row['observed'])
phase=sys.argv[1]
assert phase in ('inherited','recent')
if phase=='inherited':
    history=[inherited(case) for case in original]
    retained=[inherited(case) for case in cases]
    full_check()
    save(q.parent/'inherited.json',history)
    save(W/'verified-breaks.json',dict(sha256=sha(q),retained=retained,distinct=len(cache)))
    print('Inherited OK',len(history),len(retained),len(cache),flush=True)
    sys.exit(0)
done=read(W/'verified-breaks.json')
assert done['sha256']==sha(q)
retained=done['retained']
history=read(q.parent/'inherited.json')
assert len(history)==len(original) and len(retained)==len(cases)
print('PHY checks',flush=True)
tests=prior['tests']
for trial in tests:
    cut=incremental(trial['removed'])
    if trial==tests[0]:assert cut==full(b,after,now,trial['removed'])
    for row in trial['results']:
        keys={uid(pad(b,x)) for x in row['pads']}
        assert any(keys<=g for g in cut)==row['connected']
paired=prior['paired']
for trial in paired:
    keys=trial['interrupted']
    compare('PHY',keys)
    data=incremental(keys)
    names={uid(p):named(p) for p in b.GetPads() if p.GetNetname()=='+1V0_PHY'}
    assert sorted(sorted(names[i] for i in g if i in names) for g in data if g&names.keys())==trial['after']
additions=prior['independent_stitches']
for trial in [[i] for i in additions]+[additions]:
    assert full(b,after,now,trial)==after
stitches=r['stitches']
assert set(stitches)=={k for k in now.keys()-old.keys() if now[k].GetNetname()=='GND'}
assert all(isinstance(now[k],pcb.PCB_VIA) for k in stitches)
additions=additions+stitches
for trial in [[i] for i in stitches]+[stitches,additions]:
    assert full(b,after,now,trial)==after
print('path breaks',flush=True)
prior_v=read(p.parent/'verifica.json')
for k in sorted(prior_v['resolved_vias']):
    row=compare('parent via '+k,[k])
    assert row['groups']==[len(before)+1,len(after)+1]
    retained.append(row)
for keys in prior_v['restored_by_cut']:
    retained.append(compare('parent '+' '.join(keys),keys))
route=read(p.parent/'percorso.json')
assert route['sha256']==sha(p)
for o in route['ordered_path']:
    k=o['uuid']

    comparison=compare('parent path '+k,[k])
    assert comparison['groups'][1]==len(after)+(o['interrupted']=='parent')
    retained.append(comparison)
assert islands(a)==before and keyset(a)==old.keys()
full_check()
print('local checks',flush=True)
touched=[]
edits=read(q.parent/'margini.json')['edits']
for key in sorted(old.keys()&now.keys()):
    if key in edits:
        touched.append(compare('retained '+key,[key]))
series=read(W/'series.json')
assert series.keys()==old.keys()-now.keys()
assert not series and old.keys()<now.keys()
declared={row[1] for row in read(W/'actions.json') if row[0] in ('ends','move')}
assert {case['current'][0][:8] for case in touched}==declared
assert {now[c['current'][0]].GetNetname() for c in touched}=={
    'EXP_GPIO1','LCD_DC','VDD_GPU','+1V1_LPDDR4','ETH_RESET_GPIO_N','LCD_RESET_N'}
for case in touched:
    assert case['groups'][0]-case['groups'][1]==len(r['joins'])
def key(prefix):
    obj,=[i for i in old if i.startswith(prefix)]
    return obj
dc_extension,=[i for i in now.keys()-old.keys() if now[i].GetNetname()=='LCD_DC']
assert now[dc_extension].GetLayer()==pcb.In4_Cu
# Both pieces must isolate the same LCD pads as the original.
for removal in ([dc_extension],[dc_extension,key('a003aed1')]):
    trial=compare('LCD_DC In4',[key('a003aed1')],removal)
    assert trial['groups']==[len(before)+1,len(after)+1]
    retained.append(trial)
for prefix in ['d5a0b455','791a0cbf','8dd98613']:
    retained.append(compare('terminal '+prefix,[key(prefix)]))
for ids in [('5870fa9c','ebd75c09'),('c0ff4c26','9f76b53f'),('22afe492','372af4fb'),
            ('f07bdac0','c5cc9ae9'),('7c8edfd0','a003aed1')]:
    group=[key(prefix)for prefix in ids]
    retained.append(compare('regional '+','.join(ids),group))
for ids in [('0d150b95','56f53978'),('750b7dbd','0d150b95','56f53978'),('7331b460',),('cbfbe394',)]:
    group=[next(k for k in old if k.startswith(prefix))for prefix in ids]
    retained.append(compare('rail '+','.join(ids),group))
saved_via_cuts={}
assert signals==set(r['resolutions'].values())
for key,net in sorted(r['resolutions'].items()):
    keep=[pair for pair in r['joins'] if pad(b,pair[0]).GetNetname()!=net]
    expected=with_joins(before,a,keep)
    assert len(keep)+1==len(r['joins'])
    observed=full(b,after,now,[key])
    assert observed==expected
    saved_via_cuts[key]=dict(net=net,kept=keep,expected=digest(expected),actual=digest(observed))
full_check()
save(q.parent/'local.json',dict(sha256=sha(q),touched=touched,gains=[],retained=retained,tests=tests,
        paired=paired,independent_stitches=additions,distinct_prior_cuts=done['distinct'],
        isolated_via_cuts=saved_via_cuts))
print('cuts',len(history),len(retained),len(touched),done['distinct'])
