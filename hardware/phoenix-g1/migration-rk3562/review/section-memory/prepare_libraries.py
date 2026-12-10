"""Resolve archived KiCad-library paths in the private project only."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1]).resolve()
layout = root / "hardware/phoenix-g1/migration-rk3562/experiments/phy-power-parallel"
libraries = {path.name: path for path in sorted((root / "hardware").rglob("*.pretty"))}


def uri(match):
    original = match[1]
    if original.startswith("${KICAD10_FOOTPRINT_DIR}"):
        return match[0]
    return f'(uri "{libraries[Path(original).name]}")'


for source, targets in (
    (layout / "runs/c1612-r1503/fp-lib-table", (root, root / "refill")),
    (layout.parent / "usb-current-selector/fp-lib-table", (root / "usb",)),
):
    resolved = re.sub(r'\(uri "([^"]+)"\)', uri, source.read_text())
    for directory in targets:
        (directory / "fp-lib-table").write_text(resolved)
