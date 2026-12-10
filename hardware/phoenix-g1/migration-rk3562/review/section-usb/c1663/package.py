"""Save the outcomes and deterministic fabrication witnesses for comparison between replays."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

STAGES = ('cut','move','p-only','n-only','launch','combined','combined-p-only','reverse')
NAME = 'phy-joint.kicad_pcb'

def read(path):
    return json.loads(path.read_text())

def digest(data):
    return hashlib.sha256(data).hexdigest()

def archive(path, files):
    with zipfile.ZipFile(path,'w') as bundle:
        for name, data in sorted(files.items()):
            info=zipfile.ZipInfo(name)
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o100644 << 16
            bundle.writestr(info,data)

def encode(data):
    return (json.dumps(data,sort_keys=True,indent=2)+'\n').encode()

def main(root):
    stages={}
    evidence={}
    for stage in STAGES:
        folder=root/stage
        check=read(folder/'check.json')
        check['added_drc'].sort(key=lambda row:row['items'][0]['uuid'])
        assert check['pcb_sha256']==digest((folder/NAME).read_bytes())
        stages[stage]={k:check[k] for k in ('pcb_sha256','open_items','open_nets','before_islands','after_islands',
            'previous_pairs_passed','selector_pairs_passed','retained_drc','failed_previous_pairs','launches','fixed_via_at_pad2','return_length_mm')}
        stages[stage]['added_drc_count']=len(check['added_drc'])
        evidence[stage+'/check.json']=encode(check)
        evidence[stage+'/before.json']=encode(read(folder/'before.json'))
        if (folder/'planes.json').exists():
            planes=read(folder/'planes.json')
            hits={l:v['fixed_traces_with_loss'] for l,v in planes.items() if v['fixed_traces_with_loss']}
            if stage in ('launch','combined','n-only'):
                assert len(hits)==2 and all(len(h)==1 and h[0]['net']=='CC_OUT1_N' and 8<h[0]['loss_um2']<9 for h in hits.values())
            else:
                assert not hits
            assert all(t.get('uncovered_outside_own_antipad_um2',0)==0 for layer in planes.values() for t in layer['new_traces'].values())
            evidence[stage+'/planes.json']=encode(planes)
            stages[stage]['fixed_loss_um2']={l:sum(t['loss_um2'] for t in ts) for l,ts in hits.items()}
        if (folder/'cam.json').exists():
            cam=read(folder/'cam.json')
            assert all(x['passes_nominal'] for x in cam.values())
            evidence[stage+'/cam.json']=encode(cam)
    evidence['mechanical.json']=encode(read(root/'mechanical.json'))
    results=read(root/'cc-artwork.json')
    assert all(8<v['lost_area_um2']<9 for v in results.values())
    evidence['cc-artwork.json']=encode(results)
    window=read(root/'window.json')
    for stage,nets in window['stages'].items():
        assert len(nets)==23 and sum(n['open_items'] for n in nets.values())==34
        assert max(n['islands_intersecting_window'] for n in nets.values())==1
    evidence['window.json']=encode(window)
    parent_report=read(root/'fresh.json')
    evidence['parent-signatures.json']=encode(sorted((row['type'],row['severity'],sorted((i['uuid'],i['pos']['x'],i['pos']['y']) for i in row['items'])) for row in parent_report['violations']))
    archived=read(root/'drc.json')
    # Airwire endpoints may change without any partition change after reload.
    def counts(report):
        return Counter(re.search(r'\[([^]]+)\]',row['items'][0]['description'])[1] for row in report['unconnected_items'])
    assert counts(archived)==counts(parent_report)
    evidence['parent-open-items.json']=encode(dict(counts=counts(archived),archived_airwires=archived['unconnected_items']))
    gerbers={}
    for folder in ('control-gerber','baseline-drill','selector/baseline-drill',
                   'p-only/gerber','p-only/drill','launch/gerber','launch/drill',
                   'combined-p-only/gerber','combined-p-only/drill'):
        for art in sorted((root/folder).iterdir()):
            if art.suffix not in ('.gbr','.drl'):
                continue
            data=b''.join(line for line in art.read_bytes().splitlines(keepends=True)
                          if not any(marker in line for marker in (b'TF.CreationDate,',b'G04 Created by KiCad',b'; DRILL file KiCad')))
            gerbers[str(art.relative_to(root))]=data
    assert len(gerbers)==30
    archive(root/'artwork.zip',gerbers)
    archive(root/'checks.zip',evidence)
    summary=dict(stages=stages,parent_sha256=digest((root/NAME).read_bytes()),
                 parent_manifest_sha256=read(root/'evidence.json')['manifest_sha256'],
                 selector_control_sha256=digest((root/'selector'/NAME).read_bytes()),
                 artwork_zip_sha256=digest((root/'artwork.zip').read_bytes()),
                 checks_zip_sha256=digest((root/'checks.zip').read_bytes()))
    (root/'summary.json').write_bytes(encode(summary))

if __name__=='__main__':
    main(Path(sys.argv[1]))
