"""Reapply inherited breaks with KiCad on the native candidate.
For each break, obtain the full partition of the affected nets incrementally.
All other pad groups come from the full native build. Check the digest from the
parent with the DQ5_A link factored out, then restore each break.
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
    if name.startswith(('parent','PHY','retained ','assembly ','neighbour ')):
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
        result=incremental(keys)
        if nets&signals:
            # Check inherited cuts on the newly joined net independently.
            # Replay the cut independently in the parent and merge only DQ5_A.
            prior_groups=incremental(keys,a,old,before,parent_lands,parent_groups)
            assert result==with_joins(prior_groups,a,r['joins']),(case['name'],keys)
        else:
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
if sys.argv[1]=="target":
    for key in sorted(old.keys()&read(q.parent/"margini.json")["edits"].keys()):compare("retained "+key,[key])
    for case in cases:
        if case["name"]=="regional 14a78141,0ebc02c7":inherited(case)
    full_check()
    save(q.parent/"target.json",dict(sha256=sha(q),individual=list(pair_tests.values()),regional=list(cache.values())))
    sys.exit(0)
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
edits=read(q.parent/'margini.json')['edits']
touched=[]
for key in sorted(old.keys()&edits.keys()):
    touched.append(compare('retained '+key,[key]))
full_check()
save(q.parent/'touched.json',touched)
print('retained',len(touched))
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
print('path breaks',flush=True)
prior_v=read(p.parent/'verifica.json')
for k in sorted(set(prior_v['resolved_vias'])|set(prior.get('isolated_via_cuts',{}))):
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
new_vias={i:t.GetNetname() for i,t in now.items() if i not in old and isinstance(t,pcb.PCB_VIA)}
assert list(new_vias.values())==['LPDDR4_DQ5_A']
def exact(prefix):
    k,=[i for i in old if i.startswith(prefix)]
    return k
for pair in [('14a78141','0ebc02c7'),('9b6ca162','4ef2b8ab'),('e95f10f0','cfd1a510'),('398d9e3f','d7baf347'),('5f3bf7fa','5eef249a'),('26b80793','b733fddf')]:
    keys=list(map(exact,pair))
    retained.append(compare('neighbour '+','.join(pair),keys))
# Round ends overlap across seven short jogs. Two launches lie inside via annuli.
windows=[['ccc8b17e','d1d10734','b8dc2daf','603cfe5d','7a530664','62b93d94','11e6b6ab'],
         ['b2928aed','a1e6df36'],['6e3df959','f4dec3b1']]
overlap={i for row in windows for i in row[:7 if len(row)==7 else 1]}
path=[]
for i,t in now.items():
    if i in old or t.GetNetname()!='LPDDR4_DQ5_A':continue
    short=i[:8] in overlap
    expected=after if short else before
    assert incremental([i])==expected,i
    if short:
        assert full(b,after,now,[i])==after
        assert t.GetLength() < (76200 if i[:8] in windows[0] else 225000)
    path.append(dict(uuid=i,interrupted='overlap' if short else 'parent'))
assert sum(o['interrupted']=='overlap' for o in path)==9
regional=[]
for row in windows:
    keys=[next(o['uuid'] for o in path if o['uuid'].startswith(k)) for k in row]
    assert full(b,after,now,keys)==before
    regional.append(keys)
save(q.parent/'percorso.json',dict(sha256=sha(q),ordered_path=path,restored_by_cut=regional))
saved_via_cuts={}
for key,net in sorted(dict(r['resolutions'],**new_vias).items()):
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
