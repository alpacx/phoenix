"""Measure and visualize a candidate daughter outline as a separate mechanical artifact."""
import json
import math
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon as PatchPolygon, Rectangle
import shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

REVIEW = Path(__file__).resolve().parent
MIGRATION = REVIEW.parents[1]
CONNECTORS = MIGRATION / 'review/mech-connector-envelopes/envelopes.json'
SOCKET_RESERVE = (61.5, 0, 73.5, 5)
THERMAL_RESERVE = (34, 11, 52, 29)
MOUNT_RADIUS = 2.7
EDGE_BAND = .5
DAUGHTER_Z, THICKNESS = 3.5, 1.0
UNDERHANG_BUDGET, STACK_MARGIN = .5, .3

def rounded(value):
    return round(value, 6)

def bbox3(pcb):
    a, b = pcb
    return box(a[0], a[1], b[0], b[1])

def centered(center, sx, sy):
    x, y = center
    return box(x-sx/2, y-sy/2, x+sx/2, y+sy/2)

def valid_layers(plate, fixture, socket, thermal, scene):
    assert plate.is_valid and not plate.interiors and plate.area > 0
    assert Polygon(scene['base_outline_xy_mm']).covers(plate)
    for position in fixture.values():
        assert plate.covers(position.buffer(MOUNT_RADIUS, quad_segs=96))
    assert plate.covers(socket) and not plate.intersects(thermal)

def lines_for_cut(polygon, y):
    raw = polygon.intersection(LineString([(-5,y), (95,y)]))
    if raw.is_empty:
        return []
    parts = [raw] if raw.geom_type == 'LineString' else list(raw.geoms)
    return [(piece.bounds[0], piece.bounds[2]) for piece in parts if piece.geom_type == 'LineString']

