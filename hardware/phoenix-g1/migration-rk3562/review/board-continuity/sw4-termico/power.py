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
# Keep every individual fault already compared by the parent. There is
# no translation of a previous cut to different objects in this change.
translated=[]
gains=[]
for prior in previous['touched']:
    oldids=prior['current']
    assert all(i in index[q] for i in oldids)
    compare(prior['name'],oldids)
prior_count=len(branch)
assert prior_count==len(previous['touched'])==367
assert all(e['all_pads_match'] for e in previous['touched'])
assert {t['name'] for t in previous['additional_ground_returns']}=={'4fbdd3f1','b9b1ce89','a2fec0d7','1ab8478e'}
for prior in previous['additional_ground_returns']:
    compare('retained '+prior['name'],prior['removed'])
    assert branch[-1]['groups'][0]==prior['groups'][1]
# Removing an isolated stroke may now leave one additional connection.
# Compare the complete partition to the old one plus that connection.
# Then remove both supports below to require the original failure.
enhanced={'22adbd94':('C484.2','U4.69'),'5d69ddd7':('C485.1','C425.1'),
          'c224632a':('C412.2','U4.69'),'df74c3a4':('L405.2','C2301.1')}
def improvement(k):
    src=ROOT/r['source']/NAME
    ids,_,lost,p0=interrupted(src,[k])
    ids1,_,seen,_=interrupted(q,[k])
    assert ids==ids1
    x,y=enhanced[k]
    once=with_joins(lost,p0,r['joins'])
    expected=with_joins(once,p0,[[x,y]])
    print('improved',k,x,y,len(once),len(seen),expected==seen,flush=True)
    assert expected==seen and len(once)==len(seen)+1
    gains.append(dict(name=k,removed=ids,terminals=[x],joined_to=y,groups=[len(once),len(seen)],
                 other_groups_unchanged=True))
for k in enhanced:improvement(k)
# Verify a full split of SW4 and no other split for each side and the PTH.
sw4=[]
for label,ids in [('pin side',created(49)),('barrel',created(23)),('inductor side',created(50))]:
    keys,_,seen,_=interrupted(q,ids)
    assert seen==base[ROOT/r['source']/NAME][0]
    sw4.append(dict(cut=label,removed=keys,partitions=len(seen),exact_parent_partition=True))
# Both GND paths are real. With both returns interrupted the two caps
# remain together. The original C435 terminal then loses its own via.
selected,_,seen,bd=interrupted(q,['642e8e9e']+created(30))
terminals=[['C435.2'],['C469.2','C481.2']]
assert all(frozenset(uid(pad(bd,k)) for k in group) in seen for group in terminals)
assert with_joins(seen,bd,[[g[0],'U4.69'] for g in terminals])==base[q][0]
ground_fault=dict(removed=selected,isolated=terminals,groups=len(seen),no_other_loss=True)
examined=set()
for op in actions:
    if op[0] in ('ends','move','functional') and op[1] not in enhanced and op[1] not in examined:
        compare(op[2]+' '+op[1],[op[1]])
        examined.add(op[1])
# Compare the failure of every replaced branch with the original partition.
for j,k in [(47,48),(64,65),(67,68),(69,70),(72,73),(74,75),(82,60)]:
    compare('group'+str(j),actions[j][2].split(),created(k))
compare('NPU complete',actions[83][2].split(),created(51)+created(52))
compare('NPU C434',['7872b2c5','f1ba8460'],created(51))
compare('NPU C444',['590e011b','fa669457','d857135d','2cd965be','341bba74','8db61eeb'],created(52))
compare('C484 plus',['a57a6004'],created(57))
compare('C469 ground',['4cb9c673','a945154c','c89073d8','f4a7d095'],created(66))
compare('C469 C481 ground',['4cb9c673','a945154c','c89073d8','f4a7d095','271a02a1','fb94295c','cd7aab4a'],created(71)+created(66))
compare('C410 R411 ground',['32e4042f','a58de702'],created(59))
compare('R410 plus',['fd478281','4275cf2a'],created(61))
compare('new return',[],created(30))
compare('C484 ground',['1505ef02','648136d3'],created(56)+created(76))
compare('C425 parallel 0',[],created(58))
compare('C425 parallel 1',[],created(77)+created(78)+created(79))
compare('C425 isolates',['bd980877','41e0e270','a57a6004'],created(58)+created(77)+created(78)+created(79)+['41e0e270'])
compare('L405 feeds',['3e3c8ceb','fe3c99bb'])
compare('L405 feed 1',['3e3c8ceb'])
compare('L405 pair F',['7aa94848','72c8689e'])
compare('L405 via F',['fe3c99bb','72c8689e'])
compare('L405 F capacitor',['7dbcbdf3','0a8adee0','d34e5620'])
compare('PWRON shoulder',['cc7c3fe8','fc569869'])
compare('C425 both inputs',['bd980877','41e0e270'],created(58)+['41e0e270'])
compare('C485 stop',['92c4d0e1','5d69ddd7','8ff928aa'])
compare('C412 stop',['c224632a'],['c224632a','6ff5167f'])
compare('L405 stop',['df74c3a4','58d2b85f'])
compare('C444 GND',['51480986'],created(54)+['01ff3a77'])
compare('C434 GND',['ad2cd6c1','1a3b0f9b','99a9e011','3f784acb'],created(53)+created(55)+['53f28c82'])
compare('C434 dual GND',[],['53f28c82'])
compare('C444 GND tap',[],['01ff3a77'])
compare('C434 53',[],created(53))
compare('C444 54',[],created(54))
compare('C484 double ground',['22adbd94','32e4042f','a58de702'],['22adbd94']+created(56)+created(76)+created(59))
compare('C485 92',['92c4d0e1'])
compare('C485 8f',['8ff928aa'])
compare('L405 58d',['58d2b85f'])
compare('C412 other',['6ff5167f'])
tie=created(58)+created(77)+created(78)+created(79)
compare('C481 first',['7fd6844b','d39e0321','e9fd3fbb','a57a6004','bd980877','d498a2a7','e370d732'],created(63)+created(57)+['e370d732']+created(61))
compare('remove spine',['bd980877','d498a2a7','a57a6004','7fd6844b','d39e0321','e9fd3fbb','fd478281','4275cf2a'],created(63)+created(61)+created(57)+tie)
compare('U4 common',['bd980877','d498a2a7','a57a6004','7fd6844b','d39e0321','e9fd3fbb','fd478281','4275cf2a'],created(63)+created(61)+created(57)+['e370d732'])
compare('C466 legacy',['9c7b6980'],created(76)+['9c7b6980'])
compare('C462 GND bank',['1a3b0f9b','99a9e011','3f784acb'],created(55))
compare('both PWRON',['bc1ced10','7654c1da'])
compare('R410+481 dual',['e370d732','41e0e270'],['e370d732','41e0e270']+created(58))
for path,board in copies.items():
    board.BuildConnectivity()
    assert state(board)==base[path]
save(q.parent/'tagli.json',dict(sha256=sha(q),tests=tests,compared_to_parent=paired,touched=branch,inherited_count=prior_count,replaced_branches=translated,additional_ground_returns=gains,SW4=sw4,ground_double_cut=ground_fault))
