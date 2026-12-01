"""Find separated component courtyards for the shifted C522 supply branch."""
import json
import sys
import pcbnew as pcb

board = pcb.LoadBoard(sys.argv[1])
poses = [json.loads(open(path).readline()) for path in sys.argv[2:]]
r523 = board.FindFootprintByReference('R523')
r511 = board.FindFootprintByReference('R511')
layer = pcb.B_Cu
r523.Flip(r523.GetPosition(), pcb.FLIP_DIRECTION_LEFT_RIGHT)
def courts(footprint, trial):
    boxes = []
    for x, y, angle in trial:
        footprint.SetPosition(pcb.VECTOR2I(x, y))
        footprint.SetOrientationDegrees(angle)
        boxes.append(((x, y, angle), footprint.GetCourtyard(layer).BBox()))
    return boxes
x, y = tuple(r511.GetPosition())
original = (x, y, r511.GetOrientationDegrees())
output = []
for pose511, pose523 in zip(poses[::2], poses[1::2]):
    assert pose511['bend_nm'] == pose523['bend_nm']
    a = courts(r511, pose511['copper_clear_poses'])
    b = courts(r523, pose523['copper_clear_poses'])
    fixed = courts(r511, [original])[0][1]
    viable_fixed = [pose for pose, box in b if not box.Intersects(fixed)]
    viable_joint = [[first, second] for first, box in a for second, other_box in b if not box.Intersects(other_box)]
    output.append(dict(bend_nm=pose511['bend_nm'], fixed=viable_fixed,joint=viable_joint))
print(json.dumps(output),flush=True)
