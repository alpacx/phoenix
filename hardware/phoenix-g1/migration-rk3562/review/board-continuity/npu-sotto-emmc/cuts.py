"""Break the parallel supply transitions and the MDI protection taps on reloaded copies, restoring each cut before the next."""
from check_c1643_banco import *
r=read(W/'route.json')
q=ROOT/r['stage']/NAME
def pad(b,label):
    ref,num=label.split('.')
    return b.FindFootprintByReference(ref).FindPadByNumber(num)
# Reuse one isolated copy of each file. Rebuild connectivity and require the
# original partition and all UUIDs before and after each individual experiment.
copies={path:load(path) for path in (q,ROOT/r['source']/NAME)}
# Keep object handles from the original read to avoid re-serialising every
# unrelated UUID for every individual selection. After each restoration the
# full UUID set and pad partition are read back from KiCad independently.
index={path:{uid(t):t for t in b.GetTracks()} for path,b in copies.items()}
def state(b):
    return islands(b),{uid(t) for t in b.GetTracks()}
base={path:state(b) for path,b in copies.items()}
def restore(path,removed):
    b=copies[path]
    for o in removed:b.Add(o)
    # Native incremental connectivity is checked here. All cuts below use a full rebuild.
    assert state(b)==base[path]
tests=[]
def cut(prefixes,checks):
    b=copies[q]
    keys=[]
    items=dict(index[q])
    removed=[]
    for key in prefixes:
        i,=[k for k in items if k.startswith(key)]
        obj=items.pop(i)
        assert uid(obj)==i
        keys.append(uid(obj))
        b.Remove(obj)
        removed.append(obj)
    b.BuildConnectivity()
    obs=[]
    for group in checks:
        x,y,expected=group
        a,c=pad(b,x),pad(b,y)
        assert a.GetNetname()==c.GetNetname()
        connected=uid(c) in {uid(it) for it in b.GetConnectivity().GetConnectedItems(a)}
        print(keys[0][:8],len(keys),x,y,connected,flush=True)
        assert connected==expected,(prefixes,x,y,connected,expected)
        obs.append(dict(pads=[x,y],connected=connected))
    restore(q,removed)
    tests.append(dict(removed=sorted(keys),results=obs))
import sys,hashlib,json
job=sys.argv[1]
assert job in ("prior","local")
if job=="local":
    for x,y,tap,ids in [('C515.1','U5.11','C516.1',['11f16c28','d4db1853']),
                        ('L501.2','U5.3','C512.1',['8ee66fc4','c668e769'])]:
        for subset in [ids[:1],ids[1:],ids]:
            cut(subset,[(x,y,len(subset)==1),(tap,y,True)])
    cut(['6736d79c'],[('C515.1','U5.40',False),('C515.1','U5.11',True),('U5.11','C516.1',True)])
    for signal,n,padname in [('ETH_MDI0_P',1,'J2.P2'),('ETH_MDI0_N',2,'J2.P3')]:
        b=copies[q]
        key='U22.'+str(n)
        terminal=pad(b,key).GetPosition()
        t,=[o for o in b.GetTracks() if o.GetNetname()==signal and terminal in [o.GetStart(),o.GetEnd()]]
        cut([uid(t)],[(key,padname,False),('U5.'+str(n),padname,True)])
    ids=['ef325adf','e080ef91']
    for subset in [ids[:1],ids[1:],ids]:
        cut(subset,[('L501.2','U5.8',len(subset)==1),('L501.2','C513.1',len(subset)==1),('L501.2','C522.1',len(subset)==1),
                    ('C513.1','C522.1',True),('U5.38','C522.1',True),('L501.2','U5.38',len(subset)==1),
                    ('C513.1','U5.8',len(subset)==1),('U5.3','C512.1',True)])
    for signal,n,padname in [('ETH_MDI1_P',4,'J2.P4'),('ETH_MDI1_N',5,'J2.P7')]:
        b=copies[q]
        v,=[o for o in b.GetTracks() if isinstance(o,pcb.PCB_VIA) and o.GetNetname()==signal and o.FlashLayer(pcb.B_Cu)]
        key='U22.'+str(n)
        phy='U5.'+str(n)
        cut([uid(v)],[(key,padname,False),(phy,padname,True),(key,phy,False)])
        terminal=pad(b,padname).GetPosition()
        t,=[o for o in b.GetTracks() if o.GetNetname()==signal and terminal in [o.GetStart(),o.GetEnd()]]
        # Select a break outside the actual plated jack pad.
        k=130 if n==4 else 85
        cut([str(uuid5(NAMESPACE_URL,'phoenix/rk3562/mdi1-sud/'+str(k)+'/1'))],
            [(key,padname,False),(phy,padname,False),(key,phy,True)])
# Compare the full native pad partition with the parent after each cut.
def interrupted(path,keys):
    b=copies[path]
    items=dict(index[path])
    removed=[]
    selected=[]
    for short in keys:
        i,=[k for k in items if k.startswith(short)]
        v=items.pop(i)
        assert uid(v)==i
        assert not v.IsLocked()
        selected.append(uid(v))
        b.Remove(v)
        removed.append(v)
    b.BuildConnectivity()
    d={uid(o):o.GetParentFootprint().GetReference()+'.'+o.GetNumber() for o in b.GetPads() if o.GetNetname()=='+1V0_PHY'}
    parts=islands(b)
    names=sorted(sorted(d[k] for k in group if k in d) for group in parts if any(k in d for k in group))
    restore(path,removed)
    return selected,names,parts,b
