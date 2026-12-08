"""Place and verify a six-fiducial KiCad coupon on the Phoenix LCSC checkpoint."""
from collections import Counter
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import uuid

import pcbnew as pcb

layout = Path(__file__).resolve().parents[2] / "experiments/phy-power-parallel"
selector = layout.parent / "usb-current-selector"
sys.path.insert(0, str(selector))
from verify_layout_delta import CLI, check_connectivity, digest, records, write_combined_layout

manifest = json.loads((layout / "layout-eth-cfg-ext-lcsc.json").read_text())
source = layout / manifest["board"]
out = Path(sys.argv[1]).resolve()
out.mkdir()
assert digest(source) == manifest["sha256"]
library = Path(os.environ["KICAD10_FOOTPRINT_DIR"]) / "Fiducial.pretty"
name = "Fiducial_1mm_Mask2mm"
sites = {
    "FID1": ("F", 15.10, 7.90),
    "FID2": ("F", 79.60, 6.00),
    "FID3": ("F", 80.50, 37.30),
    "FID4": ("B", 15.60, 4.40),
    "FID5": ("B", 87.50, 8.90),
    "FID6": ("B", 81.10, 36.70),
}


def run(*arguments):
    subprocess.run([CLI, "pcb", *map(str, arguments)], check=True)


def project(folder):
    folder.mkdir()
    for ext in ("kicad_pro", "kicad_dru"):
        key = source.with_suffix("." + ext)
        shutil.copyfile(key, folder / key.name)
    table = (source.parent / "fp-lib-table").read_text()
    table = table.rstrip().removesuffix(")").replace("${KIPRJMOD}", str(source.parent))
    entry = '(lib (name "Fiducial") (type "KiCad") (uri "${KICAD10_FOOTPRINT_DIR}/Fiducial.pretty") (options "") (descr ""))'
    (folder / "fp-lib-table").write_text(table + entry + ")\n")
    return folder / source.name


def measure(path, refill=False):
    report = path.parent / "drc.json"
    options = ["--refill-zones", "--save-board"] if refill else []
    run("drc", *options, "--format", "json", "-o", report, path)
    return json.loads(report.read_text())


def signatures(report, category):
    return Counter(
        (marker["type"], marker["severity"], tuple(sorted(
            (item["uuid"], item["pos"]["x"], item["pos"]["y"])
            for item in marker["items"]
        ))) for marker in report[category]
    )


def compare(before, after):
    old, new = (signatures(report, "violations") for report in (before, after))
    assert old == new, (list((new - old).elements()), list((old - new).elements()))
    def open_nets(report):
        return Counter(
            re.search(r"\[([^]]+)\]", marker["items"][0]["description"])[1]
            for marker in report["unconnected_items"]
        )
    assert open_nets(before) == open_nets(after)


def unchanged_after_removal(before, after):
    text = after.read_text()
    fiducials = [block for block in records(text).values()
                 if block.startswith('\t(footprint "Fiducial:')]
    assert len(fiducials) == len(sites)
    for block in fiducials:
        text = text.replace(block, "", 1)
    assert before.read_text() == text


native = project(out / "native")
board = pcb.LoadBoard(str(source))
for ref, (face, x, y) in sites.items():
    footprint = pcb.FootprintLoad(str(library), name)
    footprint.SetFPID(pcb.LIB_ID("Fiducial", name))
    footprint.SetReference(ref)
    footprint.Reference().SetVisible(False)
    position = pcb.VECTOR2I(pcb.FromMM(x), pcb.FromMM(y))
    footprint.SetPosition(position)
    board.Add(footprint)
    if face == "B":
        footprint.Flip(position, False)
pcb.SaveBoard(str(native), board)

