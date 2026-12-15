"""Measure the RX trace and interrupt every single element, one at a time."""
from rx_path import *
r=read(W/'route.json')
src=ROOT/r['source']/NAME
dst=ROOT/r['stage']/NAME
assert sha(src)==r['sha256'] and sha(dst)==read(dst.parent/'verifica.json')['sha256']
a,b=load(src),load(dst)
before,after=islands(a),islands(b)
assert r['joins']==r['taps']==[['U1.Y25','J3.26']]
assert with_joins(before,a,r['joins'])==after
assert not any(t.GetNetname()==signal for t in a.GetTracks())
path=ordered(b)
assert ordered(load(ROOT/'overlay'/NAME))==path
items={uid(t):t for t in b.GetTracks()}
vias={row['uuid'] for row in path if 'via' in row}
assert vias=={k for cut in r['cuts'] for k in cut} and len(vias)==5
totals,widths=Counter(),Counter()
breaks=set()
for row in path:
    key=row['uuid']
    if key not in vias:
        totals[row['layer']]+=row['length_um']
        widths[row['width_um']]+=row['length_um']
    t=items[key]
    b.Remove(t)
    b.BuildConnectivity()
    obs=islands(b)
    if obs==before:
        breaks.add(key)
        row['interrupted']='parent'
    else:
        assert obs==after and key not in vias,(key,len(obs))
        row['interrupted']='still_joined'
    b.Add(t)
    assert islands(b)==after
b.BuildConnectivity()
assert islands(b)==after and {uid(t) for t in b.GetTracks()}==items.keys()
assert ordered(b)==[{k:v for k,v in row.items() if k!='interrupted'} for row in path]
assert 34000<sum(totals.values())<34400 and 0<widths[76.5]<11000
assert vias<=breaks and len(breaks)==48
save(dst.parent/'percorso.json',dict(sha256=sha(dst),parent=sha(src),ordered_path=path,
    length_um_by_layer=dict(totals),length_um_by_width=dict(widths),length_um=sum(totals.values()),
    width_floor_um=76.5,via_diameter_and_drill_um=[450,200],single_interruptions_restore_parent=len(breaks),
    still_joined=len(path)-len(breaks),all_restored=True,selector_identical=True))
print('EXP_UART_RX',len(breaks),len(path),dict(totals),dict(widths),flush=True)
