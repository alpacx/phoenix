#!/usr/bin/env python3
"""Certify a swept XY envelope and robust annular contact in a bounded J2 model."""
import argparse
import hashlib
import json
from math import atan, cos, degrees, hypot, pi, radians, sin, tan
from pathlib import Path

ERROR = .25
CLEARANCE = .25
GUARD = .002  # More than the native extraction's 1 µm polygon error.
STROKE = 3.0
PIN_HEIGHT = 2.0
LIP = .08
WIRE_RADIUS = .125
GRID = .025
COVER = GRID / 2**.5
ROI = (68, 10, 90, 30)
ANGLES = range(0, 360, 15)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def vector(a, b):
    return tuple(y-x for x, y in zip(a, b))


def polar(radius, degrees):
    angle = radians(degrees)
    return radius*cos(angle), radius*sin(angle)


def obstacle_planes(center, obstacles):
    """Lower bounds from supporting planes of conservative obstacle footprints."""
    planes = []
    for name, geometry, radius in obstacles:
        if radius is None:
            x, y, X, Y = geometry
            nearest = (min(X, max(x, center[0])), min(Y, max(y, center[1])))
            radius = 0
        else:
            nearest = geometry
        direction = vector(center, nearest)
        distance = hypot(*direction)
        assert distance > radius, name
        planes.append((name, tuple(v/distance for v in direction), distance-radius))
    return planes


def limit_planes(center):
    x, y = center
    a, b, A, B = ROI
    return [('limite rilievo x68', (-1, 0), x-a),
            ('Edge.Cuts x90', (1, 0), A-x),
            ('limite rilievo y10', (0, -1), y-b),
            ('limite rilievo y30', (0, 1), B-y)]


def clip(vertices, normal, bound):
    clipped = []
    for a, b in zip(vertices, vertices[1:] + vertices[:1]):
        da, db = dot(a, normal)-bound, dot(b, normal)-bound
        if da <= 0:
            clipped.append(a)
        if (da <= 0) != (db <= 0):
            t = da/(da-db)
            clipped.append(tuple(x+t*(y-x) for x, y in zip(a, b)))
    return clipped


def contact_cover(points, inner, outer):
    """A fixed witness per grid cell covers the entire radial error disk."""
    cells = [(x*GRID, y*GRID) for x in range(-10, 11) for y in range(-10, 11)
             if hypot(max(0, abs(x)*GRID-GRID/2),
                      max(0, abs(y)*GRID-GRID/2)) <= ERROR+1e-12]
    minimum = float('inf')
    for dx, dy in cells:
        best = max((min(r-inner, outer-r)-COVER
                    for r in (hypot(x+dx, y+dy) for x, y in points)),
                   default=-1)
        if best < 0:
            return None
        minimum = min(minimum, best)
    return len(cells), minimum


def feed(points, planes, shift, bore):
    """Guide-free wire finishes on the lip through an assumed feed channel."""
    candidates = []
    for end in points:
        radius = hypot(*end)
        if radius < bore+WIRE_RADIUS+.01:
            continue
        for azimuth in ANGLES:
            slope = polar(.16, azimuth)
            if dot(end, slope) < 0:
                continue  # Keep the wire cylinder out of the terminal bore.
            top = tuple(x+STROKE*v for x, v in zip(end, slope))
            margin, name = min(
                (distance-max(dot(end, n), dot(top, n))-max(0, dot(shift, n))
                 -WIRE_RADIUS-ERROR-GUARD, name)
                for name, n, distance in planes)
            if margin >= CLEARANCE:
                candidates.append((margin, name, azimuth, end, top))
    return sorted(candidates, reverse=True)


