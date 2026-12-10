"""Private, UUID-scoped cut, restoration and inverse delta on C1612+R1503."""
from collections import Counter
import math
import shutil
import sys
import uuid

import pcbnew as pcb

import replay as cad
import coupon

PARENT = '4e8eba02401be437e80eefbef3ddaaa52706314a8b79b5234975de19c225c8e2'
COMBINED = 'fd0a71f9207c4aec83f1d4b9e5ab0295f40932769d67fed0a6921b36b6db85aa'
PWM = '7aa3cff4-dac5-4612-a6f0-a547e9eb32a9'
VIA = 'd7baf347-468c-4a15-8a04-e4e06c162af4'
OLD = [
    'ffcf738a-f506-4792-94df-f722719bded8', '89dab87c-982d-46bf-bdbf-3daad1a0ba46',
    '67f7980f-a38f-4f42-823a-ed0eda3565d1', '40249448-16de-4f18-b66a-e9a7eff55b47',
    '5f2b67a0-9a3c-4914-ba99-9758f731fa85', 'df48f224-8f23-4840-a83e-f19a4156c49e',
    'e8419f64-33ec-4a3a-b0e4-266cce561878', '77b081d0-83f8-431d-8176-1eb988f066b3',
    '53535aa0-ff55-4a98-9cc7-bad4ee403056']
SITE = (35.5, 12.75)
PADS = ('U8001.A3','R8001.2','U1.J25','R1801.1','U1.L1')
LINKS = [(PADS[0],PADS[1]), (PADS[3],PADS[4])]
WINDOW = (33.70,11.55,36.25,17.10)

def segments(name, net, layer, vertices):
    rows = {}
    for i, (start,end) in enumerate(zip(vertices,vertices[1:])):
        key = str(uuid.uuid5(uuid.NAMESPACE_URL,f'phoenix/section-storage/d0-pwm/{name}/{i}'))
        rows[key] = (f'\t(segment\n\t\t(start {start[0]} {start[1]})\n'
                     f'\t\t(end {end[0]} {end[1]})\n\t\t(width 0.2)\n\t\t(layer "{layer}")\n'
                     f'\t\t(net "{net}")\n\t\t(uuid "{key}")\n\t)\n')
    return rows

long_pwm = segments('pwm','LCD_BL_PWM','F.Cu',[(35.1,11.7),(34.925,12.35),(34.925,13.15),(35.2,16.4)])
pwm = segments('short-return','LCD_BL_PWM','F.Cu',[(35.1,11.7),(34.925,12.35),(34.925,13.15),
    (35.15,13.375),(35.15,14.05),(35.2,16.4)])
back = segments('launch','EMMC_D0','B.Cu',[(35.75,12.25),(35.75,12.5),SITE])
inner = segments('inner','EMMC_D0','In2.Cu',[SITE,(36.1,12.1)])

def path(name):
    return cad.root/name/cad.source.name

def inventory(board):
    box = pcb.BOX2I(cad.point(*WINDOW[:2]), cad.point(WINDOW[2]-WINDOW[0],WINDOW[3]-WINDOW[1]))
    items = list(board.GetTracks()) + [p for f in board.GetFootprints() for p in f.Pads()]
    result = []
    for item in items:
        if item.GetBoundingBox().Intersects(box) or cad.uid(item) in (PWM,VIA,*OLD) or (
            isinstance(item,pcb.PAD) and item.GetParentFootprint().GetReference()+'.'+item.GetNumber() in PADS):
            row = cad.geometry(board,item)
            row['copper_layers'] = [board.GetLayerName(l) for l in coupon.layers if item.IsOnLayer(l)]
            if isinstance(item,pcb.PAD):
                row['layer'] = board.GetLayerName(item.GetParentFootprint().GetLayer())
            result.append(row)
    return sorted(result,key=lambda r:r['uuid'])