# Replace the generated IDs only in the six new footprints, including child objects.
text = native.read_text()
original = records(source.read_text())
for key, block in records(text).items():
    if key in original:
        continue
    ref = re.search(r'\(property "Reference" "(FID[1-6])"', block)[1]
    ids = iter(range(block.count('(uuid "')))
    updated = re.sub(r'\(uuid "[^"]+"\)', lambda _: '(uuid "' + str(
        uuid.uuid5(uuid.NAMESPACE_URL, f"phoenix/dfm-fiducial-native-mac/{ref}/{next(ids)}")
    ) + '")', block)
    text = text.replace(block, updated, 1)
native.write_text(text)
pcb.SaveBoard(str(native), pcb.LoadBoard(str(native)))


parent_copy = project(out / "parent")
shutil.copyfile(source, parent_copy)
parent_report = measure(parent_copy)
assert len(parent_report["violations"]) == 121
assert len(parent_report["unconnected_items"]) == 289
compare(parent_report, measure(native))
baseline = project(out / "refill-parent")
refilled = project(out / "refill-native")
shutil.copyfile(source, baseline)
shutil.copyfile(native, refilled)
compare(measure(baseline, refill=True), measure(refilled, refill=True))
normalized = out / "normalized-parent.kicad_pcb"
pcb.SaveBoard(str(normalized), pcb.LoadBoard(str(source)))
unchanged_after_removal(normalized, native)
unchanged_after_removal(baseline, refilled)

combined = out / source.name
shared = layout / json.loads((layout / "layout-pmic-image-c468.json").read_text())["board"]
write_combined_layout(shared, refilled, selector / source.name, combined)
check_connectivity(pcb.LoadBoard(str(combined)), manifest["verified_pairs"])

board = pcb.LoadBoard(str(refilled))
board.BuildConnectivity()
fiducials = {}
for ref, (face, x, y) in sites.items():
    fp = board.FindFootprintByReference(ref)
    pad, = fp.Pads()
    layers = {"F": {pcb.F_Cu, pcb.F_Mask}, "B": {pcb.B_Cu, pcb.B_Mask}}[face]
    assert set(pad.GetLayerSet().Seq()) == layers
    assert pad.GetShape() == pcb.PAD_SHAPE_CIRCLE
    assert pad.GetNetCode() == 0 and not board.GetConnectivity().GetConnectedItems(pad)
    assert (pcb.ToMM(pad.GetPosition().x), pcb.ToMM(pad.GetPosition().y)) == (x, y)
    assert pcb.ToMM(pad.GetSize().x) == pcb.ToMM(pad.GetSize().y) == 1
    assert pad.GetDrillSize().x == pad.GetDrillSize().y == 0
    fiducials[ref] = {"face": face, "xy_mm": [x, y], "uuid": fp.m_Uuid.AsString()}

cam = out / "cam"
cam.mkdir()
run("export", "gerbers", "--layers", "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste", "-o", str(cam) + "/", refilled)
for ref, (face, x, y) in sites.items():
    for layer, diameter in (("Cu", 1.0), ("Mask", 2.0)):
        path, = cam.glob(f"*-{face}_{layer}.*")
        data = path.read_text()
        flash = re.search(rf"^X{round(x*1e6)}Y{-round(y*1e6)}D03\*$", data, re.M)
        assert flash, (ref, layer)
        selected = re.findall(r"^D(\d+)\*$", data[:flash.start()], re.M)[-1]
        aperture = re.search(rf"%ADD{selected}C,([0-9.]+)\*%", data)
        assert aperture and float(aperture[1]) == diameter, (ref, layer, selected)
    paste, = cam.glob(f"*-{face}_Paste.*")
    assert f"X{round(x*1e6)}Y{-round(y*1e6)}D03*" not in paste.read_text()


evidence = {
    "parent_sha256": digest(source),
    "native_sha256": digest(native),
    "refilled_sha256": digest(refilled),
    "drc_fingerprints_preserved": 121,
    "open_joins": [289, 289],
    "verified_layout_pairs": len(manifest["verified_pairs"]),
    "verified_usb_pairs": 4,
    "original_board_identical_after_removal_of_fiducials": True,
    "fiducials": fiducials,
}
(out / "evidence.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")
