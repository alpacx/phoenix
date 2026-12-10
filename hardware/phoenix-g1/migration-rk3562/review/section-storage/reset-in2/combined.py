"""Carry the verified C8001 delta onto the USB coupon after RESET_N rollback."""
import sys
import coupon
import replay as cad

name = 'combined'
local = cad.root / 'south-inset' / cad.source.name
usb = coupon.board_path('rollback-usb')
out = coupon.board_path(name)
if sys.argv[1] == 'prepare':
    reference = cad.load(usb)
    assert cad.retained(reference, [coupon.reset])
    inventory = {key: cad.records(path.read_text())[key] for path, key in
                 ((usb, cad.capacitor_id), (usb, cad.stub_id))}
    out = coupon.blank(name, usb.parent)
    cad.write(out.with_name('before.json'), {
        'base': cad.sha(cad.source), 'USB_after_restore': cad.sha(usb), 'C8001_delta_board': cad.sha(local),
        'before': inventory, 'objects': coupon.inventory(reference)['reset_objects'],
    })
    cad.write_combined_layout(cad.source, local, usb, out)
else:
    board = cad.load(out)
    ref = cad.load(usb)
    pairs = cad.read(cad.layout / 'layout-c1612-r1503.json')['verified_pairs']
    cad.check_connectivity(board, pairs)
    before, after = [cad.records(p.read_text()) for p in (usb, out)]
    changed = sorted(k for k in before if before[k] != after[k])
    assert before.keys() == after.keys() and set(changed) == {cad.capacitor_id, cad.stub_id}
    assert coupon.groups(ref) == coupon.groups(board) and cad.plane(ref) == cad.plane(board)
    fresh = cad.read(cad.root / 'fresh.json')
    drc = cad.read(out.with_name('drc.json'))
    assert cad.signatures(drc) == cad.signatures(fresh) == cad.signatures(cad.read(out.with_name('refill.json')))
    assert sum(cad.signatures(drc).values()) == 121 and cad.retained(board, [coupon.reset])
    assert len(drc['unconnected_items']) == 287 and len(set(map(cad.net,drc['unconnected_items']))) == 189
    assert cad.sha(out) == cad.sha(cad.root/'south-inset-usb'/cad.source.name)
    cad.write(cad.root/'combined.json', {
        'parent': cad.sha(cad.source), 'rollback_usb': cad.sha(usb),
        'sha256': cad.sha(out), 'changed_from_USB_by_uuid': changed,
        'same_as_previous_C8001_plus_USB': True, 'refill_reload_DRC': 121,
        'opens': 287, 'open_nets': 189, 'STORAGE_opens': sum(cad.select(v) for v in drc['unconnected_items']),
        'reset_restored': coupon.reset, 'retained_pairs': len(pairs), 'USB': 4,
        'physical_groups': len(coupon.groups(board)), 'In1_In4_match_USB_parent': True,
        'C8001_center_mm': cad.xy(board.FindFootprintByReference('C8001').GetPosition()),
    })