def trial(planes, pin, drill, land, tilt, azimuth, clipped):
    shift = polar(STROKE*tan(radians(tilt)), azimuth)
    bore = pin + ERROR + .02 + PIN_HEIGHT*tan(radians(tilt))
    constraints = [(name, n, dist-max(0, dot(shift, n))-ERROR-CLEARANCE-GUARD)
                   for name, n, dist in planes]
    limit, limiter = min((bound, name) for name, _, bound in constraints)
    blank = land + .22
    outer = blank if clipped else min(blank, limit)
    result = {'tilt_deg': tilt, 'azimuth_deg': azimuth,
              'round_max_diameter_mm': max(0, 2*limit),
              'round_limiter': limiter,
              'round_min_diameter_mm': 2*(bore+LIP),
              'round_required_od_reduction_mm': max(0, 2*(bore+LIP-limit)),
              'bore_diameter_mm': 2*bore}
    if outer < bore+LIP or bore >= land:
        return result | {'failure': 'alesaggio, parete o contatto nominale'}

    profile = [polar(outer, i*360/128) for i in range(128)]
    for _, n, bound in constraints:
        profile = clip(profile, n, bound)
    # A lip witness has at least 0.02 mm of metal around it on the face.
    inset = LIP/2
    radial_samples = [bore+inset + .025*i
                      for i in range(1+int((outer-bore-2*inset)/.025))]
    samples = (polar(r, a) for r in radial_samples if r <= outer*cos(pi/128)-inset
               for a in range(0, 360, 5))
    witnesses = [p for p in samples if all(dot(p, n) <= bound-inset
                                           for _, n, bound in constraints)]
    cover = contact_cover(witnesses, drill, land)
    if cover is None:
        return result | {'failure': 'contatto robusto non dimostrato'}
    for wire in feed(witnesses[::2], planes, shift, bore):
        # Exclude the channel intersection with the horizontal contact face.
        channel_radius = WIRE_RADIUS*hypot(1, .16)+.01
        remaining = [p for p in witnesses
                     if hypot(*vector(p, wire[3])) >= channel_radius+inset]
        cover = contact_cover(remaining, drill, land)
        if cover is not None:
            break
    else:
        return result | {'failure': 'accesso filo e contatto dopo il canale non dimostrati'}
    margin, name = min((dist-max(dot(v, n) for v in profile)-max(0, dot(shift, n))
                        -ERROR-GUARD, name) for name, n, dist in planes)
    result.update({
        'blank_diameter_mm': 2*outer,
        'profile_dimensions_mm': [max(a)-min(a) for a in zip(*profile)],
        'clipped_sides': [{'obstacle': name, 'normal_xy': n,
                           'maximum_support_from_center_mm': bound,
                           'blank_radial_reduction_mm': outer-bound}
                          for name, n, bound in constraints if bound < outer-1e-9],
        'start_offset_xyz_mm': [*shift, STROKE],
        'tip_clearance_mm': margin, 'tip_obstacle': name,
        'contact_cells': cover[0], 'min_contact_witness_inset_mm': cover[1],
        'nominal_contact_xy_relative_mm': max(
            remaining, key=lambda p: min(hypot(*p)-drill, land-hypot(*p))),
        'wire': {'azimuth_deg': wire[2], 'tilt_deg': degrees(atan(.16)),
                 'end_xyz_relative_mm': [*wire[3], 0],
                 'entry_xyz_relative_mm': [*wire[4], STROKE],
                 'clearance_mm': wire[0], 'obstacle': wire[1]},
    })
    return result


