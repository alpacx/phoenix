"""Screen paired rear Wi-Fi crystal and damping resistor poses on a shared cleared pocket."""
from pathlib import Path
import hashlib
import json
import math
import sys
import tempfile

import pcbnew as pcb

from launch_screen import expose_peripheral_lands, lift_vbat_tail, name, without

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from pcb_bounds import inflated_box

LAYER = pcb.B_Cu
WIDTH = 200000
SIDE_CLEARANCE = 201000


def pad(part, terminal):
    return part.FindPadByNumber(str(terminal))


def endpoints(pin):
    box = pin.GetBoundingBox(LAYER)
    at = pin.GetPosition()
    for x in (box.GetLeft() + 40000, at.x, box.GetRight() - 40000):
        for y in (box.GetTop() + 40000, at.y, box.GetBottom() - 40000):
            site = pcb.VECTOR2I(x, y)
            if pin.GetEffectiveShape(LAYER).Collide(site, 0):
                yield site


def make_track(board, a, b, net):
    track = pcb.PCB_TRACK(board)
    track.SetLayer(LAYER)
    track.SetWidth(WIDTH)
    local_net = board.FindNet(net)
    if local_net is None:
        local_net = pcb.NETINFO_ITEM(board, net)
        board.Add(local_net)
    track.SetNetCode(local_net.GetNetCode())
    track.SetStart(a)
    track.SetEnd(b)
    return track


def paths(board, a, b, net, budget):
    delta = b - a
    d = min(abs(delta.x), abs(delta.y))
    diag = pcb.VECTOR2I(int(math.copysign(d, delta.x)), int(math.copysign(d, delta.y)))
    for corner in (a + diag, b - diag):
        points = [a, corner, b]
        chain = [make_track(board, start, end, net)
                 for start, end in zip(points, points[1:]) if start != end]
        if 0 < sum(track.GetLength() for track in chain) <= budget:
            yield chain


def obstacle(item):
    return (item.GetNetname(), item.GetEffectiveShape(LAYER),
            item.GetBoundingBox())


def local_geometry(board):
    window = pcb.BOX2I(pcb.VECTOR2I(62500000, 17500000), pcb.VECTOR2I(17000000, 13000000))
    footprints = list(board.GetFootprints())
    courtyards = [part.GetCourtyard(LAYER).BBox()
                  for part in footprints if part.GetLayer() == LAYER]
    copper = [item for item in [*board.GetTracks(), *(pin for part in footprints for pin in part.Pads())]
              if item.IsOnLayer(LAYER) and window.Intersects(item.GetBoundingBox())]
    foreign = [obstacle(item) for item in copper]
    holes = [(item.GetNetname(), item.GetEffectiveHoleShape(), item.GetBoundingBox())
             for item in copper if isinstance(item, pcb.PCB_VIA)
             or (isinstance(item, pcb.PAD) and item.HasHole())]
    rule_areas = [zone.Outline() for zone in board.Zones()
                  if zone.GetIsRuleArea() and zone.GetDoNotAllowTracks() and zone.IsOnLayer(LAYER)]

    def clear(item, more=()):
        shape = item.GetEffectiveShape(LAYER)
        box = inflated_box(item, 251000)
        for collection, margin in ((foreign, SIDE_CLEARANCE), (holes, 250000), (more, SIDE_CLEARANCE)):
            if any(net != item.GetNetname() and box.Intersects(other_box)
                   and shape.Collide(other, margin) for net, other, other_box in collection):
                return False
        return not any(shape.Collide(area, 0) for area in rule_areas)

    return courtyards, clear


