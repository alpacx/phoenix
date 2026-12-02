"""Summarize KiCad DRC by type, severity, object UUID and position."""
from collections import Counter
import json
from pathlib import Path

def signatures(rows):
    return Counter((row["type"], row["severity"], tuple(sorted(
        (item["uuid"], *(round(item["pos"][key], 6) for key in ("x", "y")))
        for item in row["items"]))) for row in rows)

work = Path("/work")
summary = {}
for context in ("board", "usb"):
    prefix = "drc" if context == "board" else "drc-usb"
    before, after = [json.loads((work / f"{prefix}-{side}.json").read_text())
                     for side in ("before", "after")]
    section = {}
    for key in ("violations", "unconnected_items"):
        first, second = [signatures(report[key]) for report in (before, after)]
        diff = {"before": first.total(), "after": second.total(),
                "added_signatures": (second - first).total(),
                "removed_signatures": (first - second).total()}
        if key == "violations":
            diff["added"] = list((second - first).elements())
            diff["removed"] = list((first - second).elements())
        section[key] = diff
    section["physical_pad_groups"] = json.loads((work / f"{context}-groups.json").read_text())
    summary[context] = section
print(json.dumps(summary, indent=2))