def study(data, via_flashes):
    targets = data['targets']
    obstacles = []
    for row in data['obstacles']:
        if row['layer'] != 'npth':
            obstacles.append((row['name']+' '+row['layer'], row['bounds_xyxy'], None))
    for row in data['npth']:
        obstacles.append((row['id'], row['center_xy'], row['drill_mm']/2))
    obstacles.extend(via_flashes)
    output = {}
    for label, pad in targets.items():
        center = pad['center_xy']
        other_lands = []
        for other, item in targets.items():
            if other == label:
                continue
            x, y = item['center_xy']
            radius = item['land_xy_mm'][0]/2 + max(0, item['mask_expansion_mm'])
            shape = ((x-radius, y-radius, x+radius, y+radius), None) if (
                item['land_shape'] == 'rect') else ((x, y), radius)
            other_lands.append(('J2.'+other, *shape))
        planes = obstacle_planes(center, obstacles+other_lands)+limit_planes(center)
        planes.sort(key=lambda plane: plane[2])
        # Beyond this bound a plane cannot constrain the face or the wire.
        land = min(pad["land_xy_mm"])/2
        reach = land+.22+STROKE*(tan(radians(10))+.16)+WIRE_RADIUS
        planes = [plane for plane in planes
                  if plane[2] <= planes[0][2]+reach+ERROR+CLEARANCE+GUARD]
        pin = (hypot(1.2, .5) if label.startswith('SHIELD') else hypot(.5, .5))/2+.05
        drill = pad['drill_mm']/2
        assert pad['mask_expansion_mm'] >= 0
        assert pin <= drill
        attempts = {}
        for name, tilt, clipped in [('tonda verticale', 0, False),
                                    ('sagomata verticale', 0, True),
                                    ('sagomata 1 grado', 1, True),
                                    ('sagomata 5 gradi', 5, True),
                                    ('sagomata 10 gradi', 10, True)]:
            candidates = [trial(planes, pin, drill, land, tilt, az, clipped)
                          for az in (range(0, 360, 45) if tilt else [0])]
            passes = [row for row in candidates if 'failure' not in row]
            best = max(passes, key=lambda row: (min(row['tip_clearance_mm'],
                                                  row['wire']['clearance_mm']),
                                              row['min_contact_witness_inset_mm']),
                       default=None)
            attempts[name] = {
                'azimuths_tested': len(candidates),
                'azimuths_passed': len(passes),
                'result': best or candidates[0],
                'other_outcomes': [{k: row[k] for k in ('azimuth_deg', 'round_limiter',
                                                       'round_max_diameter_mm')}
                                   | {'failure': row.get('failure')}
                                   for row in candidates if row is not best],
            }
        output[label] = {'center_xy_mm': center, 'drill_mm': 2*drill,
                         'land_inscribed_diameter_mm': 2*land,
                         'pin_envelope_diameter_mm': 2*pin, 'hypotheses': attempts}
    return output


def exposed_vias(data, mask_path):
    """Identify surveyed rear vias with actual circular flashes in B.Mask."""
    import re
    apertures = {}
    flashes = {}
    active = None
    for line in mask_path.read_text().splitlines():
        if match := re.fullmatch(r'%ADD(\d+)C,([0-9.]+)\*%', line):
            apertures[int(match[1])] = float(match[2])
        elif match := re.fullmatch(r'D(\d+)\*', line):
            active = int(match[1])
        elif match := re.fullmatch(r'X(-?\d+)Y(-?\d+)D03\*', line):
            flashes[(int(match[1]), int(match[2]))] = active
    assert flashes and apertures
    exposed = []
    for via in data['vias_reaching_back_in_roi']:
        x, y = via['center_xy']
        code = flashes.get((round(x*1e6), round(-y*1e6)))
        if code is not None:
            exposed.append((f'via {x:g},{y:g}', (x, y), apertures[code]/2))
    return exposed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('board', 'manifest', 'pallet', 'mask', 'usb'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    data = json.loads(args.pallet.read_text())
    manifest = json.loads(args.manifest.read_text())
    assert digest(args.board) == data['pcb_sha256'] == manifest['sha256']
    assert digest(args.manifest) == data['manifest_sha256']
    usb = json.loads(args.usb.read_text())
    assert args.usb.read_bytes() == args.board.with_name('usb.json').read_bytes()
    assert len(data['targets']) == data['cam_cross_check']['pth_and_copper_flashes'] == 16
    assert len(data['npth']) == data['cam_cross_check']['npth_without_copper_flash'] == 2
    vias = exposed_vias(data, args.mask)
    results = study(data, vias)
    print(json.dumps({
        'pcb_sha256': digest(args.board), 'manifest_sha256': digest(args.manifest),
        'kicad': data['kicad'], 'drc_replay': data['drc_signatures_match'],
        'cam': data['cam_cross_check'], 'usb_replay': usb,
        'closed_joins': 0, 'rear_copper_segments_in_roi': data['bc_segments_intersecting_roi'],
        'rear_via_flashes': vias, 'settings': {
            'xy_registration_mm': ERROR, 'minimum_clearance_mm': CLEARANCE,
            'geometry_guard_mm': GUARD, 'swept_stroke_mm': STROKE,
            'maximum_pin_projection_mm_assumed': PIN_HEIGHT,
            'wire_diameter_mm': 2*WIRE_RADIUS, 'lip_mm': LIP,
        }, 'terminals': results,
    }, indent=2))


if __name__ == '__main__':
    main()