def individual(board, part, terminal, source_pin, courtyards, clear):
    start_points = list(endpoints(source_pin))
    count = {"courtyard_clear": 0, "copper_clear": 0, "signal_path": 0}
    result = []
    for angle in range(0, 360, 15):
        part.SetOrientationDegrees(angle)
        for x in range(68000000, 75999999, 125000):
            for y in range(19875000, 27999999, 125000):
                part.SetPosition(pcb.VECTOR2I(x, y))
                if any(part.GetCourtyard(LAYER).BBox().Intersects(bb) for bb in courtyards):
                    continue
                count["courtyard_clear"] += 1
                if not all(clear(pin) for pin in part.Pads()):
                    continue
                count["copper_clear"] += 1
                target = pad(part, terminal)
                other_pads = [obstacle(pin) for pin in part.Pads() if pin.GetNumber() != str(terminal)]
                good_paths = [path for start in start_points
                              for path in paths(board, start, target.GetPosition(), target.GetNetname(), 6500000)
                              if all(clear(track, other_pads) for track in path)]
                if not good_paths:
                    continue
                count["signal_path"] += 1
                chosen = min(good_paths, key=lambda path: sum(track.GetLength() for track in path))
                result.append((sum(track.GetLength() for track in chosen), angle, x, y, chosen))
    return count, sorted(result, key=lambda candidate: candidate[:4])


def place(part, option):
    _, angle, x, y, _ = option
    part.SetOrientationDegrees(angle)
    part.SetPosition(pcb.VECTOR2I(x, y))


def joints(board, crystal, resistor, crystals, resistors, clear):
    screened = 0
    best = []
    for cp in crystals[:150]:
        place(crystal, cp)
        crystal_areas = [obstacle(pin) for pin in crystal.Pads()] + [obstacle(track) for track in cp[-1]]
        for rp in resistors[:150]:
            place(resistor, rp)
            if crystal.GetCourtyard(LAYER).BBox().Intersects(resistor.GetCourtyard(LAYER).BBox()):
                continue
            if not all(clear(item, crystal_areas) for item in [*resistor.Pads(), *rp[-1]]):
                continue
            resistor_areas = [obstacle(pin) for pin in resistor.Pads()] + [obstacle(track) for track in rp[-1]]
            if not all(clear(item, resistor_areas) for item in [*crystal.Pads(), *cp[-1]]):
                continue
            screened += 1
            a, b = pad(crystal, 3), pad(resistor, 2)
            for link in paths(board, a.GetPosition(), b.GetPosition(), a.GetNetname(), 4000000):
                if all(clear(track, crystal_areas + resistor_areas) for track in link):
                    best.append({"crystal": cp[:4], "resistor": rp[:4],
                                 "series_link_mm": sum(track.GetLength() for track in link) / 1e6})
                    break
    return screened, best


def main():
    source = Path(sys.argv[1]).resolve()
    source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    assert source_sha == "0e53e2d6db129e6a80131e5e06d34a22ea74e3e25eb4090569c2e4f655907cd1"
    original = pcb.LoadBoard(str(source))
    original.BuildConnectivity()
    tracks, parts = expose_peripheral_lands(original)
    crystal = original.FindFootprintByReference("Y2002")
    resistor = original.FindFootprintByReference("R2004")
    removals = parts | tracks.keys() | lift_vbat_tail(original) | {name(crystal), name(resistor)}
    for terminal in crystal.Pads():
        removals.update(name(track) for track in original.GetConnectivity().GetConnectedTracks(terminal)
                        if track.GetClass() != 'PCB_VIA')
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / source.name
        path.write_text(without(source, removals))
        trial = pcb.LoadBoard(str(path))
        for component in (crystal, resistor):
            component.Flip(component.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
        module = trial.FindFootprintByReference("U25")
        courtyards, clear = local_geometry(trial)
        y_stats, y_sites = individual(trial, crystal, 1, pad(module, 10), courtyards, clear)
        r_stats, r_sites = individual(trial, resistor, 1, pad(module, 11), courtyards, clear)
        screened, viable = joints(trial, crystal, resistor, y_sites, r_sites, clear)
    report = {"source_sha256": source_sha, "source": source.name, "removed_uuid_for_screen": sorted(removals),
              "Y2002": y_stats, "R2004": r_stats, "joint_copper_clear_before_series_link": screened,
              "viable_pairs": len(viable), "representative_pairs": viable[:20]}
    Path(sys.argv[2]).write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