def prepare(name):
    assert cad.sha(cad.source)==PARENT and cad.sha(path('prior'))==COMBINED
    parent = cad.records(cad.source.read_text())
    via = parent[VIA].replace('(at 34.2 16.6)','(at 35.5 12.75)')
    assert via != parent[VIA]
    cases = {
        'cut-pwm': ('',[PWM],{}),
        'long-pwm': ('cut-pwm',[],long_pwm),
        'long-cut-d0': ('long-pwm',OLD+[VIA],{}),
        'long-d0': ('long-cut-d0',[],back|inner|{VIA:via}),
        'pwm': ('cut-pwm',[],pwm),
        'pwm-usb': ('prior',[PWM],pwm),
        'cut-d0': ('pwm',OLD+[VIA],{}),
        'd0': ('cut-d0',[],back|inner|{VIA:via}),
        'usb': ('prior',[PWM,VIA,*OLD],pwm|back|inner|{VIA:via}),
        'rollback': ('d0',[*pwm,*back,*inner,VIA], {k:parent[k] for k in [PWM,VIA,*OLD]}),
    }
    source,remove,add = cases[name]
    source,out = path(source),path(name)
    out.parent.mkdir()
    for file in ('fp-lib-table','phy-joint.kicad_pro','phy-joint.kicad_dru'):
        shutil.copyfile(source.parent/file,out.parent/file)
    board = cad.load(source)
    raw = source.read_text()
    objects = cad.records(raw)
    cad.write(out.with_name('before.json'),dict(source_sha256=cad.sha(source),window_mm=WINDOW,
                before=inventory(board),remove={k:objects[k] for k in remove},insert=add))
    if name!='rollback':
        for k in remove:
            assert objects[k]==parent[k]
    for k in remove:
        assert raw.count(objects[k])==1
        raw = raw.replace(objects[k],'')
    raw = raw[:raw.rindex(')')]+''.join(add.values())+')\n'
    out.write_text(raw)