def render(destination, board, shape, locations, roles, boxes, fixtures, useful):
    ink, gray = '#eef5fa', '#a7b7c8'
    background, panel = '#131e2c', '#192838'
    boardcolor, boardedge, daughtercolor = '#284641', '#63928a', '#69a9df'
    style = {'font.family':'DejaVu Sans', 'font.size':10, 'text.color':ink,
             'axes.labelcolor':gray, 'xtick.color':gray, 'ytick.color':gray,
             'axes.edgecolor':'#4c647c'}
    with plt.rc_context(style):
        fig = plt.figure(figsize=(14,9), facecolor=background)
        gs = fig.add_gridspec(3, 1, height_ratios=(2.65, 1, .9),
                              top=.88, bottom=.08, left=.10, right=.965, hspace=.45)
        fig.text(.10,.945,'Proposta figlia · copertura e sezioni',fontsize=23,fontweight='bold')
        fig.text(.10,.91,'Phoenix LCSC  |  Datum PCB top Z = 0  |  Quote in mm  |  Studio meccanico',color=gray)
        top = fig.add_subplot(gs[0], facecolor=panel)
        top.set_aspect('equal')
        top.add_patch(PatchPolygon(board['base_outline_xy_mm'],facecolor=boardcolor,edgecolor=boardedge,lw=1.3))
        top.add_patch(PatchPolygon(list(shape.exterior.coords),facecolor=daughtercolor,edgecolor='#a1d9ff',
                                   lw=2,alpha=.72))
        for zone, color, label in ((roles['thermal'], '#f5bc63','Riserva termica 18 × 18'),
                                   (roles['socket'], '#9febbf','J3 · inviluppo riservato socket')):
            x0,y0,x1,y1=zone.bounds
            top.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fill=False,
                                    edgecolor=color,linestyle='--',linewidth=1.7))
            if label.startswith("J3"):
                top.annotate(label,(x1,y1),xytext=(x1+3,-1.7),
                             arrowprops={'arrowstyle':'-', 'color':color},color=color,fontsize=8)
            else:
                top.text(x0-1,y1+2,label,color=color,fontsize=8)
        for ref, (geom,color) in boxes.items():
            x,y,X,Y=geom.bounds
            top.add_patch(Rectangle((x,y),X-x,Y-y,facecolor=color,edgecolor=color,alpha=.68))
            top.text((x+X)/2,(y+Y)/2,ref,ha='center',va='center',fontsize=9,fontweight='bold')
        for ref, pt in fixtures.items():
            x,y=pt.coords[0]
            top.add_patch(Circle((x,y),MOUNT_RADIUS,facecolor='none',edgecolor='#f6d680',lw=1.2))
            top.add_patch(Circle((x,y),1.1,facecolor=background,edgecolor='#f6d680',lw=1))
            top.annotate(ref,(x,y),xytext=(x, y+4.3),ha='center',color='#ffe29f',fontsize=8)
        for yy, text in ((2.5,'B–B'),(20,'A–A')):
            top.plot([-3,93],[yy,yy],color=gray,ls=':',lw=.8)
            top.text(93,yy,text,va='center',fontsize=8,color=gray)
        top.text(59.75, 17.8, f'{useful:.1f} mm² utili', ha='center',color=ink,fontsize=9)
        top.set(xlim=(-3,98),ylim=(41,-3),xlabel='X PCB',ylabel='Y PCB')
        top.grid(alpha=.12,linewidth=.7)

        for idx, (yy,label) in enumerate(((20,'A–A · Y = 20  |  passaggio U1 e connettori laterali'),
                                         (2.5,'B–B · Y = 2,50  |  piano figlia e unione DF40'))):
            ax=fig.add_subplot(gs[idx+1],facecolor=panel)
            ax.set_title(label,loc='left',color=ink,fontsize=11,fontweight='bold',pad=8)
            ax.add_patch(Rectangle((0,-1.6),90,1.6,facecolor=boardcolor,edgecolor=boardedge,lw=1))
            ax.axhline(DAUGHTER_Z,ls=':',lw=1,color='#cad7e4')
            for x0,x1 in lines_for_cut(shape,yy):
                ax.add_patch(Rectangle((x0,DAUGHTER_Z),x1-x0,THICKNESS,
                                       facecolor=daughtercolor,edgecolor='#a1d9ff',lw=1))
            for ref, (geom,color) in boxes.items():
                x,y,X,Y=geom.bounds
                if y<=yy<=Y:
                    z=locations[ref]
                    ax.add_patch(Rectangle((x,0),X-x,z,facecolor=color,edgecolor=color,alpha=.76))
                    ax.text((X+x)/2,z+.32,ref,fontsize=8,ha='center',color=ink)
            ax.text(92,DAUGHTER_Z,'+3,50',color=gray,fontsize=8,va='center')
            ax.set(xlim=(-3,98),ylim=(-2,15 if idx==0 else 6),xlabel='X PCB',ylabel='Z')
            ax.grid(alpha=.16,linewidth=.6)
        fig.savefig(destination,dpi=130,facecolor=fig.get_facecolor())
        plt.close(fig)

def cube_script(minimum, maximum):
    size = [round(b-a,6) for a,b in zip(minimum,maximum)]
    return f'translate({json.dumps([minimum[0], -maximum[1], minimum[2]])}) cube({json.dumps(size)});'

