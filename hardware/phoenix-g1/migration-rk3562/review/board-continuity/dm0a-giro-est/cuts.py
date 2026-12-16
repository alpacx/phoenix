"""Reapply inherited breaks with KiCad on the native candidate.
For each break, obtain the full partition of the affected nets incrementally.
All other pad groups come from the full native build. Check the digest from the
parent with the DM0_A link factored out, then restore each break.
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
            # Replay the cut independently in the parent and merge only DM0_A.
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
assert set(stitches)=={k for k in now.keys()-old.keys() if isinstance(now[k],pcb.PCB_VIA) and now[k].GetNetname()=='GND'}
assert all(isinstance(now[k],pcb.PCB_VIA) for k in stitches)
additions=additions+stitches
for trial in [[i] for i in stitches]+[stitches,additions]:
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
touched=[]
edits=read(q.parent/'margini.json')['edits']
for key in sorted(old.keys()&now.keys()):
    if key in edits:
        touched.append(compare('retained '+key,[key]))
series=read(W/'series.json')
assert series.keys()==old.keys()-now.keys()
assert not series and old.keys()<now.keys()
declared={row[1] for row in read(W/'actions.json') if row[0] in ('ends','move','external','functional')}
assert {case['current'][0][:8] for case in touched}==declared
assert {now[c['current'][0]].GetNetname() for c in touched}=={
        '+1V8_SYS','GND','EMMC_3V3','EMMC_IO_1V8','EMMC_RESET_N','EXP_GPIO1','EXP_GPIO2',
        'LPDDR4_CKE0_B','LPDDR4_CS0N_A','LPDDR4_DQ14_A','LPDDR4_DQ2_A','LPDDR4_DQ6_A','LPDDR4_DQ8_A'}
for case in touched:
    assert case['groups'][0]-case['groups'][1]==len(r['joins'])
def key(prefix):
    obj,=[i for i in old if i.startswith(prefix)]
    return obj
for ids in [('7f361536','ffaac5bc'),('e35fb16f','6aa45a94'),('e35fb16f','700e4964'),
            ('b92ba753','943a174c'),('437cf2a8','1e14e766'),('fb3f9932','07167974')]:
    group=[key(prefix)for prefix in ids]
    retained.append(compare('regional '+','.join(ids),group))
for ids in [('0d150b95','56f53978'),('750b7dbd','0d150b95','56f53978'),('7331b460',),('cbfbe394',)]:
    group=[next(k for k in old if k.startswith(prefix))for prefix in ids]
    retained.append(compare('rail '+','.join(ids),group))

grown=set()
def expansion(block):
    path=[]
    for i in block:
        more=r['extensions'].get(i,[])
        path.extend(more+[i] if i in r['prefixes'] else [i]+more)
    return path
for first,segments in sorted(r['extensions'].items()):
    assert first in old and first in edits and segments
    assert not grown.intersection(segments)
    retained.append(compare('assembly '+first,[first],expansion([first])))
    grown.update(segments)
for seq in [('e726412e','91397992'),('91397992','e98c6b9b'),('e98c6b9b','f14ad676'),
            ('e726412e','f14ad676'),('b8deed8c','11cab8e5'),('874aeffc','2b1977f8'),
            ('feabeb12','2b1977f8'),('9012613b','77814065'),('9012613b','10511434'),
            ('9012613b','a376d3db'),('45cc55a9','6a758a7f')]:
    group=[key(short) for short in seq]
    retained.append(compare('regional '+','.join(seq),group,expansion(group)))
new_vias={i:n for n,spec in r['routes'].items() for i in spec['bridges']}
assert all(isinstance(now[i],pcb.PCB_VIA) and now[i].GetNetname()==n for i,n in new_vias.items())
assert set(stitches)|grown|set(new_vias)|{i for group in r['cuts'] for i in group}==now.keys()-old.keys()
for shorts in [('32dc96ad','bff434b3'),('d71ca58b','bff434b3'),('e1b9d9ad','bba6d9b1'),
               ('36814186','056ee33c'),('dcb7d9da','2fb9b84a'),('fe63f3d4','ca2468ee'),
               ('7f26b1e5','f22be0fe'),('d0850378','1f4f1f38'),('4ec7bfb5','51b5157b'),
               ('b7d1ba43','af71aba4'),('51b5157b','37e99e82'),('d522eecc','2fb9b84a')]:
    group=[key(short) for short in shorts]
    retained.append(compare('neighbour '+','.join(shorts),group))
# Check cuts through the old A6 branch alone and with the relocated ground
# trace interrupted. The inherited cases also cover the former stitch cuts.
for prefix in ('434f3aaa','f32752b5','3b25ac06'):
    k=key(prefix)
    retained.append(compare('A6 isolated '+k,[k]))
    retained.append(compare('A6 with C1618 '+k,[k,key('91397992')]))
bridge,=r['cuts'][0]
assert full(b,after,now,[bridge])==before
assert set(signals)=={'LPDDR4_DM0_A'} and not new_vias and len(r['resolutions'])==2
for seq in [('487d86a6','41af15b8'),('487d86a6','640dbac4'),('cfd1a510','cb90a86b'),
            ('e95f10f0','cb90a86b'),('325f27ba','3d4e4bff'),('556fea14','bd8c9d9a'),
            ('a6169965','a3efc9ee'),('0f3bef74','f37d5f58'),('baf4822a','e4721390'),
            ('090d6f11','2fd7295f'),('82312c2d','e94d6ad0'),('a6784e23','aa21fb13'),
            ('b4541b45','2d06ad3a'),('3c3e9f42','1353e987'),('9b13976e','d3e9d497'),
            ('0bbacb37','5b157c5f'),('4375e095','4d87a10f'),('e0d5114c','511dd541'),
            ('930cc71f','43f97655'),('5eef249a','b0bb8e0d')]:
    group=[key(short) for short in seq]
    retained.append(compare('fanout '+','.join(seq),group,expansion(group)))

chain='4dfab911 7dba2aed ad908735 b4541b45 2d06ad3a f51b6f4c 8a6b992f a335b234'.split()
for j in range(len(chain)):
    for end in range(j+1,min(len(chain),j+4)+1):
        group=list(map(key,chain[j:end]))
        retained.append(compare('contiguous '+','.join(chain[j:end]),group,expansion(group)))
for seq in [('0b0dfff1','58bfd875'),('0b0dfff1','83b571a0'),('58bfd875','83b571a0'),
            ('61d269ff','1fe93cd2'),('61d269ff','06fd04cb'),('06fd04cb','58bfd875'),
            ('e5ca278b','4c919376'),('0830b420','ac4fb661'),('0a4b85f5','ac4fb661'),
            ('826f86d8','ce7883cd'),('ce7883cd','11e03bbc'),('281d4f37','2b1b4e0d'),
            ('369afd5e','d2409daa'),('5e7d876c','d2409daa'),('a9a2845b','9fb70e81'),
            ('3985b794','c80b8a7f'),('09465119','8a45b2a2'),('4c919376','ecd1eb3d'),
            ('4c919376','f865401a'),('e5ca278b','85460914'),('e5ca278b','d0a27d21'),
            ('b1caf2d6','c4a4510d'),('d1b8701c','62682b76'),('f0d26390','60157777')]:
    group=[key(short) for short in seq]
    retained.append(compare('neighbour '+','.join(seq),group,expansion(group)))
for chain in ['97022549 bcf049e0 5172c649 bcc63eb6 c6c871f5 a9a2845b 9fb70e81 4dd0373f',
              'f0d26390 e2daf1e6 a7b69f70 0851c646 60157777',
              '4b15c89d aaf1f472 61d269ff 83b571a0 58bfd875 0b0dfff1']:
    seq=chain.split()
    for j in range(len(seq)):
        for end in range(j+1,min(len(seq),j+4)+1):
            group=list(map(key,seq[j:end]))
            retained.append(compare('neighbour '+','.join(seq[j:end]),group,expansion(group)))
for seq in [('693eb4c1','3a3b9432'),('3870d838','3a3b9432'),('3870d838','693eb4c1'),
            ('693eb4c1','3a3b9432','3870d838')]:
    group=[key(short) for short in seq]
    retained.append(compare('neighbour '+','.join(seq),group,expansion(group)))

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
