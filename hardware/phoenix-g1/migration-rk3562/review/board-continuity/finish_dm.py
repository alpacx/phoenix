"""Recheck both USB orientations and the crossover of CC1 and D− on the saved board."""
from math import dist
import re
from uuid import NAMESPACE_URL, uuid5
from finish import metrology
from dm import build
from dmreturns import metric
from check_board import *

def xy(obj):
    return tuple(value/1e6 for value in obj)

def main():
    before=W/'b6'/NAME
    path=build()
    a,b=load(before),load(path)
    joins=[('J1.A7','U9.2')]
    assert islands(b)==with_joins(islands(a),a,joins)
    old,new=[records(f.read_text()) for f in (before,path)]
    delta={k for k in old.keys()|new.keys() if old.get(k)!=new.get(k)}
    # All deleted records are the replaced CC1 stubs. The reused barrel
    # retains its position, drill and entire padstack.
    reused='d5d839da-4629-4e4a-ad53-45b094688677'
    assert old[reused].replace('"USB_CC1"','"USB_DM"')==new[reused]
    for k in delta & old.keys()-{reused}:
        assert k not in new and old[k].startswith('\t(segment') and '(net "USB_CC1")' in old[k]
    ts={uid(t):t for t in b.GetTracks()}
    via_id=str(uuid5(NAMESPACE_URL,'phoenix/board-continuity/new-cc1'))
    segments=[]
    for k in sorted(delta & new.keys()-{reused,via_id}):
        t=ts[k]
        assert isinstance(t,pcb.PCB_TRACK) and not isinstance(t,pcb.PCB_VIA)
        assert t.GetNetname() in ['USB_CC1','USB_DM']
        segments.append((k,t.GetNetname(),t.GetLayerName(),t.GetWidth()/1e6,xy(t.GetStart()),xy(t.GetEnd())))
    barrels=[(reused,(9.3,17),(9.3,17),'USB_DM'),(via_id,None,(11.3,21.5),'USB_CC1')]
    sig=Counter(map(signature,read(before.with_suffix('.drc.json'))['violations']))
    raw=drc(path)
    result=check_joins(raw,sig,281)
    result['open_nets']=len({re.search(r'\[([^]]+)\]',item['items'][0]['description']).group(1) for item in raw['unconnected_items']})
    result['references']=metric(a,b,before,path)
    result['geometry']=metrology(before,path,b,segments,barrels)
    prev=read(P/'layout-c1612-r1503.json')['verified_pairs']
    inherited=read(W/'combined.json')['joins']+read(W/'b6.json')['joins']
    selector=project('selector')
    write_combined_layout(P/'runs/pmic-image-ldo-c468'/NAME,path,S/NAME,selector)
    restored=[('J1.A5','U9.4'),('U9.4','U6.2'),('J1.B7','U9.2'),('J1.B6','U9.1')]
    check_connectivity(load(selector),prev+inherited+joins+restored)
    result['selector']=dict(**check_joins(drc(selector),sig,281),previous=len(prev),private_pairs=len(inherited)+len(joins),selector_pairs=4,local_pairs=restored,sha256=sha(selector))
    for ext in ('.kicad_dru','.kicad_pro'):
        assert sha(path.with_suffix(ext))==sha(before.with_suffix(ext))==sha(selector.with_suffix(ext))
    grounds=[(xy(t.GetPosition()),uid(t)) for t in ts.values() if isinstance(t,pcb.PCB_VIA) and t.GetNetname()=='GND']
    result['return_pth']={}
    for site in [(7.05,19.435),(8.635,20.26),(9.3,17),(11.3,21.5)]:
        distance,pos,k=min((dist(site,pos),pos,k) for pos,k in grounds)
        result['return_pth'][str(site)]=dict(nearest_ground_via=k,xy=pos,distance_mm=distance)
    result.update(native_layout_pairs=native_pairs(b,prev),native_private_pairs=native_pairs(b,inherited+joins),parent_sha256=sha(before),pcb_sha256=sha(path),groups_before=len(islands(a)),groups_after=len(islands(b)),
                  joins=joins,changed_objects={k:{'before':old.get(k),'after':new.get(k)} for k in sorted(delta)})
    (W/'dm.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')

if __name__=='__main__':
    main()