def make_scad(destination, board, connector_doc, shape, fixture, packages):
    plate_xy = [[x,-y] for x,y in list(shape.exterior.coords)[:-1]]
    base_xy = [[x,-y] for x,y in board['base_outline_xy_mm']]
    safe = [
        '// Ingombri proposta figlia, separati dal PCB. Millimetri, Z=0 sul fronte.',
        '$fn=48;',
        'show_reference_reserves = false;',
        'color([0.11,0.28,0.23]) translate([0,0,-1.6]) linear_extrude(1.6) difference() {',
        f'  polygon({json.dumps(base_xy)});',
    ]
    for hole in connector_doc['footprint_drills']:
        x,y = hole['center_xy_mm']
        dx,dy = hole['size_xy_mm']
        angle = hole['angle_kicad_deg']
        if dx == dy:
            safe.append(f'  translate([{x},{-y}]) circle(d={dx});')
        else:
            d = min(dx,dy)
            shift = [(dx-d)/2,(dy-d)/2]
            reverse = [-value for value in shift]
            safe.append(f'  translate([{x},{-y}]) rotate({angle}) hull() {{ '
                        f'translate({json.dumps(shift)}) circle(d={d}); '
                        f'translate({json.dumps(reverse)}) circle(d={d}); }}')
    safe.extend(['}', 'color([0.33,0.65,0.87,0.84]) translate([0,0,3.5]) linear_extrude(1) difference() {',
                 f'  polygon({json.dumps(plate_xy)});'])
    for xy in fixture.values():
        x,y=xy.coords[0]
        safe.append(f'  translate([{x},{-y}]) circle(d=2.2);')
    safe.append('}')
    for ref, data in connector_doc['envelopes'].items():
        col = {'J1':'[0.17,0.42,0.74]', 'J2':'[0.87,0.30,0.10]', 'J3':'[0.2,0.68,0.44]'}[ref]
        safe.append(f'color({col}) ' + cube_script(*data['body_nominal_xyzxyzz_mm']))
    for ref, package in packages.items():
        x,y,X,Y=package['max_package_xy_bounds_mm']
        safe.append(f'// {ref} · package superiore da disegno, montaggio escluso.')
        safe.append('color([0.27,0.29,0.34]) ' +
                    cube_script([x,y,0], [X,Y,package['height_package_seating_plane_mm'][2]]))
    safe.append('if (show_reference_reserves) color([0.96,0.72,0.32,0.5]) ' +
                cube_script([34,11,0], [52,29,.05]))
    destination.write_text('\n'.join(safe)+'\n')

