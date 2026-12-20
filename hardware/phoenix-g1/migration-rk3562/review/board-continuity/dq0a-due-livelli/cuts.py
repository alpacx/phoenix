"""Reapply inherited breaks with KiCad on the native candidate.
For each break, obtain the full partition of the affected nets incrementally.
All other pad groups come from the full native build. Check the digest from the
parent with the new connection factored out, then restore each break.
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
            # Replay the cut independently in the parent and merge only the declared endpoints.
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
additions=prior['independent_stitches']+r['ground_vias']
assert len(set(additions))==len(additions)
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
for keys in route['restored_by_cut']:
    test=compare('parent group '+','.join(keys),keys)
    assert test['groups']==[len(before)+1,len(after)+1]
    retained.append(test)
for o in route['ordered_path']:
    k=o['uuid']

    comparison=compare('parent path '+k,[k])
    assert comparison['groups'][1]==len(after)+(o['interrupted']=='parent')
    retained.append(comparison)
assert islands(a)==before and keyset(a)==old.keys()
full_check()
print('local checks',flush=True)
new_vias={i:t.GetNetname() for i,t in now.items() if i not in old and isinstance(t,pcb.PCB_VIA)}
assert new_vias=={i:'LPDDR4_DM0_A' for i in r['signal_vias']}|{i:'GND' for i in r['ground_vias']}
assert len(signals)==len(r['joins'])==1
def exact(prefix):
    k,=[i for i in old if i.startswith(prefix)]
    return k
path=[]
assert {k for chain in r['chain'] for k in chain}=={k for k, in r['cuts']}
for row in r['legs']:
    net,side,rad,strokes,ends=row
    for i in strokes:
        assert now[i].GetNetname()==net and b.GetLayerName(now[i].GetLayer())==side
        assert incremental([i])==before
        path.append(dict(uuid=i,interrupted='parent',net=net,layer=side))
    if ends[-1] in r['signal_vias']:
        assert incremental([ends[-1]])==before
        path.append(dict(uuid=ends[-1],interrupted='parent',net=net,layer='via'))
assert len(path)==len(r['cuts'])
gains=[]
# The two isolated ends of DQ0_B remain independent of this route.
pending=exact('dcc7a183')
def attached():
    return sorted(named(x) for x in b.GetConnectivity().GetConnectedItems(now[pending]) if isinstance(x,pcb.PAD))
assert attached()==['U1.B22']
for key in r['pending']['vias']+r['pending']['inner']:
    witness=compare('retained DQ0_B '+key,[key])
    assert witness['groups']==[len(before),len(after)]
    b.Remove(now[key])
    assert not attached()
    b.Add(now[key])
    assert attached()==['U1.B22']
    retained.append(witness)
extra=set(r['signal_vias']+r['transfer'])
# The new rear branch of DM0 replaces the CPU end of its old In3 route.
# Each individual interruption must have the effect of breaking the old barrel.
for k in sorted(extra):
    assert now[k].GetNetname()=='LPDDR4_DM0_A'
    gains.append(compare('retained DM0 '+k,[exact('16e15de3')],[k]))
    assert gains[-1]['groups']==[len(before)+1,len(after)+1]
for key,added in r['splits'].items():
    extra.update(added)
    assert all(now[k].GetNetname()==old[key].GetNetname() and now[k].GetWidth()==old[key].GetWidth() and now[k].GetLayer()==old[key].GetLayer() for k in added)
    gains.append(compare('retained split '+key,[key],[key]+added))
    for k in added:
        test=compare('retained part '+k,[key],[k])
        gains.append(test)
assert {row['uuid'] for row in path}==now.keys()-old.keys()-extra-set(r['ground_vias'])
save(q.parent/'percorso.json',dict(sha256=sha(q),ordered_path=path,restored_by_cut=r['cuts']))
saved_via_cuts={}
pending_via_cuts={}
for key,net in dict(r['resolutions'],**new_vias).items():
    if key in r['ground_vias']:
        assert net=='GND' and full(b,after,now,[key])==after
        continue
    if net=='LPDDR4_DM0_A':
        assert key in r['signal_vias'] and len(full(b,after,now,[key]))==len(after)+1
        continue
    assert net in signals
    observed=full(b,after,now,[key])
    assert observed==before
    saved_via_cuts[key]=dict(net=net,kept=[],expected=digest(before),actual=digest(observed))
for key in r['pending']['vias']:
    assert full(b,after,now,[key])==after
    pending_via_cuts[key]=dict(terminal='U1.B22',pending=pending,net='LPDDR4_DQ0_B',kept=r['joins'],expected=digest(after),actual=digest(after))
full_check()
save(q.parent/'local.json',dict(sha256=sha(q),touched=touched,gains=gains,retained=retained,tests=tests,
        paired=paired,independent_stitches=additions,distinct_prior_cuts=done['distinct'],
        isolated_via_cuts=saved_via_cuts,pending_via_cuts=pending_via_cuts))
print('cuts',len(history),len(retained),len(touched),done['distinct'])
