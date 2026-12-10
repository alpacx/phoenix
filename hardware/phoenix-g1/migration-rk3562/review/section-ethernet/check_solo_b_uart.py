import json
import pcbnew
import sys

def connections(path):
    board = pcbnew.LoadBoard(path)
    board.BuildConnectivity()
    result = {}
    for ref, pins in (("U1", ("Y25", "Y26")), ("J3", ("25", "26"))):
        fp = board.FindFootprintByReference(ref)
        for pin in pins:
            pad = fp.FindPadByNumber(pin)
            result[f"{ref}.{pin}"] = {
                "net": pad.GetNetname(),
                "uuid": pad.m_Uuid.AsString(),
                "connected_uuids": sorted(item.m_Uuid.AsString() for item in
                                          board.GetConnectivity().GetConnectedItems(pad)),
            }
    return result

parent, refill, usb = map(connections, sys.argv[1:])
assert parent == refill == usb
print(json.dumps(parent, indent=2))