def main(directory):
    board = json.loads((directory/'board-evidence.json').read_text())
    connectors = json.loads(CONNECTORS.read_text())
    assert connectors['pcb_sha256'] == board['source_sha256']
    shape = Polygon(board['proposal_edge_xy_mm'])
    places = board['anchors']
    fixture = {ref:Point(places[ref]['xy_mm']) for ref in ('H8101','H8102')}
    socket, thermal = box(*SOCKET_RESERVE), box(*THERMAL_RESERVE)
    valid_layers(shape, fixture, socket, thermal, board)
    nominal_hole_area = sum(math.pi*(places[ref]['diameter_mm']/2)**2 for ref in fixture)
    exclusion = unary_union([socket, *(p.buffer(MOUNT_RADIUS,quad_segs=96) for p in fixture.values())])
    usable = shape.buffer(-EDGE_BAND,join_style='mitre').difference(exclusion)
    package_data = {}
    packages = (
        ('U1', (13.8,13.9,14.0), (13.8,13.9,14.0), (.795,.870,.947)),
        ('U2', (9.9,10,10.1), (14.9,15,15.1), (.8,.9,1.0)),
    )
    for ref, x, y, z in packages:
        pkg = centered(places[ref]['xy_mm'], x[2], y[2])
        package_data[ref] = {
            'height_package_seating_plane_mm': z, 'max_package_xy_bounds_mm': pkg.bounds,
            'daughter_xy_clearance_mm': rounded(shape.distance(pkg)),
            'theoretical_if_overlapped_z_gap_to_daughter_nom_mm': rounded(DAUGHTER_Z-z[2]),
            'assembly_tolerance_included': False,
        }
    cpu_xy = places['U1']['xy_mm']
    ram_box = box(*package_data['U2']['max_package_xy_bounds_mm'])
    spreader_16 = centered(cpu_xy,16,16)
    contact_12 = centered(cpu_xy,12,12)
    thermal_qualification = {
        'footprint_reserve_xyxy_mm': THERMAL_RESERVE,
        'reserve_intersection_with_u2_max_package_mm2': rounded(thermal.intersection(ram_box).area),
        'trial_16mm_plate_intersection_with_u2_max_package_mm2': rounded(spreader_16.intersection(ram_box).area),
        'trial_12mm_contact_clearance_to_u2_mm': rounded(contact_12.distance(ram_box)),
        'worst_package_z_u2_minus_u1_mm_before_TIM': rounded(1.0-.795),
    }
    connector_clearance = {}
    for ref in ('J1','J2','J3'):
        bounds = bbox3(connectors['envelopes'][ref]['dimensional_high_at_fixed_datum_mm'])
        connector_clearance[ref] = {'gap_in_xy_mm': rounded(shape.distance(bounds)),
                                    'overlap_xy_mm2': rounded(shape.intersection(bounds).area)}
    assert connector_clearance['J1']['overlap_xy_mm2'] == connector_clearance['J2']['overlap_xy_mm2'] == 0
    assert connector_clearance['J3']['overlap_xy_mm2'] > 0
    overlaps = {ref: rounded(shape.intersection(box(*entry['bbox_xyxy_mm'])).area)
                for ref, entry in board['front_xy_envelopes'].items()
                if shape.intersection(box(*entry['bbox_xyxy_mm'])).area > 0
                and ref not in ('J3','H8101','H8102')}
    report = {
        'pcb_sha256': board['source_sha256'], 'draft_not_production': True,
        'xy_area_gross_mm2': rounded(shape.area),
        'xy_area_after_drills_mm2': rounded(shape.area-nominal_hole_area),
        'xy_area_after_edge_socket_screw_reserves_mm2': rounded(usable.area),
        'layout_area_connected_components': 1 if usable.geom_type=='Polygon' else len(usable.geoms),
        'candidate_edge_guard_mm': EDGE_BAND,
        'seating_and_spacers': {
            'daughter_underside_nominal_z_mm': DAUGHTER_Z,
            'daughter_proposed_thickness_mm': THICKNESS,
            'stack_tolerance_qualified': False,
            'connector_mating_keepout_xyxy_mm': SOCKET_RESERVE,
            'hole_distance_mm': rounded(fixture['H8101'].distance(fixture['H8102'])),
            'mount_reserve_diameter_mm': MOUNT_RADIUS*2,
            'edge_to_mount_reserve_clearance_mm': {k:rounded(shape.boundary.distance(pt)-MOUNT_RADIUS)
                                                   for k,pt in fixture.items()},
            'trial_budget_below_daughter_mm': UNDERHANG_BUDGET,
            'trial_assembly_clearance_mm': STACK_MARGIN,
            'trial_max_base_component_height_mm': round(DAUGHTER_Z-UNDERHANG_BUDGET-STACK_MARGIN,6),
        },
        'connector_envelope_clearances': connector_clearance,
        'packages': package_data,
        'thermal_reserve': {'xyxy_mm': THERMAL_RESERVE, 'distance_to_daughter_mm': rounded(shape.distance(thermal)),
                            'daughter_xy_intersection_mm2': 0, 'thermal_stack_height_defined': False,
                            'separate_u1_spreader_vs_u2_checks': thermal_qualification},
        'overlapping_base_front_refs_needing_z_verification': overlaps,
    }
    (directory/'metrics.json').write_text(json.dumps(report,indent=2)+'\n')
    boxes = {
        'J1':(bbox3(connectors['envelopes']['J1']['dimensional_high_at_fixed_datum_mm']),'#4f8ad5'),
        'J2':(bbox3(connectors['envelopes']['J2']['dimensional_high_at_fixed_datum_mm']),'#dd8953'),
        'J3':(bbox3(connectors['envelopes']['J3']['dimensional_high_at_fixed_datum_mm']),'#75bb91'),
        'U1':(box(*package_data['U1']['max_package_xy_bounds_mm']),'#b2a1cf'),
        'U2':(box(*package_data['U2']['max_package_xy_bounds_mm']),'#ac9ac1'),
    }
    z = {'J1':3.86,'J2':13.75,'J3':1.29,'U1':.947,'U2':1}
    render(directory/'preview.png',board,shape,z,{'socket':socket,'thermal':thermal},boxes,
           fixture, usable.area)
    make_scad(directory/'daughter-assembly.scad',board,connectors,shape,fixture,package_data)

if __name__ == '__main__':
    main(Path(sys.argv[1]))
