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
left=['8ee66fc4','c668e769']
right=['ef325adf','e080ef91']
for keys in [left,right,left+right]:
    ids,part,previous,a=interrupted(ROOT/r['source']/NAME,keys)
    ids2,now,current,b=interrupted(q,keys)
    assert ids==ids2 and now==part
    assert with_joins(previous,a,r['joins'])==current
    paired.append(dict(interrupted=ids,before=part,after=now,all_pads_match=True))
branch=[]
actions=read(W/'actions.json')
def created(j):
    prefix='phoenix/rk3562/'+r['stage']+'/'+str(j)
    if actions[j][0]=='via':return [str(uuid5(NAMESPACE_URL,prefix))]
    assert actions[j][0]=='track'
    return [str(uuid5(NAMESPACE_URL,prefix+'/'+str(k))) for k in range(len(actions[j][-1])-1)]
def compare(label,keys,replace=None):
    if replace is None:second=keys
    else:second=replace
    ids,_,previous,a=interrupted(ROOT/r['source']/NAME,keys)
    ids2,_,current,b=interrupted(q,second)
    expected=with_joins(previous,a,r['joins'])
    print('cut',label,len(previous),len(current),expected==current,flush=True)
    assert expected==current,label
    branch.append(dict(name=label,previous=ids,current=ids2,groups=[len(previous),len(current)],all_pads_match=True))
previous=read(ROOT/r['source']/'tagli.json')
assert previous['sha256']==r['sha256']
# Preserve every pad partition under the registered disconnections. A removed
# conductor is replaced only by its successor on the same net and layer.
translated=[]
gains=[]
removed={i:k for k,op in enumerate(actions) if op[0]=='remove' for i in op[2].split()}
translation={j:j+1 for j,op in enumerate(actions) if op[0]=='remove'}
assert all(actions[k][:2]==['track',actions[j][1]] for j,k in translation.items())
for prior in previous['touched']:
    oldids=prior['current']
    repl=[]
    groups=[]
    for i in oldids:
        j=removed.get(i[:8])
        if j==None:
            repl.append(i)
        else:
            k=translation[j]
            source=index[ROOT/r['source']/NAME][i]
            dest=index[q][created(k)[0]]
            assert source.GetNetname()==dest.GetNetname() and source.GetLayer()==dest.GetLayer()
            if k not in groups:groups.append(k)
    for k in groups:repl.extend(created(k))
    if groups:translated.append(dict(test=len(branch),name=prior['name'],series=groups))
    compare(prior['name'],oldids,repl)
prior_count=len(branch)
assert prior_count==len(previous['touched'])>=210
assert all(e['all_pads_match'] for e in previous['touched'])
# Compare each edited conductor and each replaced series independently.
for j,k in translation.items():
    oldids=actions[j][2].split()
    ids=created(k)
    for i in oldids:
        src,=[t for u,t in index[ROOT/r['source']/NAME].items() if u.startswith(i)]
        assert all(index[q][v].GetNetname()==src.GetNetname() and index[q][v].GetLayer()==src.GetLayer() and
                   index[q][v].GetWidth()>=src.GetWidth() for v in ids)
    compare('series '+actions[j][1]+' '+oldids[0],oldids,ids)
# The C1606 ground now sits close enough to the original barrel to keep
# a direct return. The C1629 supply arm also meets C1630. In each case
# check the exact added terminal first, then interrupt the additional
# copper and reproduce the original failure on the same pair of boards.
gained={'4fbdd3f1':('C1606.2','U4.69',['e5fb3420'],['e5fb3420']),
        'b9b1ce89':('C1606.2','U4.69',['e5fb3420'],['e5fb3420']),
        'a2fec0d7':('C1630.1','U1.1M11',['3b3aa4db'],created(142))}
def extra_cut(i):
    name=i[:8]
    leaf,common,prior,edited=gained[name]
    ids,_,lost,p0=interrupted(ROOT/r['source']/NAME,[i])
    ids1,_,seen,p1=interrupted(q,[i])
    assert ids==ids1
    assert frozenset([uid(pad(p0,leaf))]) in lost
    before=with_joins(lost,p0,r['joins'])
    assert seen==with_joins(before,p0,[[leaf,common]])==base[q][0]
    gains.append(dict(name=name,removed=ids,terminals=[leaf],joined_to=common,
                groups=[len(before),len(seen)],other_groups_unchanged=True))
    compare(leaf+' '+name+' both supports',[i]+prior,[i]+edited)
examined={tuple(k['current']) for k in branch}
for op in actions:
    if op[0] in ('ends','move','functional'):
        i,=[u for u in index[q] if u.startswith(op[1])]
        if (i,) not in examined:
            if i[:8] in gained:extra_cut(i)
            else:compare(op[2]+' '+i[:8],[i])
            examined.add((i,))
assert {row['name'] for row in gains}==set(gained)
# Exercise the new shoulder with the main 300 um launch, and the two
# anchors of the split ground path under RESET. Cutting the old shared
# stem alone isolates both pads. The new R12 branch survives independently.
# A dedicated extension leads into the two preserved 800 um strokes.
# Removing either original terminal on its own must leave the same contact.
# Check the full feed interruption as well as each new free span.
for j,op in enumerate(actions):
    if op[0]=='track' and op[1]=='VDD_CPU' and j==181:
        assert op[3]==800 and len(created(j))==2
        isolated=['1375adb5','08a0f68f','3b1f257f']
        compare('C1606 all live approaches',isolated,created(187)+created(j)+['08a0f68f','3b1f257f'])
        # The second span is shorter than the diameter. Adjacent round
        # caps keep this contact alive even after a single bypass cut.
        import math
        start,bend,end=op[-1]
        assert math.dist(start,bend)>800>math.dist(bend,end)
        first,last=created(j)
        compare('C1606 live extension 0',isolated,[first])
        compare('C1606 live extension 1 overlapping caps',[],[last])
        compare('C1606 both extensions',isolated,[first,last])
compare('L9 L10 complete' ,['874e1ae4'],created(134)+created(179))
compare('1R12 and 1P11 arms',['1ab8478e','df46d2aa'],['1ab8478e']+created(164))
def split_return():
    stem='1ab8478e'
    ids,_,lost,p0=interrupted(ROOT/r['source']/NAME,[stem])
    ids1,_,seen,p1=interrupted(q,[stem])
    assert ids==ids1
    u,v=[uid(pad(p0,key)) for key in ('U1.1P11','U1.1R12')]
    two=frozenset((u,v))
    assert two in lost
    before=with_joins(lost,p0,r['joins'])
    separated=(before-{two})|{frozenset([u]),frozenset([v])}
    assert seen==with_joins(separated,p0,[['U1.1R12','U4.69']])
    gains.append(dict(name=stem,removed=ids,terminals=['U1.1R12'],joined_to='U4.69',
                  isolated=['U1.1P11'],groups=[len(before),len(seen)],other_groups_unchanged=True))
split_return()
compare('PMU ground supply returns',['7c5975a5','11aef815','24b494d6'])
for keys in (['eee09f13','6f8696a2'],['6f8696a2','e9c0372d'],['1e7042c6','fc677e6e','03648d1d'],
             ['3f542a59','bad51cba'],['5ae63cb2','00029b97'],['b18a4eed','3f542a59']):
    compare('bank '+' '.join(keys),keys)
for path,board in copies.items():
    board.BuildConnectivity()
    assert state(board)==base[path]
save(q.parent/'tagli.json',dict(sha256=sha(q),tests=tests,compared_to_parent=paired,touched=branch,inherited_count=prior_count,replaced_branches=translated,additional_ground_returns=gains))
