"""Recheck the remaining UART/I2C exits and compare native fabrication drill files."""
import pcbnew as k
from delta import ROOT, board, digest, save_json
from audit import load
from escape import screen, WINDOW

def main():
    report = {}
    for stage in ("base","candidate","shoulders"):
        b = load(board(stage))
        folder = ROOT/stage/"minimal"
        folder.mkdir(exist_ok=True)
        writer = k.EXCELLON_WRITER(b)
        writer.SetFormat(True)
        writer.SetOptions(False,True,k.VECTOR2I(0,0),True)
        writer.SetRouteModeForOvalHoles(True)
        assert writer.CreateDrillandMapFilesSet(str(folder),True,False)
        path = folder/"phy-joint.drl"
        assert path.read_bytes()==(ROOT/"base/minimal"/path.name).read_bytes()
        windows = {"U1.Y25":((47.8,22.2),(51,23.6)), "U1.Y26":((47.8,22.2),(51,23.6)),
                   "U10.B1":((59.15,22.15),(66.8,23.5)), "U10.A3":((59.15,22.15),(66.8,23.5)), "J3.25":WINDOW}
        rows = {name:screen(b,name,*window)["fixed_board"] for name,window in windows.items()}
        assert rows["J3.25"]["terminal_via_inside"]
        assert all(r["reachable_center_um2"]==0 for n,r in rows.items() if n!="J3.25")
        report[stage] = dict(minimal_excellon_raw_sha256=digest(path),access=rows)
    save_json(ROOT/"continuation.json",report)

if __name__=="__main__":
    main()
