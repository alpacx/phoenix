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
# Compare every previously checked fault, including the four additional
# return paths on the PMIC and the three independent SW4 openings.
translated=[]
gains=[]
for prior in previous['touched']:
    oldids=prior['current']
    assert all(i in index[q] for i in oldids)
    compare(prior['name'],oldids)
prior_count=len(branch)
assert prior_count==len(previous['touched'])==444
assert all(e['all_pads_match'] for e in previous['touched'])
assert {t['name'] for t in previous['additional_ground_returns']}=={'22adbd94','5d69ddd7','c224632a','df74c3a4'}
for prior in previous['additional_ground_returns']:
    compare('retained '+prior['name'],prior['removed'])
    assert branch[-1]['groups'][0]==prior['groups'][1]
for prior in previous['SW4']:
    compare('SW4 '+prior['cut'],prior['removed'])
    assert branch[-1]['groups'][0]==prior['partitions']
compare('PMIC north ground double cut',previous['ground_double_cut']['removed'])
assert branch[-1]['groups'][0]==previous['ground_double_cut']['groups']
for k in ('37e6fb0f','afb4c3cc','da15b030','87d4510c','76eb27f4'):
    compare(k,[k])
for j in (11,13,15,17,19,21):
    compare(actions[j][1]+' '+str(j),actions[j][2].split(),created(j+1))
pull=actions[26][2].split()
compare('R8002 VCCQ F',pull,created(24))
compare('R8002 VCCQ via',pull,created(9))
compare('R8002 VCCQ B overlap',[],created(25))
compare('R8002 VCCQ full',pull,created(25)+created(9)+created(24))
compare('VCCQ M4 on both sides',actions[17][2].split()+actions[15][2].split(),created(18)+created(16))
compare('VCCQ via and pull-up',['37e6fb0f']+pull,['37e6fb0f']+created(24))
compare('VCCQ M4 and pull-up',['76eb27f4']+pull,['76eb27f4']+created(24))
compare('M4 N4',['bded5af3'])
compare('VCCQ supply side',['4db859fd'])
compare('VCCQ far side',['19878b0b'])
compare('VCCQ fork',['19878b0b','4db859fd'])
compare('VCCQ 3-way',['19878b0b','4db859fd']+pull,['19878b0b','4db859fd']+created(25))
compare('RESET tee',['d1b8701c'])
compare('3V3 output',['593c9f97'])
compare('PWM feed',['e50f5770'])
# Remove the three consecutive parts of the new connection separately.
closures=[]
for key,ids in [('M5 escape',created(10)),('command barrel',created(6)),('pull-up',created(23))]:
    selected,_,seen,_=interrupted(q,ids)
    assert seen==base[ROOT/r['source']/NAME][0]
    closures.append(dict(name=key,removed=selected,groups=len(seen),exact_parent_partition=True))
for path,board in copies.items():
    board.BuildConnectivity()
    assert state(board)==base[path]
save(q.parent/'tagli.json',dict(sha256=sha(q),tests=tests,compared_to_parent=paired,touched=branch,inherited_count=prior_count,
    replaced_branches=translated,additional_ground_returns=gains,closures=closures))
