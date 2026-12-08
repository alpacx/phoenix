"""Replay the project USB selector on the private parent and restored reset."""
import json
from pathlib import Path
import shutil
import sys

from study import digest


def main(layout, output):
    selector = layout.parent / "usb-current-selector"
    sys.path.insert(0, str(selector))
    from verify_layout_delta import verify

    parent = layout / "layout-eth-cfg-ext-lcsc.json"
    manifest = json.loads(parent.read_text())
    run = (layout / manifest["board"]).parent
    libraries = (run / "fp-lib-table").read_text()
    (selector / "fp-lib-table").write_text(libraries.replace("${KIPRJMOD}", str(run)))
    candidate = run / "reset-ext-restored_reset.kicad_pcb"
    destination = run / "usb-reset-ext"
    destination.mkdir(exist_ok=True)
    shutil.copyfile(candidate, destination / candidate.name)
    shutil.copyfile(candidate.with_suffix(".native.json"), destination / "drc.json")
    manifest["board"] = str((destination / candidate.name).relative_to(layout))
    manifest["sha256"] = digest(candidate)
    private_manifest = layout / "usb-reset-ext.json"
    private_manifest.write_text(json.dumps(manifest))
    report = {"parent": verify(parent), "restored_reset": verify(private_manifest)}
    output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
