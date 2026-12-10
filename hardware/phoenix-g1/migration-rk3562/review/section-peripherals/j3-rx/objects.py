"""Audit unchanged features, native preimages and the RX and TX copper accessible in the window."""
import hashlib
import json
import re
import pcbnew as k
from delta import ROOT, NAME, PROJECT, LAYOUT, board, uid, xy, point, save_json, digest
from audit import load

mutable=re.compile(r'^\t\((?:segment|via|arc)\b[^\n]*\n.*?^\t\)\n', re.M|re.S)
filled=re.compile(r'^\t\t\(filled_polygon\b[^\n]*\n.*?^\t\t\)\n', re.M|re.S)
def fixed(path):
    return filled.sub("",mutable.sub("",path.read_text()))

before={}
objects={}
mechanical={}
for stage in ("cut","rail","rx","rollback","usb","rail-usb"):
    data=json.loads((ROOT/stage/"before.json").read_text())
    for row in data["tracks"]:
        u,*details=row
        if u in objects:
            assert objects[u]==details
        objects[u]=details
    before[stage]=dict(input_sha256=data["source_sha256"],track_uuids=[row[0] for row in data["tracks"]])
    base=ROOT/"usb-control"/NAME if stage in ("usb","rail-usb") else board("parent")
    assert fixed(base)==fixed(board(stage))
    mechanical[stage]=hashlib.sha256(fixed(base).encode()).hexdigest()
    rule_source=PROJECT/"usb-current-selector" if stage in ("usb","rail-usb") else LAYOUT/"runs/c1612-r1503"
    assert digest(board(stage).with_suffix(".kicad_dru"))==digest(rule_source/"phy-joint.kicad_dru")
a=load(board("parent"))
box=k.BOX2I(point((66.7,2.4)),point((3.4,1.9)))
visible={}
for net in ("EXP_UART_RX","EXP_UART_TX"):
    visible[net]=[]
    for item in [*a.GetPads(),*a.GetTracks()]:
        if item.GetNetname()==net and box.Intersects(item.GetBoundingBox()):
            visible[net].append(dict(uuid=uid(item),kind=item.GetClass(),xy_mm=xy(item.GetPosition())))
assert [r['uuid'] for r in visible["EXP_UART_RX"]]==["69f12d08-a23c-4ed4-bfaf-49ba8627948f"]
assert not visible["EXP_UART_TX"]
save_json(ROOT/"objects.json",dict(window_xy_mm=[[66.7,2.4],[70.1,4.3]],accessible_uart=visible,
    area_objects_by_uuid=objects,track_schema=["net","layer_reported","start_mm","end_mm","width_mm"],
    terminals=data["pads"],stage_inputs=before,fixed_board_records_sha256=mechanical,
    via_dimensions_mm={"EXP_UART_RX":[.45,.2]},all_other_board_records_equal=True))
