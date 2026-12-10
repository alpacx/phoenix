"""Refill isolated in-memory launches and measure loss beneath existing tracks."""
import json
import pcbnew as k
from delta import ROOT, board, key, uid, xy, terminal, RX, point, save_json, digest
from audit import load, reference

screen=json.loads((ROOT/"screen.json").read_text())
sites=screen["eligible_xy_mm"]
before=load(board("rail"))
subset=sites
pad=terminal(before,"J3.26")
save_json(ROOT/"sweep-before.json",dict(source=digest(board("rail")),terminal=uid(pad),
    start_mm=xy(pad.GetPosition()),net=RX,track=key("rx"),pth=key("via"),
    endpoints_mm=subset,existing_objects_changed=[],rail_inventory="rx/before.json"))
results=[]
for center in subset:
    # Construct only new RX objects on a fresh instance of the serialized rail.
    b=load(board("rail"))
    t=k.PCB_TRACK(b)
    t.SetUuid(k.KIID(key("rx")))
    t.SetLayer(k.F_Cu)
    t.SetNet(b.FindNet(RX))
    t.SetWidth(200000)
    t.SetStart(pad.GetPosition())
    t.SetEnd(point(center))
    b.Add(t)
    via=k.PCB_VIA(b)
    via.SetUuid(k.KIID(key("via")))
    via.SetNet(b.FindNet(RX))
    via.SetWidth(450000)
    via.SetDrill(200000)
    via.SetPosition(point(center))
    b.Add(via)
    k.ZONE_FILLER(b).Fill(b.Zones())
    audit=reference(before,b,center)
    loss=[r for row in audit.values() for r in row["tracks"] if not r["new"]]
    results.append(dict(xy_mm=center,loss_existing_tracks_um2=[
        [r["uuid"],r["outside_450um_um2"]] for r in loss],
        worst_outside_450um_um2=max((r["outside_450um_um2"] for r in loss),default=0)))
save_json(ROOT/"return-screen.json",results)
