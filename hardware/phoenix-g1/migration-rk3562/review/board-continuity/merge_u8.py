from check_board import *
from drc_objects import markers, details, counts_by_net
from finish import metrology

def verify_stage(before, path, joins, inherited):
    a,b=load(before),load(path)
    assert islands(b)==with_joins(islands(a),a,joins)
    old=drc(before)
    new=drc(path)
    prior=markers(old,'violations')
    sig=Counter(map(signature,old['violations']))
    with zipfile.ZipFile(W/'prior.zip') as archive:
        adopted=json.loads(archive.read('adopted/signatures.json'))
    assert sig==Counter((kind,level,tuple(map(tuple,items))) for kind,level,items in adopted) and sum(sig.values())==121
    n0,n1=[counts_by_net(markers(v,'unconnected_items')) for v in (old,new)]
    closed=Counter(a.FindFootprintByReference(s.split('.')[0]).FindPadByNumber(s.split('.')[1]).GetNetname() for s,_ in joins)
    assert n0-n1==closed and not n1-n0
    report=check_joins(new,sig,sum(n1.values()))
    prev=read(P/'layout-c1612-r1503.json')['verified_pairs']
    local=inherited+joins
    sel=project('selector')
    write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,path,S/NAME,sel)
    check_connectivity(load(sel),prev+local)
    sr=drc(sel)
    assert counts_by_net(markers(sr,'unconnected_items'))==n1
    assert all(sha(f.with_suffix(e))==sha((W/'adopted'/NAME).with_suffix(e)) for f in (before,path,sel) for e in ('.kicad_pro','.kicad_dru'))
    assert all(old[k]==new[k]==sr[k] for k in ('ignored_checks','schematic_parity','included_severities'))
    return dict(**report,parent_sha256=sha(before),pcb_sha256=sha(path),rules_sha256=sha(path.with_suffix('.kicad_dru')),project_sha256=sha(path.with_suffix('.kicad_pro')),closed_by_net=closed,open_nets=len(n1),joins=joins,groups_before=len(islands(a)),groups_after=len(islands(b)),native_layout_pairs=native_pairs(b,prev),native_private_pairs=native_pairs(b,local),selector=dict(**check_joins(sr,sig,sum(n1.values())),sha256=sha(sel),selector_pairs=4),drc_objects=dict(added=details(markers(new,'violations')-prior),removed=details(prior-markers(new,'violations'))))

def inherited():
    return sum([read(W/(n+'.json'))['joins'] for n in ('combined','b6','dm')],[])

def xy(pos):
    return tuple(x/1e6 for x in pos)

def main():
    before=project('ritorno')
    original=W/'adopted'/NAME
    donor=W/'u8-input.kicad_pcb'
    assert sha(original)==INPUTS['adopted'] and sha(before)=='80f282e78e51881560f03f9274536011d29f126a381c428b8a7ee454a2656b03'
    assert sha(donor)=='459abe1529c811790326d10a6a9af3f67dd7ab84e4767f658052e3ab4c1fbed1'
    path=project('u8-tx2')
    moved=write_combined_layout(original,donor,before,path)
    assert moved==['C603','C604','U8']
    joins=[('U8.1','C603.2'),('U8.2','C604.2')]
    a,b=load(before),load(path)
    source,target,base,after=[records(p.read_text()) for p in (original,donor,before,path)]
    def changed(x,y):return {k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)}
    keys=changed(source,target)
    assert keys.isdisjoint(changed(source,base)) and keys==changed(base,after)
    assert all(target.get(k)==after.get(k) for k in keys)
    report=verify_stage(before,path,joins,inherited())
    planes={}
    seg=[]; vias=[]
    prior={uid(t):t for t in a.GetTracks()}
    for obj in b.GetTracks():
        k=uid(obj)
        if k not in keys: continue
        if isinstance(obj,pcb.PCB_VIA):
            vias.append((k,xy(prior[k].GetPosition()) if k in prior else None,xy(obj.GetPosition()),obj.GetNetname()))
        else:seg.append((k,obj.GetNetname(),obj.GetLayerName(),obj.GetWidth()/1e6,xy(obj.GetStart()),xy(obj.GetEnd())))
    for l in (pcb.In1_Cu,pcb.In4_Cu):
        assert edges(a,l)==edges(b,l)
        pl=reference(b,l)
        fresh=[]
        for t in b.GetTracks():
            if uid(t) not in keys: continue
            via=isinstance(t,pcb.PCB_VIA)
            if not via and l!=pcb.In4_Cu:continue
            shape=pcb.SHAPE_POLY_SET()
            t.TransformShapeToPolygon(shape,l if via else t.GetLayer(),0,25,pcb.ERROR_OUTSIDE)
            shape.BooleanSubtract(pl)
            assert not shape.Area(),uid(t)
            fresh.append(uid(t))
        planes[b.GetLayerName(l)]=dict(changed_edges=0,fully_covered=fresh)
    assert base['4751da88-8168-4c21-a4b9-3351ee296646']==after['4751da88-8168-4c21-a4b9-3351ee296646']
    geometry=metrology(before,path,b,sorted(seg),sorted(vias),barrel_uuids=True)
    report.update(donor_sha256=sha(donor),adopted_sha256=sha(original),planes=planes,moved=moved,delta_ids=sorted(keys),geometry=geometry,ground_pairs=native_pairs(b,[('U8.3','U4.69'),('U8.8','U4.69')]))
    (path.parent/'verifica.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':main()
