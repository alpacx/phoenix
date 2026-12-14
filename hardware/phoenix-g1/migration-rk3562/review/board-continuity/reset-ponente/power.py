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
translation={18:19}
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
assert (prior_count,len(translated))==(166,1)
assert all(e['all_pads_match'] for e in previous['touched'])
runs={1:[2],3:[4],10:[11],13:[14,15],18:[19],21:[22],23:[24],
      26:[27,28],29:[33],38:[39,40,41],42:[43],46:[47]}
assert set(runs)=={i for i,op in enumerate(actions) if op[0]=='remove'}
def recut(label,*indices):
    oldids=[]
    newids=[]
    for j in indices:
        oldids+=actions[j][2].split()
        for k in runs[j]:
            assert actions[k][:2]==['track',actions[j][1]]
            newids+=created(k)
    compare(label,oldids,newids)
for j in runs:recut(actions[j][1]+' '+str(j),j)
for k in ('b74636bc','a6c339cd','8f440928','3018483e','ceec5abc','955839f9','b14584d3',
          '11f16c28','d4db1853','882ceaa9','4327882d'):
    compare('via '+k,[k])
for label,ids in [('TXCLK and DDR',[1,3]),('Wi-Fi feedback and return',[18,21,23]),
                  ('Wi-Fi control and CS1',[10,13]),('IO and SYS rails',[26,46]),
                  ('Wi-Fi bus and power',[10,13,18,21,23,26,46]),
                  ('C516 both pads and config',[29,38,42])]:
    recut(label,*ids)
compare('GND stitch 35',[],created(35))
compare('R2203 and adjacent Wi-Fi returns',['a6c339cd','3018483e'],['a6c339cd','3018483e']+created(35))
compare('PHY supply F wide',['ef47ce2b'],created(39)+created(41))
compare('PHY supply F narrow',['b76cef83','20324956'],created(40))
compare('PHY supply F wide and other via',['ef47ce2b','d4db1853'],created(39)+created(41)+['d4db1853'])
compare('PHY supply F narrow and other via',['b76cef83','20324956','11f16c28'],created(40)+['11f16c28'])
compare('PHY both vias and C516 ground',['11f16c28','d4db1853','882ceaa9'])
compare('CS1 In2',['4345368f','2b8ee449'],created(14))
compare('CS1 F',actions[13][2].split()[2:],created(15))
compare('IO F',['61aea5c4'],created(27))
compare('IO B',['8ca914b2'],created(28))
compare('IO B upstream',['994946ee'])
compare('Wi-Fi B control',['83d68f26'])
compare('ETH_TXCLK at R506',['fa723200','f306beed'],created(2)[1:])
compare('ETH_TXCLK at U1',['5079ab44','9d35b26b','f1644682'],created(2)[:1])
for path,board in copies.items():
    board.BuildConnectivity()
    assert state(board)==base[path]
save(q.parent/'tagli.json',dict(sha256=sha(q),tests=tests,compared_to_parent=paired,touched=branch,inherited_count=prior_count,replaced_branches=translated,additional_ground_returns=gains))
