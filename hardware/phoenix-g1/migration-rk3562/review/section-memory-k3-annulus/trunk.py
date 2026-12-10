"""Reinstate G8, then try repairing each interrupted rail island at its original width."""
import sys
import pcbnew as p
from coupons import ROOT,save,record
from verify import load,pads,island,uid,read
from replay import vector,compressed
from ground import connections
import ground
import f8

name=sys.argv[2]
dst=ROOT/name
source=ROOT/'f8-rail/phy-joint.kicad_pcb'
b=load(source)
parts=pads(b)
before={n:island(b,parts[n]) for n in ('U4.69','L403.2')}
tracks={uid(t):t for t in b.GetTracks()}
wide=read(ROOT/'rail-window.json')
gpath=wide['results'][0]['path']
eligible=[r['uuid'] for r in wide['ignored_stems']]
ground.WIN=(28550000,5150000,31720000,8250000)
f8.area=f8.box(ground.WIN)
assert all(not f8.area.Intersects(f8.box(r)) for r in ground.RESERVES.values())
def snap():
    return sorted((record(b,t) for t in [*b.GetTracks(),*b.GetPads()] if f8.area.Intersects(t.GetBoundingBox())),key=lambda t:t['uuid'])
removed=set()
for a,z in zip(gpath,gpath[1:]):
    trace=p.PCB_TRACK(b)
    trace.SetLayer(p.F_Cu)
    trace.SetStart(vector(a[:2]))
    trace.SetEnd(vector(z[:2]))
    trace.SetWidth(200000)
    for i in eligible:
        if trace.GetEffectiveShape(p.F_Cu).Collide(tracks[i].GetEffectiveShape(p.F_Cu),200000):
            removed.add(i)
assert removed and all(f8.area.Contains(tracks[i].GetBoundingBox()) for i in removed)
save(dst/'trunk-cut.json',dict(before=snap(),removed=sorted(removed),window_nm=ground.WIN))
for i in removed:
    b.Remove(tracks[i])
b.BuildConnectivity()
def lost(net):
    ids=before[net]-island(b,parts[net])
    return sorted(n for n,t in parts.items() if uid(t) in ids)
interrupted=lost('L403.2')
save(dst/'g8-plan.json',dict(before=snap(),path=gpath,net='GND',width=0.2))
f8.route(b,gpath,'GND','G8-to-other-return',200000)
assert uid(parts['U2.G8']) in island(b,parts['U4.69'])
def rail_pins():
    supplied=island(b,parts['L403.2'])
    return {n:uid(parts[n]) in supplied for n in ['U2.F8','U2.H5','U2.H8']}
attempts=[]
initial=rail_pins()
for pin in (['U2.H8','U2.H5','U2.F8'] if not name.endswith('rev') else ['U2.F8','U2.H5','U2.H8']):
    if rail_pins()[pin]:
        continue
    width={'U2.H5':350000,'U2.H8':300000,'U2.F8':200000}[pin]
    r=connections(b,parts[pin],width,6250,25000,supply='L403.2')
    r['path']=compressed(r['path']) if r['path'] else []
    attempts.append(dict(pin=pin,width_nm=width,**r))
    if r['contact'] is not None and r['path']:
        save(dst/(pin+'-rail-plan.json'),dict(before=snap(),path=r['path'],net='+1V1_LPDDR4',width_nm=width))
        f8.route(b,r['path'],'+1V1_LPDDR4','trunk-'+pin,width)
p.ZONE_FILLER(b).Fill(b.Zones())
file=dst/'phy-joint.kicad_pcb'
p.SaveBoard(str(file),b)
b=load(file)
parts=pads(b)
save(dst/'trunk.json',dict(cut_pad_names=interrupted,rail_before_repair=initial,rail_reload=rail_pins(),ground_G8=uid(parts['U2.G8']) in island(b,parts['U4.69']),attempts=attempts))
