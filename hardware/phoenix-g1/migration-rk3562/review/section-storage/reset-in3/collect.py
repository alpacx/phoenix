"""Consolidate checked artifacts into a reproducible report without private paths or dates."""
import hashlib
import json
from pathlib import Path
import re
import sys

def read(path):
    return json.loads(path.read_text())

def digest(content):
    return hashlib.sha256(content).hexdigest()

def invariant(text):
    # All foot/track UUID records are checked independently by access.verify.
    # Check every remaining record including edge cuts, netlist and zone settings.
    text=re.sub(r'^\t\((?:segment|arc|via|footprint)\b[^\n]*\n.*?^\t\)\n','',text,flags=re.M|re.S)
    return re.sub(r'^\t\t\(filled_polygon\n.*?^\t\t\)\n','',text,flags=re.M|re.S).encode()

def main(root):
    cases={}
    for name in ('cut','reset','reset-usb','m6','m6-usb','rollback'):
        folder=root/name
        reference=root/'prior-combined' if 'usb' in name else root
        common=invariant((folder/'phy-joint.kicad_pcb').read_text())
        assert common==invariant((reference/'phy-joint.kicad_pcb').read_text())
        before=read(folder/'before.json')
        result=read(folder/'checks.json')
        cases[name]=dict(checks=result,before=before,unchanged_board_records_sha256=digest(common))
        if (folder/'returns.json').is_file():
            cases[name]['returns']=read(folder/'returns.json')
    exports={}
    for name in ('reset','m6'):
        for sub,glob in [('gerber','*.gbr'),('drill','*.drl')]:
            for path in (root/name/sub).glob(glob):
                # KiCad plots include current time in both an attribute and a comment.
                rows=[l for l in path.read_text().splitlines() if not l.startswith((
                    '%TF.CreationDate,','G04 Created by KiCad','; #@! TF.CreationDate,','; DRILL file '))]
                exports[str(path.relative_to(root))]=digest(('\n'.join(rows)+'\n').encode())
    assert len(exports)==16
    parent=read(root/'fresh.json')
    signatures=sorted((v['type'],v['severity'],sorted((i['uuid'],i['pos']['x'],i['pos']['y'])
                       for i in v['items'])) for v in parent['violations'])
    data=dict(cases=cases,fabrication=read(root/'fabrication.json'),parent_signatures=signatures,
              window=read(root/'m6/window.json'),normalized_export_sha256=exports)
    (root/'batch.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')

if __name__=='__main__':
    main(Path(sys.argv[1]))
