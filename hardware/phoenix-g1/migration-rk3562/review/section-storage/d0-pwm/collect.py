"""Consolidate the pre-edit snapshots and checks without timestamps or private paths."""
import hashlib
import json
from pathlib import Path
import sys

from reset_checks import invariant

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(p):
    return json.loads(p.read_text())

def collect(root):
    cases={}
    inventories={}
    for name in ('cut-pwm','long-pwm','long-cut-d0','long-d0','pwm','cut-d0','d0','pwm-usb','usb','rollback'):
        folder=root/name
        ref=root/'prior' if name.endswith('usb') else root
        common=invariant((folder/'phy-joint.kicad_pcb').read_text())
        assert common==invariant((ref/'phy-joint.kicad_pcb').read_text())
        log=read(folder/'before.json')
        # Shared geometry states are interned by UUID and exact serialized geometry.
        before=[]
        for item in log.pop('before'):
            # GetLayer() may label a bottom SMD pad as front in pcbnew.
            if 'pad' in item and len(item['copper_layers'])==1:
                item['layer']=item['copper_layers'][0]
            key=sha(json.dumps(item,sort_keys=True).encode())
            inventories[key]=item
            before.append(key)
        checks=read(folder/'checks.json')
        # The two fixed rail segments meet at the nearest point. KiCad may
        # report either UUID for that identical clearance violation.
        if name.startswith('long-'):
            for report in ['refill.json','drc.json']:
                rows=read(folder/report)['violations']
                row,=[r for r in rows if r['type']=='clearance']
                assert 'actual 0.0734 mm' in row['description']
                ids={i['uuid'] for i in row['items']}
                assert '9129dfd8-75a9-553f-87cc-9a46b8c4614d' in ids
                assert ids & {'f97953af-1142-46c5-aa3b-723a9e32f695','c8ab6353-f18c-4fc9-b2d3-965ad3356ee1'}
            checks['added']=[row for row in checks['added'] if row[0]!='clearance']
            checks['clearance_at_shared_vertex']={'actual_mm':0.0734,'required_mm':0.2,
                'pwm':'9129dfd8-75a9-553f-87cc-9a46b8c4614d','rail':['f97953af-1142-46c5-aa3b-723a9e32f695',
                'c8ab6353-f18c-4fc9-b2d3-965ad3356ee1']}
        cases[name]=dict(before=before,delta=log,checks=checks,fixed_board_records_sha256=sha(common))
        if name in ('d0','usb'):
            cases[name]['returns']=read(folder/'returns.json')
            cases[name]['cam']=read(folder/'cam.json')
            cases[name]['plane_refill']=read(folder/'refill-bounds.json')
            assert not cases[name]['returns']['fixed_losses']
            assert all(p['new_exposure_outside_own_antipad_um2']==0 for p in cases[name]['returns']['paths'].values())
    exports={}
    for folder in ('.','d0','prior','usb'):
        for sub,glob in [('gerber','*.gbr'),('drill','*.drl')]:
            for path in (root/folder/sub).glob(glob):
                rows=[l for l in path.read_text().splitlines() if not l.startswith((
                    '%TF.CreationDate,','G04 Created by KiCad','; #@! TF.CreationDate,','; DRILL file '))]
                exports[str(path.relative_to(root))]=sha(('\n'.join(rows)+'\n').encode())
    assert len(exports)==32
    window=read(root/'window-d0.json')
    assert max(window['net_islands_touching_box'].values())<=1
    data=dict(cases=cases,object_geometry=inventories,window=window,normalized_export_sha256=exports)
    (root/'batch-d0.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    collect(Path(sys.argv[1]))