paired=[]
if job=="local":
    left=['8ee66fc4','c668e769']
    right=['ef325adf','e080ef91']
    for keys in [left,right,left+right]:
        ids,part,previous,a=interrupted(ROOT/r['source']/NAME,keys)
        ids2,now,current,b=interrupted(q,keys)
        assert ids==ids2 and now==part
        assert with_joins(previous,a,r['joins'])==current
        paired.append(dict(interrupted=ids,before=part,after=now,all_pads_match=True))
actions=read(W/'actions.json')
def created(j):
    prefix='phoenix/rk3562/'+r['stage']+'/'+str(j)
    if actions[j][0]=='via':return [str(uuid5(NAMESPACE_URL,prefix))]
    assert actions[j][0]=='track'
    return [str(uuid5(NAMESPACE_URL,prefix+'/'+str(k))) for k in range(len(actions[j][-1])-1)]
p=ROOT/r['source']/NAME
assert sha(p)==r['sha256'] and sha(q)==read(q.parent/'verifica.json')['sha256']
assert with_joins(base[p][0],copies[p],r['joins'])==base[q][0]
series=read(W/'series.json')
assert set(series)==set(index[p])-set(index[q])
names={uid(t):t.GetParentFootprint().GetReference()+'.'+t.GetNumber() for t in copies[p].GetPads()}
def groups_hash(parts):
    return hashlib.sha256(json.dumps(sorted(sorted(g) for g in parts),separators=(',',':')).encode()).hexdigest()
def by_id(i):
    if i not in series:return [i]
    return [k for j in series[i] for k in created(j)]
def marker(t):
    return [len(t),groups_hash([t]),sorted(names[i] for i in t) if len(t)<32 else []]
# The new link lands at the two capacitor terminals. A fault on the old
# route may isolate the regulator or the BGA from one of those terminals.
# In that case the link must still join the physical tap islands, only.
taps=r["taps"]
assert taps==[['C434.1','C1623.1']]
assert with_joins(base[p][0],copies[p],taps)==base[q][0]
cache={}
def compare(label,keys,replacements=None):
    if replacements is None and tuple(keys) in cache:
        return dict(cache[tuple(keys)],name=label)
    before_ids,_,previous,a=interrupted(p,keys)
    second=([k for i in before_ids for k in by_id(i)] if replacements is None else replacements)
    ids,_,current,b=interrupted(q,second)
    expected=with_joins(previous,a,taps)
    by_terminals=with_joins(previous,a,r['joins'])
    if expected!=by_terminals:
        assert any(index[p][i].GetNetname()=='VDD_NPU' for i in before_ids)
    v=dict(name=label,previous=before_ids,current=ids,groups=[len(previous),len(current)],
           expected=groups_hash(expected),observed=groups_hash(current),all_pads_match=expected==current)
    if by_terminals!=expected:
        v.update(joined_at=taps,terminal_prediction=groups_hash(by_terminals))
    if current!=expected:
        # A fault can leave more pads connected when the adjacent ends now overlap.
        # Prove inclusion for each individual source group and forbid new shorts.
        owner={i:j for j,g in enumerate(current) for i in g}
        intact={i:j for j,g in enumerate(base[q][0]) for i in g}
        assert set(owner)==set(intact)=={i for g in expected for i in g}
        assert all(len({owner[i] for i in g})==1 for g in expected),(label,keys,second)
        assert all(len({intact[i] for i in g})==1 for g in current)
        assert len(current)<len(expected)
        v.update(retained_all_groups=True,merged=sorted(marker(g) for g in expected-current),
                 preserved=sorted(marker(g) for g in current-expected))
    if replacements is None:cache[tuple(keys)]=v
    print(job,label,len(previous),len(current),expected==current,flush=True)
    return v
if job=='prior':
    previous=read(p.parent/'inherited.json')
    assert len(previous)==481
    rows=[compare(x['name'],x['current']) for x in previous]
    save(q.parent/'inherited.json',rows)
if job=='local':
    previous=read(p.parent/'local.json')
    routes=read(p.parent/'verifica.json')
    assert len(previous['tests'])==len(tests)==16
    assert len(previous['paired'])==len(paired)==3
    assert len(previous['touched'])==354 and len(previous['gains'])==12
    assert len(previous['retained'])==186
    assert previous['sha256']==sha(p)
    assert len(routes['restored_by_cut'])==9
    touched=[]
    for j,row in enumerate(actions):
        if row[0] in ('move','ends','functional','external'):
            touched.append(compare(row[1],[row[1]]))
        if row[0]=='remove':
            touched.append(compare('series '+row[2],row[2].split()))
        if row[0]=='track' and row[1]=='GND' and not any(j in seq for seq in series.values()):
            touched.append(compare('additional ground '+str(j),[],created(j)))
    retained=[compare(x['name'],x['current']) for x in previous['touched']+previous['gains']+previous['retained']]
    retained.extend(compare('P14 '+str(j),keys) for j,keys in enumerate(routes['restored_by_cut']))
    route=read(p.parent/'percorso.json')
    assert route['sha256']==sha(p)
    assert len(route['ordered_path'])==56
    for row in route['ordered_path']:
        k=row['uuid']
        trial=compare('P14 entire path '+k,[k])
        assert trial['all_pads_match'] and trial['groups'][1]==len(base[q][0])+(row['interrupted']=='parent')
        retained.append(trial)
    assert len(retained)==617
    # Extra plane stitches must not be necessary to preserve an old join.
    additions=[k for j,op in enumerate(actions) if op[:2]==['via','GND'] for k in created(j)]
    assert len(additions)==3
    for subset in [[k] for k in additions]+[additions]:
        ids,_,after,_=interrupted(q,subset)
        assert base[q][0]==after
    
    save(q.parent/'local.json',dict(sha256=sha(q),touched=[x for x in touched if x['all_pads_match']],
         gains=[x for x in touched if not x['all_pads_match']],retained=retained,tests=tests,paired=paired,independent_stitches=additions))
