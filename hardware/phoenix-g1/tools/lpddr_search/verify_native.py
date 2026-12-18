"""Reopen the frozen parent via KiCad 10.0.7. No writes to the board or project.

Second measurement of saved In3 axes with integer KiCad primitives.
It is not a DRC of modified copper, and never qualifies the routes.
"""

import json
import math
import sys
from hashlib import sha256
from pathlib import Path

import pcbnew as k


def read(f):
    return json.loads(f.read_text())


def digest(f):
    return sha256(f.read_bytes()).hexdigest()


def nm(p):
    return k.VECTOR2I(*[round(i * 1e6) for i in p])


def key(o):
    return o.m_Uuid.AsString()


def local_mask(via):
    layer = k.In4_Cu
    radius = max(
        via.GetDrillValue() / 2 + 250500,
        via.GetWidth(layer) / 2 + 200500 if via.FlashLayer(layer) else 0,
    )
    radius = radius / math.cos(math.pi / 24) + 10
    x, y = via.GetPosition()
    path = k.SHAPE_LINE_CHAIN()
    for j in range(24):
        phi = (j + 0.5) * math.pi / 12
        path.Append(
            k.VECTOR2I(round(x + radius * math.cos(phi)), round(y + radius * math.sin(phi)))
        )
    path.SetClosed(True)
    p = k.SHAPE_POLY_SET()
    p.AddOutline(path)
    return p


def track(axis, net, plane, items):
    missing = []
    local = []
    objects = set()
    for t, uid, n, g, limit, via in items:
        if n == net:
            if via:
                local.append(local_mask(t))
                if not t.FlashLayer(k.In3_Cu):
                    missing.append(uid)
            continue
        if any(s.Distance(g) < limit for s in axis):
            objects.add(uid)
    off = 0
    for s in axis:
        shape = k.SHAPE_POLY_SET()
        k.SHAPE_SEGMENT(s, 76200).TransformToPolygon(shape, 25, k.ERROR_OUTSIDE)
        shape.BooleanSubtract(plane)
        for mask in local:
            shape.BooleanSubtract(mask)
        off += shape.Area()
    return sorted(objects), sorted(missing), round(off / 1e6, 5)


def main(output):
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert k.GetBuildVersion() == "10.0.7"
    root = Path(__file__).resolve().parents[4]
    folder = (root / "results" / output).resolve()
    assert folder.is_relative_to((root / "results").resolve())
    m = root / "hardware/phoenix-g1/migration-rk3562"
    outputs = {}
    files = sorted(folder.glob("*um.json"))
    assert files
    identity = read(files[0])["identity"]
    source = m / identity["checkpoint"]
    assert digest(source) == identity["manifest"]
    manifest = read(source)
    pcb = source.parent / manifest["board"]
    assert digest(pcb) == manifest["sha256"] == identity["pcb"]
    for suffix, field in [(".kicad_dru", "rules_sha256"), (".kicad_pro", "project_sha256")]:
        assert digest(pcb.with_suffix(suffix)) == manifest[field]
    board = k.LoadBoard(str(pcb))
    board.BuildConnectivity()
    conn = board.GetConnectivity()
    (ref,) = [
        z for z in board.Zones() if z.GetNetname() == "GND" and z.HasFilledPolysForLayer(k.In4_Cu)
    ]
    plane = k.SHAPE_POLY_SET(ref.GetFilledPolysList(k.In4_Cu))
    plane.Unfracture()
    items = []
    layer = k.In3_Cu
    for t in board.GetTracks():
        via = isinstance(t, k.PCB_VIA)
        if via:
            g = t.GetPosition()
            limit = 38100 + max(
                t.GetDrillValue() // 2 + 250000,
                t.GetWidth(layer) // 2 + 76200 if t.FlashLayer(layer) else 0,
            )
        elif t.GetLayer() == layer:
            assert not isinstance(t, k.PCB_ARC)
            g = k.SEG(t.GetStart(), t.GetEnd())
            limit = t.GetWidth() // 2 + 114300
        else:
            continue
        items.append((t, key(t), t.GetNetname(), g, limit, via))
    vias = {uid: t for t, uid, n, g, limit, via in items if via}
    for path in files:
        r = read(path)
        assert r["identity"] == identity and r["diagnostic_only"] and r["cad_closures"] == 0
        if not r["best"]:
            outputs[path.name] = {"no_pair": True}
            continue
        checks = {}
        axes = []
        for rec in r["best"]["paths"]:
            assert rec["layer"] == "In3.Cu"
            positions = list(map(nm, rec["points"]))
            # KiCad 10 on this Mac bundles Python 3.9 (no itertools.pairwise).
            seg = [k.SEG(positions[j - 1], positions[j]) for j in range(1, len(positions))]
            axes.append(seg)
            info = r["launches"][rec["id"]]
            for i, where in enumerate([positions[0], positions[-1]]):
                v = vias[info["returns"][i]["uuid"]]
                assert v.GetNetname() == rec["net"] and v.GetPosition() == where
                (padname,) = info["pads"][i]
                ref, num = padname.split(".")
                pad = board.FindFootprintByReference(ref).FindPadByNumber(num)
                assert key(pad) in {key(o) for o in conn.GetConnectedItems(v)}
            objs, missing, projection = track(seg, rec["net"], plane, items)
            assert objs == sorted(i["uuid"] for i in rec["hits"]), (rec["id"], objs, rec["hits"])
            assert missing == sorted(rec["missing"])
            assert projection == 0, (rec["id"], projection)
            checks[rec["id"]] = {
                "axis_segments": len(seg),
                "contacts_verified": 2,
                "other_tracks_or_vias": objs,
                "missing_annuli": missing,
                "uncovered_sum_um2": projection,
            }
        spacing = min(s.Distance(t) for s in axes[0] for t in axes[1])
        assert spacing >= 152400 and abs(spacing - r["best"]["distance_um"] * 1000) <= 3
        outputs[path.name] = {"digest": digest(path), "checks": checks, "min_axis_nm": spacing}
        print(path.name, "OK", spacing, "nm")
    assert digest(pcb) == identity["pcb"]
    result = {
        "pcb": identity["pcb"],
        "kicad": k.GetBuildVersion(),
        "results": outputs,
        "mode": "read-only snapshot / In3 segments, vias, endpoints, In4 projection",
    }
    (folder / "native-check.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