def verify(name):
    ref = path('prior') if name.endswith('usb') else cad.source
    file = path(name)
    baseline = cad.load(ref)
    board = cad.load(file)
    drc = cad.read(file.with_name('drc.json'))
    parent_report = cad.read(cad.root/'fresh.json')
    sig = cad.signatures(parent_report)
    assert sig==cad.signatures(cad.read(cad.root/'drc.json')) and sum(sig.values())==121
    current = cad.signatures(drc)
    refill = cad.signatures(cad.read(file.with_name('refill.json')))
    if name in ('long-pwm','long-d0'):
        assert all(len(s-sig)==1 and next(iter(s-sig))[0]=='clearance' and not sig-s for s in (current,refill))
    elif name=='long-cut-d0':
        for signatures in (current,refill):
            assert sorted(k[0] for k in (signatures-sig).elements())==['clearance','track_dangling']
    else:
        assert current==refill
        if name not in ('cut-pwm','cut-d0'):
            assert current==sig
    pairs = cad.read(cad.layout/'layout-c1612-r1503.json')['verified_pairs']
    before,after = coupon.groups(baseline),coupon.groups(board)
    links = [bool(cad.retained(board,[p])) for p in LINKS]
    if name.endswith('usb'):
        cad.check_connectivity(board,pairs)
        preserved=len(pairs)
    else:
        preserved=cad.retained(board,pairs)
    opens=Counter(map(cad.net,drc['unconnected_items']))
    old,new = [cad.records(f.read_text()) for f in (ref,file)]
    changed = {k for k in old.keys()|new.keys() if old.get(k)!=new.get(k)}
    expected = {
        'cut-pwm':{PWM}, 'long-pwm':{PWM,*long_pwm}, 'long-cut-d0':{PWM,*long_pwm,VIA,*OLD},
        'long-d0':{PWM,*long_pwm,VIA,*OLD,*back,*inner}, 'pwm-usb':{PWM,*pwm}, 'pwm':{PWM,*pwm}, 'cut-d0':{PWM,*pwm,VIA,*OLD},
        'd0':{PWM,*pwm,VIA,*OLD,*back,*inner}, 'usb':{PWM,*pwm,VIA,*OLD,*back,*inner}, 'rollback':set()}
    assert changed==expected[name]
    x0,y0,x1,y1=WINDOW
    for side in (baseline,board):
        for obj in side.GetTracks():
            if cad.uid(obj) not in changed:
                continue
            box=obj.GetBoundingBox()
            assert box.GetLeft()>=round(x0*1e6) and box.GetRight()<=round(x1*1e6)
            assert box.GetTop()>=round(y0*1e6) and box.GetBottom()<=round(y1*1e6)
    for ext in ('.kicad_pro','.kicad_dru'):
        assert cad.sha(ref.with_suffix(ext))==cad.sha(file.with_suffix(ext))
    data=dict(sha256=cad.sha(file),parent_sha256=cad.sha(ref),opens=sum(opens.values()),nets=len(opens),
              storage_open=sum(cad.select(v) for v in drc['unconnected_items']),
              drc=len(drc['violations']),added=sorted((current-sig).elements()),removed=sorted((sig-current).elements()),
              groups=len(after),lost_partitions=sorted(before-after),new_partitions=sorted(after-before),
              preserved_pairs=preserved,usb_checks=4 if name.endswith('usb') else 0,
              d0_A3_R8001=links[0],pwm_R1801_L1=links[1],J25_to_A3=bool(cad.retained(board,[(PADS[0],PADS[2])])),
              changed_objects=sorted(changed))
    if name in ('d0','long-d0','usb'):
        by_id={cad.uid(t):t for t in board.GetTracks()}
        parent_by_id={cad.uid(t):t for t in baseline.GetTracks()}
        def length(items,keys):
            return sum(math.dist(cad.xy(items[k].GetStart()),cad.xy(items[k].GetEnd())) for k in keys)
        data['parent_trace_mm']=length(parent_by_id,OLD)
        data['new_trace_mm']=length(by_id,[*back,*inner])
        data['saved_trace_mm']=data['parent_trace_mm']-data['new_trace_mm']
        assert data['saved_trace_mm']>=8
        data['vias']=sum(isinstance(t,pcb.PCB_VIA) for t in by_id.values())
        degrees=Counter()
        for item in by_id.values():
            if item.GetNetname()!='EMMC_D0':
                continue
            if isinstance(item,pcb.PCB_VIA):
                for layer in ('B.Cu','In2.Cu'):
                    degrees[layer,tuple(cad.xy(item.GetPosition()))]+=1
            else:
                for pt in (item.GetStart(),item.GetEnd()):
                    degrees[board.GetLayerName(item.GetLayer()),tuple(cad.xy(pt))]+=1
        ends={('B.Cu',tuple(cad.xy(cad.pad(board,pin).GetPosition()))) for pin in PADS[:2]}
        assert {k for k,d in degrees.items() if d==1}==ends and max(degrees.values())==2
        data['d0_degree_one_nodes']=sorted(ends)
        assert data['vias']==sum(isinstance(t,pcb.PCB_VIA) for t in parent_by_id.values())
    tests = {
        'reset': [('U8001.K5','R8003.2')],
        'VCC': [('R8007.2',p) for p in ['C8007.1','C8008.1','C8009.1',
                    'U8001.E6','U8001.F5','U8001.J10','U8001.K9']],
        'VCCQ': [('C8003.1','U8001.'+p) for p in ('M4','N4','P3','P5')],
        'GND': [('C8001.2','U8001.'+p) for p in ('A6','E7','G5','H10','J5','K8','P4','P6')]}
    assert all(cad.retained(board,items)==len(items) for items in tests.values())
    data['storage_control_pairs']=tests
    if name in ('pwm','pwm-usb'):
        assert cad.plane(board)==cad.plane(baseline)
        data['both_plane_polygons_identical']=True
    cad.write(file.with_name('checks.json'),data)
    if name=='rollback':
        assert cad.sha(file)==PARENT
    if name not in ('cut-pwm','cut-d0','long-cut-d0'):
        assert before==after and links==[True,True] and not data['J25_to_A3']
        assert opens==Counter(map(cad.net,parent_report['unconnected_items']))
        assert preserved==921
    else:
        missed=1 if name=='cut-pwm' else 0
        assert links[missed]==False and links[1-missed]==True
        assert len(before-after)==1 and len(after-before)==2

if __name__=='__main__':
    {'prepare':prepare,'verify':verify}[sys.argv[1]](sys.argv[3])
