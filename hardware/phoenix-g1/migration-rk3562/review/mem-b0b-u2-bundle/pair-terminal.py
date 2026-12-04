"""Probe the nominal .20/.20 terminal pair on the two full group witnesses."""
import json
from pathlib import Path
import sys

N, P = "LPDDR4_DQS0N_B", "LPDDR4_DQS0P_B"
source,dest = map(Path,sys.argv[1:3])
lift = float(sys.argv[3]) if len(sys.argv)>3 else 0.
raw = json.loads(source.read_text())
routes = raw["routes"]
if raw["face"] == "east":
    routes[N][-2:] = [[6,28.25,13.36],[6,28.7,13.36]]
    routes[P][-2:] = [[6,28.0,13.55],[6,28.21,13.76],[6,28.7,13.76]]
else:
    routes[N][-1:] = [[8,25.0,13.5],[8,24.95,13.55],[8,24.4,13.55]]
    routes[P][-5:] = [[8,25.15,13.9],[8,25.1,13.95],[8,24.4,13.95]]
raw["width_overrides"] = {net:{str(len(routes[net])-2):.20} for net in (N,P)}
dest.write_text(json.dumps(raw,indent=2,sort_keys=True)+"\n")
