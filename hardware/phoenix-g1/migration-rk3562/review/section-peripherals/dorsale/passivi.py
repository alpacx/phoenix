"""Route a passive-only coupon across a synthetic front-layer cut."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path("hardware/phoenix-g1/tools").resolve()))
import route_open_join as router

cut_y = float(sys.argv.pop(1))
build_masks = router.build


def build_with_front_cut(board, grid, *args):
    track, via, own = build_masks(board, grid, *args)
    cut = abs(grid.Y - cut_y) <= 0.075
    track[router.NAMES["F"]] |= cut
    via |= cut
    return track, via, own


router.build = build_with_front_cut
router.main()
