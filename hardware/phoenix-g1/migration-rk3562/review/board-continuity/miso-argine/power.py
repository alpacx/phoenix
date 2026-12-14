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
# Recut the same branches. For replaced portions cut all of the new series
# between the retained terminals, preserving old objects outside the edit.
substitutions={}
for j,op in enumerate(actions):
    if op[0]!='remove':continue
    assert actions[j+1][:2]==['track',op[1]]
    new=created(j+1)
    if j==23:new+=created(22)+created(25)
    for k in op[2].split():
        assert k not in substitutions
        substitutions[k]=new
translated=[]
for prior in previous['touched']:
    route=list(dict.fromkeys(uid2 for key in prior['current'] for uid2 in substitutions.get(key[:8],[key])))
    if prior['name']=='GND 27':route+=created(60)
    if route!=prior['current']:translated.append(prior['name'])
    compare(prior['name'],prior['current'],route)
prior_count=len(branch)
assert prior_count==48 and len(translated)==5
moved=set()
for j,op in enumerate(actions):
    if op[0] in ('move','functional') and op[1] not in moved:
        compare(op[2]+' '+op[1],[op[1]])
        moved.add(op[1])
    if op[0]=='remove':
        compare(op[1]+' '+str(j+1),op[2].split(),substitutions[op[2].split()[0]])
compare('J3.37 and GPIO0',['526226bb','40b10549'])
compare('MOSI and CS0',['03648d1d','ef2d147b'])
compare('UART TX with J3.37',['526226bb','30910c81'])
compare('R1506 primary via',['82489833'])
compare('R1506 second via',['7947e20b'])
compare('R1506 primary arm',[],['2d21bb2a'])
compare('R1506 second arm',[],created(60))
compare('R1506 second arm absent, 7947 open', ['7947e20b'], ['7947e20b']+created(60))
compare('Both ends, old copper only',['82489833','7ba46204'])
compare('R1506 and C1613',['82489833','3f542a59'])
compare('Both ends of old ground bridge',['82489833','7ba46204'],['82489833','7ba46204']+created(22))
compare('TP11 and SPI',['42dc6bbf','ef2d147b','03648d1d'],created(12)+['ef2d147b','03648d1d'])
compare('Both R2101 signal branches',['7d42709f','9e32510d'],created(50)+created(54))
compare('SDA and IO at R2101',['7d42709f','86243476'],created(50)+created(52))
for j in [17,22]:
    # Only the new board has this via. Its removal must not break an existing pad group.
    compare('Stitch '+str(j),[],created(j))
for path,board in copies.items():
    board.BuildConnectivity()
    assert state(board)==base[path]
save(q.parent/'tagli.json',dict(sha256=sha(q),tests=tests,compared_to_parent=paired,touched=branch,inherited_count=prior_count,replaced_branches=translated))
