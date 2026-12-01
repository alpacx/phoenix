"""Reproduce the eMMC joint routing and the native rejection checks."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

import pcbnew as pcb

REVIEW = Path(__file__).resolve().parent
TOOLS = REVIEW.parents[2] / "tools"
sys.path.insert(0, str(REVIEW.parent / "storage-radio-io-rxd2"))
sys.path.insert(0, str(REVIEW.parent / "storage-radio-io-rxd0"))
sys.path.insert(0, str(TOOLS))

from check_changed_via_returns import compare
from drc_regression import introduced
from launch_screen import RECORD, UUID, screen, shielded_ground_sites, without
from make_join_checkpoint import island_pads, pad_of
from verify_candidate import loss_report, run_drc

SHA = "8eff00ccce542974621ba75257bfd8d7f493dd4e9acce836eb95d0ad05a97897"


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def routing(router, source, outfile, a, b, guard, width, margin, layers, extras=()):
    command = [sys.executable, str(router), str(source), str(outfile),
               "--a", a, "--b", b, "--layers", layers, "--guard", str(guard),
               "--grid", ".025", "--width", str(width), "--margin", str(margin),
               "--keepout", "35,13.8,51,28", *extras]
    result = subprocess.run(command, capture_output=True, text=True)
    records = [line for line in result.stdout.splitlines() if line.startswith("{")]
    if not records:
        raise RuntimeError(result.stderr)
    return json.loads(records[-1])


def fork(source, target, removed):
    target.write_text(without(source, set(removed)))
    return target


def native(source, trial, parent, target, added_pair):
    """Refill a copy with the accepted native project files before comparing planes."""
    target.mkdir()
    dest = target / source.name
    for suffix in (".kicad_pro", ".kicad_dru"):
        shutil.copy2(source.with_suffix(suffix), target)
    source_lib = source.with_name("fp-lib-table")
    (target / source_lib.name).write_text(source_lib.read_text().replace("${KIPRJMOD}", str(source.parent)))
    # Replay only the track and via delta. The stock router emitted temporary fills
    # and a default local project. Neither is used in this native comparison.
    def records(path):
        return {UUID.search(match.group()).group(1): match.group()
                for match in RECORD.finditer(path.read_text())}
    baseline_copper, trial_copper = records(source), records(trial)
    removed = set(baseline_copper) - set(trial_copper)
    added = set(trial_copper) - set(baseline_copper)
    assert all(trial_copper[key].startswith(("\t(segment", "\t(via")) for key in added)
    text = without(source, removed)
    end = text.rindex(")")
    dest.write_text(text[:end] + "".join(trial_copper[key] for key in sorted(added)) + text[end:])
    run_drc(dest, target / "drc.json", refill=True)
    drc = run_drc(dest, target / "drc.json")
    old, new = pcb.LoadBoard(str(source)), pcb.LoadBoard(str(dest))
    old.BuildConnectivity()
    new.BuildConnectivity()
    pairs = [*parent["verified_pairs"], added_pair]
    broken = [[a, b] for a, b in pairs if b not in island_pads(new, pad_of(new, a))]
    sampled = compare(old, new)
    return {"minimum_joins": len(drc["unconnected_items"]),
            "added_drc_signatures": introduced(read(source.with_name("drc.json")), drc),
            "broken_pairs": broken, "removed_objects": sorted(removed),
            "sample losses": {key: value["lost"] for key, value in sampled["samples_by_net_and_layer"].items()
                              if value["lost"]},
            "exact_return_projection": loss_report(old, new, removed)}


def cleanup_ground(c6, path_data, folder):
    board = pcb.LoadBoard(str(c6))
    net = board.FindNet("GND")
    path = path_data["corners"]
    for a, b in zip(path, path[1:]):
        if a == b:
            continue
        track = pcb.PCB_TRACK(board)
        track.SetWidth(300000)
        track.SetLayer(pcb.B_Cu)
        track.SetNetCode(net.GetNetCode())
        track.SetStart(pcb.VECTOR2I(*(pcb.FromMM(value) for value in a)))
        track.SetEnd(pcb.VECTOR2I(*(pcb.FromMM(value) for value in b)))
        board.Add(track)
    GND = folder / "ground-first.kicad_pcb"
    pcb.SaveBoard(str(GND), board)
    return GND


def main():
    checkpoint_path = Path(sys.argv[1]).resolve()
    checkpoint = read(checkpoint_path)
    source = checkpoint_path.parent / checkpoint["board"]
    assert sha(source) == checkpoint["sha256"] == SHA
    inputs = read(REVIEW / "trial-geometry.json")
    parent_board = pcb.LoadBoard(str(source))
    parent_board.BuildConnectivity()
    gnd = shielded_ground_sites(parent_board)
    router = TOOLS / "route_open_join.py"
    with tempfile.TemporaryDirectory(prefix="phoenix-emmc-joint-") as directory:
        root = Path(directory)
        cmd_base = fork(source, root / "cmd-base.kicad_pcb", inputs["cmd_reset_branch_removed"])
        cmd = root / "cmd-routed.kicad_pcb"
        cmd_route = routing(router, cmd_base, cmd, "U8001.M5", "R8002.2",
                            .50, .20, 4, "F,In2,In3,B")
        assert cmd_route["result"] == "path"
        cmd_restore = []
        for name, removed in inputs["additional_ground_removals"].items():
            f = fork(cmd, root / f"cmd-{name}.kicad_pcb", removed)
            for guard in (.35, .50, .65):
                attempt = routing(router, f, root / f"cmd-restore-{name}-{guard}.kicad_pcb",
                                  "U8001.K5", "R8003.2", guard, .20, 4, "F,In2,In3,B")
                cmd_restore.append({"ground_branch": name, "guard_mm": guard, "route": attempt})
        assert all(row["route"]["result"] == "no_path" for row in cmd_restore)
        cmd_native = native(source, cmd, checkpoint, root / "native-cmd", ["U8001.M5", "R8002.2"])
        assert ["R8003.2", "U8001.K5"] in cmd_native["broken_pairs"]
        c6_bare = fork(source, root / "c6-bare.kicad_pcb", inputs["c6_3v3_branch_removed"])
        c6_bare_route = root / "c6-no-ground-change.kicad_pcb"
        c6_bare_result = routing(router, c6_bare, c6_bare_route, "U8001.C6", "R8006.2",
                                 .50, .20, 3, "B,In3,F,In2")
        c6_bare_restore = routing(router, c6_bare_route, root / "c6-bare-power.kicad_pcb",
                                  "U8001.E6", "R8007.2", .50, .25, 3, "B,In3,F,In2")
        c6_base = fork(source, root / "c6-base.kicad_pcb",
                       inputs["c6_3v3_branch_removed"] + inputs["c6_ground_branch_removed"])
        c6 = root / "c6-routed.kicad_pcb"
        c6_route = routing(router, c6_base, c6, "U8001.C6", "R8006.2",
                           .50, .20, 3, "B,In3,F,In2")
        assert c6_route["result"] == "path"
        c6_power = root / "c6-power.kicad_pcb"
        power = routing(router, c6, c6_power, "U8001.E6", "R8007.2",
                        .50, .25, 3, "B,In3,F,In2")
        assert power["result"] == "path"
        check_board = pcb.LoadBoard(str(c6_power))
        c6_e7 = screen(check_board, "U8001.E7", gnd, .50, span=3)
        c6_native = native(source, c6_power, checkpoint, root / "native-c6", ["U8001.C6", "R8006.2"])
        grounds = []
        for key, path in inputs["c6_ground_first_paths"].items():
            folder = root / key
            folder.mkdir()
            g = cleanup_ground(c6, path, folder)
            routes = [routing(router, g, folder / f"restore-{guard}.kicad_pcb", "U8001.E6", "R8007.2",
                              guard, .25, 3, "B,In3,F,In2") for guard in (.35, .50)]
            grounds.append({"via_uuid_prefix": key, "power_after_ground": routes})
        report = {"checkpoint_sha256": SHA, "cmd": cmd_route, "cmd_restore": cmd_restore,
                  "cmd_native": cmd_native, "c6": c6_route,
                  "c6_without_ground_release": c6_bare_result,
                  "c6_restore_3v3_without_ground_release": c6_bare_restore,
                  "c6_restore_3v3": power, "c6_e7_after_3v3": c6_e7,
                  "c6_native": c6_native, "c6_ground_first": grounds, "adopted": False}
    Path(sys.argv[2]).write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
