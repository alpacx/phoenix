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
translation={45:69,42:74,60:75,41:76,56:78,55:77,54:82,63:82,9:25,27:85,10:24,11:23}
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
    # The new stitch on the existing C1603/C1604 trace supplies a second
    # return. Exercise the original failure separately and prove its only gain.
    if any(i.startswith('d522eecc') for i in oldids):
        assert not groups
        ids,_,lost,p0=interrupted(ROOT/r['source']/NAME,oldids)
        ids1,_,seen,p1=interrupted(q,repl)
        assert ids1==ids
        terminals=['C1603.2','C1604.2']
        nodes=[uid(pad(p0,t)) for t in terminals]
        assert frozenset(nodes) in lost
        before=with_joins(lost,p0,r['joins'])
        assert seen==with_joins(before,p0,[['C1603.2','U4.69']])
        assert seen==base[q][0]
        gains.append(dict(test=len(branch),removed=ids,terminals=terminals,
                          groups=[len(before),len(seen)],other_groups_unchanged=True))
        repl+=created(83)
        groups=[83]
    if groups:translated.append(dict(test=len(branch),name=prior['name'],series=groups))
    compare(prior['name'],oldids,repl)
prior_count=len(branch)
assert (prior_count,len(translated))==(111,20) and len(gains)==2
runs={6:[12,16,17,18,19,20,21,92],7:[13,26],8:[14,15],9:[25],10:[24],11:[23],
      27:[85,36,39],28:[35],29:[32,34],33:[],41:[64,76],42:[65,74],43:[66,79,81],
      44:[68,80],45:[69],46:[72],47:[73],54:[82],55:[77],56:[78],59:[71],60:[70,75],63:[],84:[91],89:[90]}
assert set(runs)=={i for i,op in enumerate(actions) if op[0]=='remove'}
def recut(label,*indices):
    oldids=[]
    newids=[]
    for j in indices:
        oldids+=actions[j][2].split()
        for k in runs[j]:
            assert actions[k][:2]==['track',actions[j][1]]
            newids+=created(k)
    if 6 in indices:
        # Removing the copper alone now leaves the ring of 2fb9b84a touching
        # the 1E1/1F1 island. Validate that gain and then cut the barrel too.
        ids,_,lost,p0=interrupted(ROOT/r['source']/NAME,oldids)
        ids1,_,seen,p1=interrupted(q,newids)
        terminals=['U1.1E1','U1.1F1']
        assert frozenset(uid(pad(p0,t)) for t in terminals) in lost
        before=with_joins(lost,p0,r['joins'])
        assert seen==with_joins(before,p0,[['U1.1F1','U4.69']])
        gains.append(dict(name=label,previous=ids,current=ids1,terminals=terminals,
                          groups=[len(before),len(seen)],other_groups_unchanged=True))
        oldids.append('2fb9b84a')
        newids.append('2fb9b84a')
    compare(label,oldids,newids)
for j in runs:
    if j in (29,33,54,63):continue
    recut(actions[j][1]+' '+str(j),j)
recut('J3 GPIO1 both ends of I2 edit',54,63)
recut('U2.U12 front and In2',29,33)
for k in ('2fb9b84a','f22be0fe','223282e4','b2c28fe8','00edbe7f','30910c81','40b10549',
          'af7c9405','526226bb','0e9c2f3d','32de36ad','792b476e','4ec7bfb5','60e673d9'):
    compare('via '+k,[k])
for label,ids in [('DDR and D0',[10,11,28]),('LCD CS and CLK',[7,8]),('CPU power and ground',[6,9]),
                  ('R2101 both branches and +3V3',[41,55,56]),('MISO and TX',[42,44,60]),
                  ('GPIO1 at CPU and J3',[27,54,63]),('GPIO0 and GPIO1',[27,43,54,63]),
                  ('CS0 and SPI CLK',[46,47,59,84,89]),('U2.U12 and D0',[28,29,33])]:
    recut(label,*ids)
for j in (58,83):
    compare('GND stitch '+str(j),[],created(j))
compare('Local GND vias',['2fb9b84a','526226bb'],['2fb9b84a','526226bb']+created(58)+created(83))
compare('U2.U12 on F',['517a224a'],created(32))
compare('U2.U12 on In2',['8aa3f14c']+actions[33][2].split(),created(34))
compare('C1608 ground',['14c9dfd6'],created(12))
compare('U1.J3 ground',['5fc44300'],created(16))
compare('C1603/C1604 bypass single',[],['d522eecc'])
compare('C1603/C1604 bypass and bb71abbf',[],['d522eecc','bb71abbf'])
for path,board in copies.items():
    board.BuildConnectivity()
    assert state(board)==base[path]
save(q.parent/'tagli.json',dict(sha256=sha(q),tests=tests,compared_to_parent=paired,touched=branch,inherited_count=prior_count,replaced_branches=translated,additional_ground_returns=gains))
