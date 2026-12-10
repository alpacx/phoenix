"""One fixed-centre via diameter per fresh K3 board. All distances in nm internally."""
import sys
import pcbnew as p
from coupons import ROOT, record, save
from screen import ALL_COPPER, RESERVES, uid
from verify import load

target = '56799394-36fe-58ac-a2b1-992bf9d3c241'
for name in sys.argv[2:]:
    diameter = int(name.split('-')[1])*1000
    assert diameter in (470000, 500000)
    folder = ROOT / name
    board = load(ROOT / 'control/phy-joint.kicad_pcb')
    via, = [v for v in board.GetTracks() if uid(v) == target]
    assert list(via.GetPosition()) == [27412000,8350000]
    assert via.GetNetname() == '+1V1_LPDDR4' and via.GetDrillValue() == 200000
    assert all(via.GetWidth(layer)==450000 and via.FlashLayer(layer) for layer in ALL_COPPER)
    box = via.GetBoundingBox()
    box.Inflate(250000)  # 475 µm radius includes the larger antipad.
    for bounds in RESERVES.values():
        x1,y1,x2,y2 = bounds
        assert not box.Intersects(p.BOX2I(p.VECTOR2I(x1,y1),p.VECTOR2I(x2-x1,y2-y1)))
    items = sorted((record(board,t) for t in [*board.GetTracks(),*board.GetPads()] if
                    box.Intersects(t.GetBoundingBox())), key=lambda o:o['uuid'])
    save(folder/'delta.json', dict(via_uuid=target, window_nm=[list(box.GetOrigin()),list(box.GetEnd())],
        net=via.GetNetname(), fixed_centre_nm=list(via.GetPosition()), fixed_drill_nm=200000,
        old_diameter_nm=450000,new_diameter_nm=diameter,objects_before=items,
        zone_uuids=[uid(z) for z in board.Zones()],removed_objects=[]))
    via.SetWidth(diameter)
    assert all(via.GetWidth(layer)==diameter for layer in ALL_COPPER)
    board.BuildConnectivity()
    p.ZONE_FILLER(board).Fill(board.Zones())
    p.SaveBoard(str(folder/'phy-joint.kicad_pcb'),board)
