"""Conservative courtyard packing test for the reserved north window."""
from math import cos, radians, sin

# The courtyard rectangles are read from the hashed PCB and checked in audit.py.
# Rounding to 2 degrees and 0.02 mm introduces at most 0.010 mm translation
# and 2*sin(0.5 degrees)*1.047 mm rotation. Shrinking each half-side
# by 0.030 mm makes the rounded rectangle a subset of the original.
SHRINK = 0.030
LEFT, RIGHT, TOP, BOTTOM = 72.7, 76.4, 4.65, 7.25
BANK_LEFT, BANK_TOP, BANK_BOTTOM = 74.3, 5.02, 6.98
EPS = 1e-8


def poses(length, width):
    a, b = length / 2 - SHRINK, width / 2 - SHRINK
    results = []
    for angle in range(0, 180, 2):
        c, s = cos(radians(angle)), sin(radians(angle))
        corners = [(a*c-b*s, a*s+b*c), (-a*c-b*s, -a*s+b*c),
                   (-a*c+b*s, -a*s-b*c), (a*c+b*s, a*s-b*c)]
        hx = max(abs(x) for x, y in corners)
        hy = max(abs(y) for x, y in corners)
        for yi in range(232, 364):
            y = yi * 0.02
            if y - hy < TOP - EPS or y + hy > BOTTOM + EPS:
                continue
            # Clip the rectangle to the Y span occupied by C442.
            crossing = [x for x, v in corners if BANK_TOP <= y+v <= BANK_BOTTOM]
            for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
                for edge in (BANK_TOP-y, BANK_BOTTOM-y):
                    if min(y1,y2) < edge < max(y1,y2):
                        crossing.append(x1 + (edge-y1)*(x2-x1)/(y2-y1))
            # C442 extends past the right edge, so clearing its left edge is required.
            lo, hi = LEFT+hx, min(RIGHT-hx, BANK_LEFT-max(crossing))
            if lo <= hi+EPS:
                results.append((y, lo, hi, c, s, a, b))
    return results


def separates(first, second, dx):
    y1, _, _, c1, s1, a1, b1 = first
    y2, _, _, c2, s2, a2, b2 = second
    dy = y2-y1
    dot = abs(c1*c2+s1*s2)
    cross = abs(c1*s2-s1*c2)
    return (
        abs(dx*c1+dy*s1) >= a1+a2*dot+b2*cross-EPS
        or abs(-dx*s1+dy*c1) >= b1+a2*cross+b2*dot-EPS
        or abs(dx*c2+dy*s2) >= a2+a1*dot+b1*cross-EPS
        or abs(-dx*s2+dy*c2) >= b2+a1*cross+b1*dot-EPS
    )


def screen():
    resistor, capacitor = poses(1.86, 0.94), poses(1.82, 0.92)
    for r in resistor:
        for c in capacitor:
            # At fixed angles and heights, any separating-axis projection is
            # affine in dx. Its largest magnitude is at an interval endpoint.
            if separates(r, c, c[1]-r[2]) or separates(r, c, c[2]-r[1]):
                return {'single_poses': [len(resistor), len(capacitor)],
                        'separable_example': [r, c]}
    return {'single_poses': [len(resistor), len(capacitor)], 'separable_example': None,
            'pose_pairs': len(resistor)*len(capacitor), 'shrink_mm': SHRINK,
            'angle_step_deg': 2, 'y_step_mm': 0.02}


if __name__ == '__main__':
    import json
    print(json.dumps(screen(), indent=2))
