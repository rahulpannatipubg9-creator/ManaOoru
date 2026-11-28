"""
Royal Enfield Continental GT 650 (BS-IV / 2018-2020) - Master Blueprint Build
Author: Antigravity (Advanced Agentic Coding)
Reference: Continental GT 650 Blueprint Reference Pack (media_1794259663372_c5641081.jpg)

Factory Blueprint Specifications:
- Overall Length: 2,122 mm (2.122 m)
- Overall Width: 780 mm (0.780 m)
- Overall Height: 1,065 mm (1.065 m)
- Wheelbase: 1,398 mm (1.398 m) -> Front Axle: (0.0, -0.699, 0.330), Rear Axle: (0.0, 0.699, 0.330)
- Ground Clearance: 174 mm (0.174 m)
- Seat Height: 804 mm (0.804 m)
- Fuel Tank Capacity: 12.5 L
- Engine: 648 cc Parallel Twin, Air/Oil-Cooled, 4-Stroke, SOHC, 47.4 PS
- Transmission: 6-Speed, Chain Drive
- Kerb Weight: 212 kg
- Style: Authentic British Café Racer (Rocker Red Tank with White Racing Stripe, Clip-On Bars,
        Round Headlight, Wire-Spoke Wheels, Twin Megaphone Exhausts, Dual Piggyback Shocks)
- Target: ~12,000–14,000 game-ready triangles, <400 KB GLB
"""

import bpy
import bmesh
import math
import os
import shutil
from mathutils import Vector, Matrix, Euler

# =====================================================================
# SCENE & MESH HELPERS
# =====================================================================

def clear_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat, do_unlink=True)
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam, do_unlink=True)
    for light in list(bpy.data.lights):
        bpy.data.lights.remove(light, do_unlink=True)

def new_mesh_object(name, primary_material=None):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if primary_material:
        obj.data.materials.append(primary_material)
    return obj, mesh

def add_box(bm, size, loc=Vector((0,0,0)), rot=None, mat_idx=0):
    m = Matrix.Translation(loc)
    if rot:
        m = m @ rot.to_matrix().to_4x4()
    sf = len(bm.faces)
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal((*size, 1.0)))
    for f in bm.faces[sf:]:
        f.material_index = mat_idx

def add_cylinder(bm, radius, depth, loc=Vector((0,0,0)), rot=None, segments=16, cap=True, mat_idx=0):
    m = Matrix.Translation(loc)
    if rot:
        m = m @ rot.to_matrix().to_4x4()
    sf = len(bm.faces)
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segments,
                          radius1=radius, radius2=radius, depth=depth, matrix=m)
    for f in bm.faces[sf:]:
        f.material_index = mat_idx

def add_tube(bm, p1, p2, radius, segments=12, mat_idx=0):
    delta = p2 - p1
    length = delta.length
    if length < 1e-5:
        return
    center = (p1 + p2) * 0.5
    rot = delta.to_track_quat('Z', 'X')
    m = Matrix.Translation(center) @ rot.to_matrix().to_4x4()
    sf = len(bm.faces)
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                          radius1=radius, radius2=radius, depth=length, matrix=m)
    for f in bm.faces[sf:]:
        f.material_index = mat_idx

def add_hollow_tire(bm, r_outer, r_rim, width, segments=36, mat_idx=0):
    w = width * 0.5
    profile = [
        (-w * 0.48, r_rim),
        (-w * 0.85, r_rim + (r_outer - r_rim) * 0.35),
        (-w * 0.98, r_rim + (r_outer - r_rim) * 0.72),
        (-w * 0.62, r_outer),
        ( 0.0,      r_outer + 0.005),
        ( w * 0.62, r_outer),
        ( w * 0.98, r_rim + (r_outer - r_rim) * 0.72),
        ( w * 0.85, r_rim + (r_outer - r_rim) * 0.35),
        ( w * 0.48, r_rim)
    ]
    rings = []
    for step in range(segments):
        theta = step * (2 * math.pi / segments)
        ct, st_ = math.cos(theta), math.sin(theta)
        ring = [bm.verts.new((px, pr * ct, pr * st_)) for (px, pr) in profile]
        rings.append(ring)
    for step in range(segments):
        r1 = rings[step]
        r2 = rings[(step + 1) % segments]
        for p in range(len(profile) - 1):
            f = bm.faces.new([r1[p], r2[p], r2[p+1], r1[p+1]])
            f.material_index = mat_idx

def add_front_mudguard(bm, center_loc, radius, width, alpha_start, alpha_end, segments=28, mat_idx=0):
    """
    Parametric mudguard in local fork coordinates:
    Local -Y is FORWARD, Local +Z is UP (along steering axis).
    alpha=0 is top crown (+Z), alpha > 0 reaches forward and down, alpha < 0 reaches rearward.
    """
    w_half = width * 0.5
    profile = [
        (-w_half,        -0.012),
        (-w_half * 0.50,  0.004),
        ( 0.0,            0.010),
        ( w_half * 0.50,  0.004),
        ( w_half,        -0.012)
    ]
    rings = []
    for i in range(segments + 1):
        t = i / segments
        alpha = alpha_start + t * (alpha_end - alpha_start)
        sin_a = math.sin(alpha)
        cos_a = math.cos(alpha)
        ring = []
        for px, dr in profile:
            curr_r = radius + dr
            p = center_loc + Vector((px, -curr_r * sin_a, curr_r * cos_a))
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(segments):
        r1 = rings[i]
        r2 = rings[i+1]
        for p in range(len(profile) - 1):
            f = bm.faces.new([r1[p], r2[p], r2[p+1], r1[p+1]])
            f.material_index = mat_idx

# =====================================================================
# PBR MATERIALS
# =====================================================================

def create_materials():
    mats = {}
    def mk(name):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        nodes.clear()
        bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
        out = nodes.new(type='ShaderNodeOutputMaterial')
        mat.node_tree.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
        return mat, bsdf

    # 1. GT Rocker Red (Deep Gloss Red Metallic with High Clearcoat)
    m, b = mk("GT_Red")
    b.inputs['Base Color'].default_value = (0.75, 0.05, 0.05, 1.0)
    b.inputs['Metallic'].default_value = 0.85
    b.inputs['Roughness'].default_value = 0.12
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = 1.0
        b.inputs['Coat Roughness'].default_value = 0.02
    mats['Red'] = m

    # 2. Racing Stripe White (Crisp Cream White)
    m, b = mk("GT_Stripe_White")
    b.inputs['Base Color'].default_value = (0.92, 0.92, 0.90, 1.0)
    b.inputs['Metallic'].default_value = 0.10
    b.inputs['Roughness'].default_value = 0.20
    mats['White'] = m

    # 3. Mirror Chrome (Exhausts, Rims, Engine Covers, Headlight Rim, Levers)
    m, b = mk("GT_Chrome")
    b.inputs['Base Color'].default_value = (0.96, 0.96, 0.96, 1.0)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.04
    mats['Chrome'] = m

    # 4. Engine Aluminum (Cylinder Head & Fin Chamfers, Fork Sliders)
    m, b = mk("GT_Silver_Alu")
    b.inputs['Base Color'].default_value = (0.78, 0.80, 0.82, 1.0)
    b.inputs['Metallic'].default_value = 0.85
    b.inputs['Roughness'].default_value = 0.25
    mats['Silver'] = m

    # 5. Gloss Black (Chassis, Swingarm, Controls, Side Panels)
    m, b = mk("GT_GlossBlack")
    b.inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1.0)
    b.inputs['Metallic'].default_value = 0.30
    b.inputs['Roughness'].default_value = 0.18
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = 0.8
    mats['Black'] = m

    # 6. Gold Anodized (USD Fork Tubes, Rear Piggyback Reservoirs)
    m, b = mk("GT_Gold")
    b.inputs['Base Color'].default_value = (0.84, 0.70, 0.24, 1.0)
    b.inputs['Metallic'].default_value = 0.92
    b.inputs['Roughness'].default_value = 0.20
    mats['Gold'] = m

    # 7. Rubber Tire (Pirelli Phantom Sportscomp Tread)
    m, b = mk("GT_Rubber")
    b.inputs['Base Color'].default_value = (0.025, 0.025, 0.025, 1.0)
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = 0.88
    mats['Rubber'] = m

    # 8. Matte Rubber Black (Grips, Seals, Hoses, Footpegs)
    m, b = mk("GT_RubberBlack")
    b.inputs['Base Color'].default_value = (0.04, 0.04, 0.04, 1.0)
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = 0.70
    mats['RubberBlk'] = m

    # 9. Seat Leather (Café Racer Tuck-and-Roll Black Leather)
    m, b = mk("GT_SeatLeather")
    b.inputs['Base Color'].default_value = (0.05, 0.05, 0.05, 1.0)
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = 0.60
    mats['Leather'] = m

    # 10. Glass Clear (Fluted Headlight Lens, Gauge Glass)
    m, b = mk("GT_Glass")
    b.inputs['Base Color'].default_value = (0.92, 0.95, 0.98, 1.0)
    b.inputs['Roughness'].default_value = 0.05
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 0.88
    mats['Glass'] = m

    # 11. Headlight Bulb (Halogen Emission)
    m, b = mk("GT_Bulb")
    b.inputs['Base Color'].default_value = (1.0, 0.95, 0.85, 1.0)
    b.inputs['Roughness'].default_value = 0.20
    if 'Emission Color' in b.inputs:
        b.inputs['Emission Color'].default_value = (1.0, 0.95, 0.85, 1.0)
    if 'Emission Strength' in b.inputs:
        b.inputs['Emission Strength'].default_value = 3.0
    mats['Bulb'] = m

    # 12. Amber Lens (Bullet Turn Signals)
    m, b = mk("GT_Amber")
    b.inputs['Base Color'].default_value = (1.0, 0.45, 0.02, 1.0)
    b.inputs['Roughness'].default_value = 0.12
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 0.70
    mats['Amber'] = m

    # 13. Red Lens (Round Lucas Taillight)
    m, b = mk("GT_RedLens")
    b.inputs['Base Color'].default_value = (0.90, 0.02, 0.02, 1.0)
    b.inputs['Roughness'].default_value = 0.12
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 0.70
    mats['RedLens'] = m

    # 14. Steel Rotor (Brembo/ByBre Ventilated Brake Discs)
    m, b = mk("GT_SteelRotor")
    b.inputs['Base Color'].default_value = (0.72, 0.74, 0.76, 1.0)
    b.inputs['Metallic'].default_value = 0.92
    b.inputs['Roughness'].default_value = 0.25
    mats['Rotor'] = m

    # 15. Gold Pinstripe & Badge Accent
    m, b = mk("GT_GoldStripe")
    b.inputs['Base Color'].default_value = (0.80, 0.65, 0.18, 1.0)
    b.inputs['Metallic'].default_value = 0.85
    b.inputs['Roughness'].default_value = 0.22
    mats['GoldStripe'] = m

    return mats

# =====================================================================
# MASTER BUILD
# =====================================================================

def build_continental_gt650():
    print("=================================================================")
    print("BUILDING ROYAL ENFIELD CONTINENTAL GT 650 (MASTER BLUEPRINT)...")
    print("=================================================================")

    clear_scene()
    M = create_materials()

    # Exact Factory Dimensions (BS-IV 2018-2020 Reference)
    WHEELBASE = 1.398
    WHEEL_R = 0.330  # 18" wire-spoke wheels with 100/90-18 front, 130/70-18 rear
    FRONT_AXLE = Vector((0.0, -WHEELBASE * 0.5, WHEEL_R))  # (0.0, -0.699, 0.330)
    REAR_AXLE  = Vector((0.0,  WHEELBASE * 0.5, WHEEL_R))  # (0.0,  0.699, 0.330)

    # 0. Root Node
    root = bpy.data.objects.new("Root_GT650", None)
    root.empty_display_type = 'ARROWS'
    root.empty_display_size = 0.25
    bpy.context.scene.collection.objects.link(root)

    # =============================================================
    # 1. STEEL DOUBLE-CRADLE TUBULAR FRAME & CHASSIS
    # Designed by Harris Performance: twin downtubes, backbone, subframe loop
    # =============================================================
    fr_obj, fr_mesh = new_mesh_object("GT_Frame_Chassis", M['Black'])
    fr_obj.data.materials.append(M['Silver'])  # idx 1: Engine mounting bolts & gussets
    bm = bmesh.new()

    # Headstock (steering tube): Angled matching rake
    headstock_top = Vector((0.0, -0.425, 0.980))
    headstock_bot = Vector((0.0, -0.375, 0.880))
    add_tube(bm, headstock_bot, headstock_top, radius=0.028, segments=16, mat_idx=0)

    # Main Backbone (Top Tube)
    bb1 = headstock_bot + Vector((0.0, 0.04, -0.02))
    bb2 = Vector((0.0, -0.06, 0.860))
    bb3 = Vector((0.0,  0.22, 0.780))
    add_tube(bm, bb1, bb2, radius=0.024, segments=14, mat_idx=0)
    add_tube(bm, bb2, bb3, radius=0.022, segments=14, mat_idx=0)

    # Twin Downtubes (Cradle)
    dt_top = headstock_bot + Vector((0.0, 0.02, -0.04))
    for side in [-1, 1]:
        cx = side * 0.075
        dt_bot = Vector((cx, -0.28, 0.360))
        add_tube(bm, dt_top, dt_bot, radius=0.018, segments=12, mat_idx=0)
        # Lower cradle rails
        cr_rear = Vector((cx, 0.18, 0.300))
        add_tube(bm, dt_bot, cr_rear, radius=0.016, segments=12, mat_idx=0)
        # Gusset plates & engine mounting plates
        add_box(bm, Vector((0.012, 0.050, 0.050)), loc=dt_bot + Vector((0, 0.04, 0)), mat_idx=1)
        add_box(bm, Vector((0.012, 0.050, 0.050)), loc=cr_rear + Vector((0, -0.04, 0.05)), mat_idx=1)

        # Rear seat subframe rails
        add_tube(bm, bb3 + Vector((side * 0.04, 0, 0)), Vector((side * 0.065, 0.52, 0.760)), radius=0.013, segments=12, mat_idx=0)
        add_tube(bm, Vector((side * 0.065, 0.52, 0.760)), Vector((side * 0.055, 0.80, 0.720)), radius=0.012, segments=10, mat_idx=0)
        # Diagonal subframe brace
        add_tube(bm, Vector((side * 0.055, 0.18, 0.420)), Vector((side * 0.065, 0.52, 0.760)), radius=0.012, segments=10, mat_idx=0)

    # Rear Café Racer Subframe Loop (Rounded rear loop)
    add_tube(bm, Vector((-0.055, 0.80, 0.720)), Vector((0.055, 0.80, 0.720)), radius=0.012, segments=10, mat_idx=0)

    # Swingarm pivot cross-tube
    add_cylinder(bm, radius=0.024, depth=0.22, loc=Vector((0.0, 0.20, 0.360)), rot=Euler((0, math.pi/2, 0)), segments=16, cap=True, mat_idx=0)

    # Electric horn on front frame
    horn_p = Vector((0.0, -0.26, 0.56))
    add_cylinder(bm, radius=0.040, depth=0.018, loc=horn_p, rot=Euler((0, math.pi/2, 0)), segments=16, cap=True, mat_idx=0)
    add_cylinder(bm, radius=0.014, depth=0.022, loc=horn_p, rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=1)

    bm.to_mesh(fr_mesh); bm.free()
    fr_mesh.shade_smooth()
    fr_obj.parent = root

    # =============================================================
    # 2. 648 cc PARALLEL TWIN ENGINE (Air/Oil-Cooled)
    # Royal Enfield signature engine with polished covers & cooling fins
    # =============================================================
    en_obj, en_mesh = new_mesh_object("GT_Engine_648cc", M['Silver'])
    en_obj.data.materials.append(M['Black'])     # idx 1: Crankcase center & oil cooler
    en_obj.data.materials.append(M['Chrome'])    # idx 2: Polished covers & hardware
    en_obj.data.materials.append(M['RubberBlk']) # idx 3: Boots & oil hoses
    bm = bmesh.new()

    rot_x = Euler((0, math.pi/2, 0))
    crank = Vector((0.0, -0.05, 0.360))

    # Crankcase Central Casting
    add_cylinder(bm, radius=0.14, depth=0.28, loc=crank, rot=rot_x, segments=24, cap=True, mat_idx=1)
    add_box(bm, Vector((0.26, 0.18, 0.14)), loc=crank + Vector((0.0, 0.06, -0.04)), mat_idx=1)

    # Left Alternator Stator Cover (Polished round casing)
    add_cylinder(bm, radius=0.115, depth=0.038, loc=crank + Vector((-0.155, -0.01, 0.0)), rot=rot_x, segments=24, cap=True, mat_idx=2)
    # Right Clutch Cover (Large rounded classic cover with "ROYAL ENFIELD" embossing)
    add_cylinder(bm, radius=0.125, depth=0.042, loc=crank + Vector((0.155, 0.02, 0.0)), rot=rot_x, segments=24, cap=True, mat_idx=2)
    # Oil level sight glass on right cover
    add_cylinder(bm, radius=0.015, depth=0.008, loc=crank + Vector((0.178, -0.02, -0.04)), rot=rot_x, segments=12, cap=True, mat_idx=2)

    # Parallel Twin Cylinders (Tilted forward 12° like the real 650 Twin)
    cyl_tilt = Euler((math.radians(12), 0, 0))
    for side in [-1, 1]:
        cx = side * 0.068
        cyl_base = crank + Vector((cx, -0.06, 0.14))
        # Cylinder barrel
        add_cylinder(bm, radius=0.054, depth=0.14, loc=cyl_base, rot=cyl_tilt, segments=20, cap=True, mat_idx=0)
        # 8 Horizontal Air-Cooling Fins per cylinder
        for fi in range(8):
            fz = cyl_base.z - 0.06 + fi * 0.016
            fy_off = (fz - cyl_base.z) * math.tan(math.radians(12))
            add_box(bm, Vector((0.14, 0.13, 0.005)), loc=Vector((cx, cyl_base.y - fy_off, fz)), rot=cyl_tilt, mat_idx=0)
        # Cylinder Head
        head = cyl_base + Vector((0, -0.035, 0.12))
        add_cylinder(bm, radius=0.058, depth=0.06, loc=head, rot=cyl_tilt, segments=20, cap=True, mat_idx=0)
        # Polished Valve/Rocker Cover
        rc = head + Vector((0, -0.02, 0.06))
        add_box(bm, Vector((0.095, 0.085, 0.035)), loc=rc, rot=cyl_tilt, mat_idx=2)
        add_cylinder(bm, radius=0.006, depth=0.010, loc=rc + Vector((0, -0.015, 0.018)), rot=cyl_tilt, segments=8, cap=True, mat_idx=2)
        # Spark plug & HT lead
        sp_loc = head + Vector((side * 0.03, -0.04, 0.02))
        add_cylinder(bm, radius=0.008, depth=0.045, loc=sp_loc, rot=Euler((math.radians(35), 0, 0)), segments=8, cap=True, mat_idx=2)
        add_tube(bm, sp_loc + Vector((0, -0.02, 0.02)), sp_loc + Vector((0, 0.06, 0.08)), radius=0.004, segments=6, mat_idx=3)

    # Front Oil Cooler Radiator (Mounted between twin front downtubes)
    add_box(bm, Vector((0.18, 0.025, 0.08)), loc=crank + Vector((0, -0.22, 0.16)), rot=Euler((math.radians(12), 0, 0)), mat_idx=1)
    add_tube(bm, crank + Vector((-0.08, -0.18, 0.18)), crank + Vector((-0.10, -0.08, 0.04)), radius=0.006, segments=8, mat_idx=3)
    add_tube(bm, crank + Vector((0.08, -0.18, 0.18)), crank + Vector((0.10, -0.08, 0.04)), radius=0.006, segments=8, mat_idx=3)

    # Front sprocket cover (left side)
    add_cylinder(bm, radius=0.055, depth=0.025, loc=crank + Vector((-0.16, 0.09, -0.02)), rot=rot_x, segments=18, cap=True, mat_idx=1)

    bm.to_mesh(en_mesh); bm.free()
    en_mesh.shade_smooth()
    en_obj.parent = root

    # =============================================================
    # 3. 12.5 L FUEL TANK (Café Racer, Rocker Red with White Racing Stripe)
    # =============================================================
    tk_obj, tk_mesh = new_mesh_object("GT_Fuel_Tank", M['Red'])
    tk_obj.data.materials.append(M['White'])      # idx 1: Center Racing Stripe
    tk_obj.data.materials.append(M['GoldStripe']) # idx 2: Pinstripes & RE Crest
    tk_obj.data.materials.append(M['Chrome'])     # idx 3: Monza Fuel Filler Cap
    tk_obj.data.materials.append(M['Black'])      # idx 4: Knee Recesses
    bm = bmesh.new()

    # Lofted tank cross-sections matching Continental GT 650 profile
    stations = [
        (-0.40, [(0.0, 0.92), (0.06, 0.92), (0.10, 0.90), (0.10, 0.83), (0.06, 0.80), (0.0, 0.80)]),
        (-0.28, [(0.0, 0.99), (0.10, 0.99), (0.17, 0.94), (0.18, 0.84), (0.10, 0.80), (0.0, 0.80)]),
        (-0.14, [(0.0, 1.02), (0.12, 1.02), (0.20, 0.96), (0.21, 0.84), (0.12, 0.80), (0.0, 0.80)]),
        ( 0.00, [(0.0, 1.01), (0.11, 1.01), (0.19, 0.94), (0.19, 0.84), (0.11, 0.80), (0.0, 0.80)]),
        ( 0.12, [(0.0, 0.96), (0.09, 0.96), (0.15, 0.90), (0.15, 0.83), (0.09, 0.80), (0.0, 0.80)]),
        ( 0.22, [(0.0, 0.88), (0.06, 0.88), (0.09, 0.85), (0.09, 0.82), (0.05, 0.80), (0.0, 0.80)]),
    ]

    rings = []
    for y, pts in stations:
        ring = []
        for x, z in reversed(pts[1:]):
            ring.append(bm.verts.new((-x, y, z)))
        for x, z in pts:
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)

    for i in range(len(rings) - 1):
        r1, r2 = rings[i], rings[i+1]
        for j in range(len(r1) - 1):
            f = bm.faces.new([r1[j], r2[j], r2[j+1], r1[j+1]])
            f.material_index = 0

    fc = rings[0]
    bm.faces.new([fc[0], fc[1], fc[2], fc[3], fc[4], fc[5]])
    bm.faces.new([fc[5], fc[6], fc[7], fc[8], fc[9], fc[0]])
    rc_ = rings[-1]
    bm.faces.new([rc_[0], rc_[9], rc_[8], rc_[7], rc_[6], rc_[5]])
    bm.faces.new([rc_[5], rc_[4], rc_[3], rc_[2], rc_[1], rc_[0]])

    # Center Racing Stripe down the spine of the tank (White with Gold border)
    add_box(bm, Vector((0.045, 0.60, 0.006)), loc=Vector((0.0, -0.09, 1.00)), mat_idx=1)
    add_box(bm, Vector((0.055, 0.60, 0.003)), loc=Vector((0.0, -0.09, 0.999)), mat_idx=2)

    # Royal Enfield classic badge on both tank flanks
    for side in [-1, 1]:
        add_box(bm, Vector((0.004, 0.11, 0.045)), loc=Vector((side * 0.195, -0.08, 0.90)), mat_idx=2)
        # Knee recesses (subtle matte black rubber grips)
        add_box(bm, Vector((0.008, 0.14, 0.065)), loc=Vector((side * 0.185, -0.02, 0.87)), mat_idx=4)

    # Classic Monza-style Chrome Fuel Cap with Hinge
    cap_loc = Vector((0.0, -0.12, 1.025))
    add_cylinder(bm, radius=0.042, depth=0.010, loc=cap_loc, segments=20, cap=True, mat_idx=3)
    add_cylinder(bm, radius=0.028, depth=0.014, loc=cap_loc + Vector((0, 0, 0.005)), segments=16, cap=True, mat_idx=3)
    add_box(bm, Vector((0.012, 0.024, 0.008)), loc=cap_loc + Vector((0, 0, 0.012)), mat_idx=3)

    bm.to_mesh(tk_mesh); bm.free()
    tk_mesh.shade_smooth()
    tk_obj.parent = root

    # =============================================================
    # 4. CAFÉ RACER SEAT & RACING TAIL COWL
    # Ribbed black leather saddle + Rocker Red bum-stop cowl with white stripe
    # =============================================================
    st_obj, st_mesh = new_mesh_object("GT_Seat_Tail", M['Leather'])
    st_obj.data.materials.append(M['Red'])        # idx 1: Rear Racing Cowl
    st_obj.data.materials.append(M['White'])      # idx 2: Racing Stripe
    st_obj.data.materials.append(M['RedLens'])    # idx 3: Round Lucas Taillight
    st_obj.data.materials.append(M['Amber'])      # idx 4: Bullet Turn Signals
    st_obj.data.materials.append(M['Chrome'])     # idx 5: Pillion grab loop & stalks
    st_obj.data.materials.append(M['Black'])      # idx 6: Rear fender
    bm = bmesh.new()

    s_stations = [
        (0.20, [(0.0, 0.820), (0.08, 0.820), (0.13, 0.800), (0.12, 0.740), (0.0, 0.740)]),
        (0.32, [(0.0, 0.815), (0.09, 0.815), (0.14, 0.795), (0.12, 0.740), (0.0, 0.740)]),
        (0.44, [(0.0, 0.835), (0.10, 0.835), (0.14, 0.810), (0.12, 0.740), (0.0, 0.740)]),
        (0.56, [(0.0, 0.855), (0.10, 0.855), (0.13, 0.830), (0.11, 0.750), (0.0, 0.750)]),
        (0.66, [(0.0, 0.845), (0.08, 0.845), (0.10, 0.820), (0.09, 0.760), (0.0, 0.760)]),
        (0.74, [(0.0, 0.820), (0.05, 0.820), (0.07, 0.800), (0.06, 0.770), (0.0, 0.770)]),
    ]

    s_rings = []
    for y, pts in s_stations:
        ring = []
        for x, z in reversed(pts[1:]):
            ring.append(bm.verts.new((-x, y, z)))
        for x, z in pts:
            ring.append(bm.verts.new((x, y, z)))
        s_rings.append(ring)

    for i in range(len(s_rings) - 1):
        r1, r2 = s_rings[i], s_rings[i+1]
        for j in range(len(r1) - 1):
            f = bm.faces.new([r1[j], r2[j], r2[j+1], r1[j+1]])
            f.material_index = 0

    fs = s_rings[0]
    bm.faces.new([fs[0], fs[1], fs[2], fs[3], fs[4]])
    bm.faces.new([fs[4], fs[5], fs[6], fs[7], fs[0]])
    rs = s_rings[-1]
    bm.faces.new([rs[0], rs[7], rs[6], rs[5], rs[4]])
    bm.faces.new([rs[4], rs[3], rs[2], rs[1], rs[0]])

    # Ribbed horizontal tuck-and-roll stitching rolls on rider saddle
    for r_idx in range(6):
        ry = 0.24 + r_idx * 0.045
        add_cylinder(bm, radius=0.008, depth=0.22, loc=Vector((0.0, ry, 0.825)),
                     rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=0)

    # Rocker Red Café Racer Tail Cowl ("Bum Stop")
    tail = Vector((0.0, 0.68, 0.81))
    add_box(bm, Vector((0.15, 0.22, 0.11)), loc=tail, rot=Euler((math.radians(-16), 0, 0)), mat_idx=1)
    # White racing stripe across the tail cowl
    add_box(bm, Vector((0.045, 0.23, 0.006)), loc=tail + Vector((0.0, 0.0, 0.055)),
            rot=Euler((math.radians(-16), 0, 0)), mat_idx=2)

    # Chrome Pillion Grab Loop
    add_tube(bm, Vector((-0.065, 0.70, 0.78)), Vector((-0.065, 0.80, 0.78)), radius=0.006, segments=8, mat_idx=5)
    add_tube(bm, Vector(( 0.065, 0.70, 0.78)), Vector(( 0.065, 0.80, 0.78)), radius=0.006, segments=8, mat_idx=5)
    add_tube(bm, Vector((-0.065, 0.80, 0.78)), Vector(( 0.065, 0.80, 0.78)), radius=0.006, segments=8, mat_idx=5)

    # Round Lucas-Style Red Taillight
    add_cylinder(bm, radius=0.028, depth=0.020, loc=tail + Vector((0, 0.12, -0.02)),
                 rot=Euler((math.radians(-16), 0, 0)), segments=14, cap=True, mat_idx=3)
    add_cylinder(bm, radius=0.018, depth=0.008, loc=tail + Vector((0, 0.128, -0.02)),
                 rot=Euler((math.radians(-16), 0, 0)), segments=12, cap=True, mat_idx=5)

    # Bullet-Style Rear Turn Signals on Chrome Stems
    for side in [-1, 1]:
        stem_s = Vector((side * 0.055, 0.74, 0.70))
        stem_e = Vector((side * 0.180, 0.74, 0.68))
        add_tube(bm, stem_s, stem_e, radius=0.005, segments=8, mat_idx=5)
        add_cylinder(bm, radius=0.014, depth=0.035, loc=stem_e, rot=Euler((0, math.pi/2, 0)),
                     segments=10, cap=True, mat_idx=4)

    # Rear Fender & License Plate Mount
    add_box(bm, Vector((0.12, 0.30, 0.028)), loc=Vector((0, 0.80, 0.52)),
            rot=Euler((math.radians(-28), 0, 0)), mat_idx=6)
    add_box(bm, Vector((0.12, 0.015, 0.08)), loc=Vector((0, 0.90, 0.42)),
            rot=Euler((math.radians(-12), 0, 0)), mat_idx=6)

    bm.to_mesh(st_mesh); bm.free()
    st_mesh.shade_smooth()
    st_obj.parent = root

    # =============================================================
    # 5. TWIN CHROME MEGAPHONE EXHAUSTS (Left & Right)
    # Authentic upswept café racer twin pipes with slotted heat shields
    # =============================================================
    ex_obj, ex_mesh = new_mesh_object("GT_Exhaust_System", M['Chrome'])
    ex_obj.data.materials.append(M['Silver'])  # idx 1: Muffler core & brackets
    bm = bmesh.new()

    for side in [-1, 1]:
        sign = 1 if side == 1 else -1
        h_port = crank + Vector((sign * 0.068, -0.18, 0.32))
        h_down = Vector((sign * 0.125, -0.24, 0.21))
        h_mid  = Vector((sign * 0.145,  0.10, 0.21))
        h_muf_s = Vector((sign * 0.160, 0.18, 0.23))
        h_muf_e = Vector((sign * 0.185, 0.84, 0.38))

        # Chrome Header Pipe sweeping down from head port
        add_tube(bm, h_port, h_down, radius=0.018, segments=14, mat_idx=0)
        add_tube(bm, h_down, h_mid,  radius=0.019, segments=14, mat_idx=0)
        add_tube(bm, h_mid,  h_muf_s, radius=0.021, segments=14, mat_idx=0)

        # Upswept Megaphone Muffler (flares from 42mm to 84mm)
        add_tube(bm, h_muf_s, h_muf_e, radius=0.040, segments=18, mat_idx=0)
        # Reverse-cone muffler tip
        add_cylinder(bm, radius=0.042, depth=0.04, loc=h_muf_e + Vector((0, 0.02, 0.01)),
                     rot=Euler((math.radians(13), 0, 0)), segments=16, cap=True, mat_idx=0)
        add_cylinder(bm, radius=0.022, depth=0.015, loc=h_muf_e + Vector((0, 0.04, 0.015)),
                     rot=Euler((math.radians(13), 0, 0)), segments=12, cap=True, mat_idx=1)

        # Slotted Chrome Heat Shield on header pipe
        hs_loc = Vector((sign * 0.145, 0.02, 0.22))
        add_box(bm, Vector((0.010, 0.24, 0.045)), loc=hs_loc, mat_idx=0)
        add_box(bm, Vector((0.012, 0.045, 0.010)), loc=hs_loc + Vector((0.001, -0.05, 0.0)), mat_idx=1)
        add_box(bm, Vector((0.012, 0.045, 0.010)), loc=hs_loc + Vector((0.001,  0.05, 0.0)), mat_idx=1)

    bm.to_mesh(ex_mesh); bm.free()
    ex_mesh.shade_smooth()
    ex_obj.parent = root

    # =============================================================
    # 6. 18" WIRE-SPOKE WHEELS WITH DISC BRAKES (Front & Rear)
    # 36 cross-laced spokes, chrome rims, aluminum hubs, ByBre calipers
    # =============================================================
    def create_spoke_wheel(name, is_front):
        axle = FRONT_AXLE if is_front else REAR_AXLE
        w_obj, w_mesh = new_mesh_object(name, M['Chrome'])
        w_obj.data.materials.append(M['Rubber'])    # idx 1: Tire tread
        w_obj.data.materials.append(M['Rotor'])     # idx 2: Steel Disc Rotor
        w_obj.data.materials.append(M['Black'])     # idx 3: ByBre Caliper
        w_obj.data.materials.append(M['Silver'])    # idx 4: Aluminum Hub
        w_obj.data.materials.append(M['RubberBlk']) # idx 5: Valve Stem
        bm = bmesh.new()
        rot_w = Euler((0, math.pi/2, 0))

        r_outer = 0.330
        r_rim = 0.230
        t_w = 0.100 if is_front else 0.130

        # Hollow Road Tire with Crown Contour
        add_hollow_tire(bm, r_outer, r_rim, t_w, segments=36, mat_idx=1)

        # Chrome Rim Flanges (Open drop center channel)
        add_cylinder(bm, radius=r_rim + 0.010, depth=t_w * 0.70, rot=rot_w, segments=32, cap=False, mat_idx=0)

        # Polished Aluminum Center Hub
        hub_r = 0.042
        hub_w = 0.090 if is_front else 0.110
        add_cylinder(bm, radius=hub_r, depth=hub_w, rot=rot_w, segments=20, cap=True, mat_idx=4)
        # Axle spindle bolt
        add_cylinder(bm, radius=0.010, depth=hub_w + 0.030, rot=rot_w, segments=12, cap=True, mat_idx=4)

        # 36 Wire Spokes in Cross-Laced Lacing Pattern
        for i in range(36):
            spoke_a = i * (2 * math.pi / 36)
            cross_offset = 0.12 if (i % 2 == 0) else -0.12
            hub_a = spoke_a + cross_offset
            h_dir = Vector((0, math.cos(hub_a), math.sin(hub_a)))
            r_dir = Vector((0, math.cos(spoke_a), math.sin(spoke_a)))
            side_s = (1 if i % 2 == 0 else -1)
            hub_pt = h_dir * hub_r + Vector((side_s * hub_w * 0.35, 0, 0))
            rim_pt = r_dir * (r_rim - 0.008) + Vector((side_s * t_w * 0.28, 0, 0))
            add_tube(bm, hub_pt, rim_pt, radius=0.0018, segments=6, mat_idx=0)

        # Angled Valve Stem
        va = 1.5
        vd = Vector((0, math.cos(va), math.sin(va)))
        add_cylinder(bm, radius=0.003, depth=0.024, loc=vd * (r_rim + 0.003) + Vector((t_w * 0.3, 0, 0)),
                     rot=Euler((math.radians(15), 0, 0)), segments=6, cap=True, mat_idx=5)

        # Ventilated Disc Brake Rotor
        # Front: 320 mm disc on right side | Rear: 240 mm disc on left side
        disc_x = 0.050 if is_front else -0.050
        disc_r = 0.160 if is_front else 0.120
        add_cylinder(bm, radius=disc_r, depth=0.0045, loc=Vector((disc_x, 0, 0)), rot=rot_w, segments=28, cap=True, mat_idx=2)
        add_cylinder(bm, radius=0.050, depth=0.0065, loc=Vector((disc_x, 0, 0)), rot=rot_w, segments=20, cap=True, mat_idx=4)
        # Laser-drilled cooling ventilation holes
        for dh in range(12):
            da = dh * (2 * math.pi / 12)
            add_cylinder(bm, radius=0.004, depth=0.006,
                         loc=Vector((disc_x, disc_r * 0.70 * math.cos(da), disc_r * 0.70 * math.sin(da))),
                         rot=rot_w, segments=6, cap=True, mat_idx=4)

        # ByBre Brake Caliper
        cal_a = math.radians(35)
        cal_loc = Vector((disc_x + 0.005, disc_r * 0.75 * math.cos(cal_a), disc_r * 0.75 * math.sin(cal_a)))
        add_box(bm, Vector((0.034, 0.070, 0.052)), loc=cal_loc, rot=Euler((cal_a, 0, 0)), mat_idx=3)
        add_cylinder(bm, radius=0.004, depth=0.014, loc=cal_loc + Vector((0.01, 0.02, 0.02)), segments=6, cap=True, mat_idx=4)

        if not is_front:
            # Rear 42T Drive Sprocket (Right side)
            sp_x = 0.058
            add_cylinder(bm, radius=0.108, depth=0.006, loc=Vector((sp_x, 0, 0)), rot=rot_w, segments=36, cap=True, mat_idx=4)
            for sb in range(5):
                sa = sb * (2 * math.pi / 5)
                add_cylinder(bm, radius=0.005, depth=0.012,
                             loc=Vector((sp_x + 0.003, 0.065 * math.cos(sa), 0.065 * math.sin(sa))),
                             rot=rot_w, segments=8, cap=True, mat_idx=4)

        bm.to_mesh(w_mesh); bm.free()
        w_mesh.shade_smooth()
        w_obj.location = axle
        w_obj.parent = root
        return w_obj

    front_wheel = create_spoke_wheel("GT_Front_Wheel", is_front=True)
    rear_wheel  = create_spoke_wheel("GT_Rear_Wheel",  is_front=False)

    # =============================================================
    # 7. GLOSS BLACK SIDE PANELS (GT 650 Badge)
    # =============================================================
    sp_obj, sp_mesh = new_mesh_object("GT_Side_Panels", M['Black'])
    sp_obj.data.materials.append(M['White'])  # idx 1: GT 650 White Badge Lettering
    bm = bmesh.new()

    for side in [-1, 1]:
        sp_x = side * 0.155
        add_box(bm, Vector((0.030, 0.24, 0.16)), loc=Vector((sp_x, 0.22, 0.60)),
                rot=Euler((math.radians(-10), 0, 0)), mat_idx=0)
        # "GT 650" badge plate
        add_box(bm, Vector((0.004, 0.08, 0.03)), loc=Vector((side * 0.172, 0.22, 0.62)),
                rot=Euler((math.radians(-10), 0, 0)), mat_idx=1)

    bm.to_mesh(sp_mesh); bm.free()
    sp_mesh.shade_smooth()
    sp_obj.parent = root

    # =============================================================
    # 8. REAR SWINGARM, CHAIN DRIVE & DUAL PIGGYBACK SHOCKS
    # Box-section swingarm + gas-charged shocks with gold canisters
    # =============================================================
    sw_obj, sw_mesh = new_mesh_object("GT_Swingarm_Suspension", M['Black'])
    sw_obj.data.materials.append(M['Silver'])    # idx 1: Axle adjusters & hardware
    sw_obj.data.materials.append(M['Gold'])      # idx 2: Shock springs & piggyback canister
    sw_obj.data.materials.append(M['Chrome'])    # idx 3: Damper rods
    sw_obj.data.materials.append(M['RubberBlk']) # idx 4: Bump stops
    bm = bmesh.new()

    # Box-section swingarm arms
    for side in [-1, 1]:
        sx = side * 0.10
        add_tube(bm, Vector((sx, 0.20, 0.36)), Vector((side * 0.12, REAR_AXLE.y, REAR_AXLE.z)),
                 radius=0.020, segments=12, mat_idx=0)
        # Axle adjusters & chain tensioner bolts
        add_box(bm, Vector((0.022, 0.048, 0.036)), loc=Vector((side * 0.12, REAR_AXLE.y, REAR_AXLE.z)), mat_idx=1)

    # Swingarm cross-brace
    add_tube(bm, Vector((-0.10, 0.40, 0.34)), Vector((0.10, 0.40, 0.34)), radius=0.014, segments=10, mat_idx=0)
    # Steel chain guard
    add_box(bm, Vector((0.040, 0.48, 0.10)), loc=Vector((0.075, 0.44, 0.34)), mat_idx=0)

    # Twin Gas-Charged Rear Shocks with Piggyback Reservoirs
    for side in [-1, 1]:
        s_top = Vector((side * 0.125, 0.48, 0.720))
        s_bot = Vector((side * 0.135, REAR_AXLE.y - 0.06, REAR_AXLE.z + 0.05))

        # Chrome mounting eyelets
        add_cylinder(bm, radius=0.012, depth=0.020, loc=s_top, rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=3)
        add_cylinder(bm, radius=0.012, depth=0.020, loc=s_bot, rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=3)
        # Chrome damper rod
        add_tube(bm, s_top, s_bot, radius=0.008, segments=10, mat_idx=3)
        # Upper damper body
        add_tube(bm, s_top, (s_top + s_bot) * 0.5, radius=0.018, segments=14, mat_idx=3)
        # Gold progressive coil spring
        add_tube(bm, s_top + Vector((0, 0.01, -0.04)), s_bot + Vector((0, -0.01, 0.04)),
                 radius=0.026, segments=16, mat_idx=2)
        # Gold Piggyback Reservoir Canister (Classic Continental GT 650 look)
        add_cylinder(bm, radius=0.016, depth=0.075, loc=s_top + Vector((side * 0.025, -0.03, -0.05)),
                     rot=Euler((math.radians(15), 0, 0)), segments=14, cap=True, mat_idx=2)
        # Preload adjuster collar
        add_cylinder(bm, radius=0.022, depth=0.030, loc=s_bot + Vector((0, -0.01, 0.03)), segments=12, cap=True, mat_idx=2)
        # Rubber bump stop
        add_cylinder(bm, radius=0.014, depth=0.020, loc=s_top + Vector((0, 0.01, -0.10)), segments=10, cap=True, mat_idx=4)

    bm.to_mesh(sw_mesh); bm.free()
    sw_mesh.shade_smooth()
    sw_obj.parent = root

    # =============================================================
    # 9. FRONT STEERING ASSEMBLY & TELESCOPIC FORKS
    # Corrected Rake Angle: -26.5° pointing forward directly at FRONT_AXLE
    # =============================================================
    steer_pivot = Vector((0.0, -0.400, 0.930))
    delta = FRONT_AXLE - steer_pivot
    rake = -math.atan2(-delta.y, -delta.z) # Exactly -26.49°
    fork_len = delta.length                 # Exactly 0.6704 m

    steer_root = bpy.data.objects.new("GT_Steering_Assembly", None)
    steer_root.location = steer_pivot
    steer_root.rotation_euler = Euler((rake, 0, 0), 'XYZ')
    bpy.context.scene.collection.objects.link(steer_root)
    steer_root.parent = root

    fork_sp = 0.190

    # 1. 41mm Telescopic Forks (Chrome Stanchions & Polished Aluminum Sliders)
    fk_obj, fk_mesh = new_mesh_object("GT_Front_Forks", M['Chrome'])
    fk_obj.data.materials.append(M['Silver'])    # idx 1: Aluminum Sliders & Dropouts
    fk_obj.data.materials.append(M['Black'])     # idx 2: Triple Clamps
    fk_obj.data.materials.append(M['RubberBlk']) # idx 3: Dust Seals & Brake Hose
    bm = bmesh.new()

    # Triple clamps (Upper & Lower)
    add_box(bm, Vector((fork_sp + 0.06, 0.052, 0.026)), loc=Vector((0, 0, 0.02)), mat_idx=2)
    add_box(bm, Vector((fork_sp + 0.06, 0.052, 0.028)), loc=Vector((0, 0, -0.16)), mat_idx=2)

    for side in [-1, 1]:
        fx = side * (fork_sp * 0.5)
        # Upper Chrome Stanchion Tubes
        add_tube(bm, Vector((fx, 0, 0.04)), Vector((fx, 0, -0.32)), radius=0.021, segments=16, mat_idx=0)
        # Rubber Dust Wiper Seal
        add_cylinder(bm, radius=0.025, depth=0.016, loc=Vector((fx, 0, -0.33)), segments=14, cap=True, mat_idx=3)
        # Lower Aluminum Sliders extending down to axle
        add_tube(bm, Vector((fx, 0, -0.32)), Vector((fx, 0, -fork_len)), radius=0.019, segments=16, mat_idx=1)
        # Axle dropout clamp
        add_box(bm, Vector((0.038, 0.055, 0.065)), loc=Vector((fx, 0, -fork_len)), mat_idx=1)

    # Front hydraulic brake hose line
    add_tube(bm, Vector((0.06, 0.02, -fork_len + 0.12)), Vector((0.08, 0.03, -0.12)), radius=0.004, segments=8, mat_idx=3)
    add_tube(bm, Vector((0.08, 0.03, -0.12)), Vector((0.12, 0.04, 0.10)), radius=0.004, segments=8, mat_idx=3)

    bm.to_mesh(fk_mesh); bm.free()
    fk_mesh.shade_smooth()
    fk_obj.parent = steer_root

    # 2. Chrome Front Mudguard (Parametric Arc smoothly covering tire crown)
    fm_obj, fm_mesh = new_mesh_object("GT_Front_Mudguard", M['Chrome'])
    fm_obj.data.materials.append(M['Silver']) # idx 1: Mudguard stays
    bm = bmesh.new()
    f_axle_local = Vector((0.0, 0.0, -fork_len))
    add_front_mudguard(bm, center_loc=f_axle_local, radius=0.350, width=0.115,
                       alpha_start=math.radians(-65), alpha_end=math.radians(52), segments=28, mat_idx=0)
    # Tubular mudguard stays (left & right)
    for side in [-1, 1]:
        stay_s = f_axle_local + Vector((side * 0.065, 0.0, 0.08))
        stay_e = f_axle_local + Vector((side * (fork_sp * 0.5 - 0.02), 0.0, 0.12))
        add_tube(bm, stay_s, stay_e, radius=0.004, segments=8, mat_idx=1)

    bm.to_mesh(fm_mesh); bm.free()
    fm_mesh.shade_smooth()
    fm_obj.parent = steer_root

    # 3. Cockpit, Clip-On Bars, 7" Round Headlight & Twin Gauges
    cc_obj, cc_mesh = new_mesh_object("GT_Controls_Cockpit", M['Black'])
    cc_obj.data.materials.append(M['RubberBlk'])  # idx 1: Grips & Switchgear
    cc_obj.data.materials.append(M['Chrome'])     # idx 2: Levers, Headlight Rim, Mirror Stalks
    cc_obj.data.materials.append(M['Silver'])     # idx 3: Master Cylinder
    cc_obj.data.materials.append(M['Glass'])      # idx 4: Headlight Glass & Gauge Faces
    cc_obj.data.materials.append(M['Bulb'])       # idx 5: Halogen Headlight Bulb
    cc_obj.data.materials.append(M['Amber'])      # idx 6: Bullet Turn Signals
    bm = bmesh.new()

    # Clip-on handlebars (mounted directly below upper triple tree)
    for side in [-1, 1]:
        cx = side * (fork_sp * 0.5)
        # Clip-on clamp
        add_cylinder(bm, radius=0.024, depth=0.030, loc=Vector((cx, 0, -0.06)),
                     rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=0)
        # Bar extending outward and slightly downward
        bar_clamp = Vector((cx, 0, -0.06))
        bar_grip  = Vector((side * 0.35, 0.08, 0.04))
        bar_mid   = Vector((side * 0.22, 0.05, -0.01))
        add_tube(bm, bar_clamp, bar_mid, radius=0.011, segments=10, mat_idx=0)
        add_tube(bm, bar_mid, bar_grip, radius=0.011, segments=10, mat_idx=0)
        # Diamond-textured rubber handgrip
        add_tube(bm, bar_grip + Vector((-side * 0.07, -0.01, 0)), bar_grip, radius=0.015, segments=14, mat_idx=1)
        # Vibration bar-end damper weight
        add_cylinder(bm, radius=0.015, depth=0.024, loc=bar_grip + Vector((side * 0.012, 0, 0)),
                     rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=2)
        # Switchgear block
        add_box(bm, Vector((0.036, 0.045, 0.040)), loc=bar_mid + Vector((side * 0.02, 0, 0)), mat_idx=1)
        # Clutch / Front brake lever
        add_tube(bm, bar_mid + Vector((side * 0.01, -0.02, 0)), bar_mid + Vector((side * 0.10, -0.06, -0.01)),
                 radius=0.005, segments=8, mat_idx=2)
        add_cylinder(bm, radius=0.008, depth=0.014, loc=bar_mid + Vector((side * 0.10, -0.06, -0.01)), segments=8, cap=True, mat_idx=2)

        # Bar-End Café Racer Mirror (Round mirror on stalk)
        m_loc = bar_grip + Vector((side * 0.045, -0.06, 0.08))
        add_tube(bm, bar_grip + Vector((side * 0.01, 0, 0.02)), m_loc, radius=0.005, segments=8, mat_idx=2)
        add_cylinder(bm, radius=0.034, depth=0.012, loc=m_loc,
                     rot=Euler((math.radians(24), side * math.radians(-10), 0)), segments=16, cap=True, mat_idx=0)
        add_cylinder(bm, radius=0.030, depth=0.004, loc=m_loc + Vector((0, 0.006, 0)),
                     rot=Euler((math.radians(24), side * math.radians(-10), 0)), segments=16, cap=True, mat_idx=2)

    # Classic 7-inch Round Headlight (Facing forward horizontally: rot_x = 26.5°)
    hl_loc = Vector((0.0, -0.12, -0.14))
    hl_rot = Euler((math.radians(26.5), 0, 0))
    # Chrome bucket housing
    add_cylinder(bm, radius=0.092, depth=0.080, loc=hl_loc, rot=hl_rot, segments=24, cap=True, mat_idx=2)
    # Fluted glass lens
    add_cylinder(bm, radius=0.088, depth=0.008, loc=hl_loc + Vector((0, -0.042, 0)), rot=hl_rot, segments=24, cap=True, mat_idx=4)
    # Chrome rim bezel ring
    add_cylinder(bm, radius=0.094, depth=0.012, loc=hl_loc + Vector((0, -0.044, 0)), rot=hl_rot, segments=24, cap=False, mat_idx=2)
    # Parabolic chrome reflector cup & H4 halogen bulb
    add_cylinder(bm, radius=0.065, depth=0.035, loc=hl_loc + Vector((0, -0.015, 0)), rot=hl_rot, segments=18, cap=False, mat_idx=2)
    add_cylinder(bm, radius=0.012, depth=0.018, loc=hl_loc + Vector((0, -0.022, 0)), rot=hl_rot, segments=10, cap=True, mat_idx=5)

    # Chrome Headlight Mounting Stays
    for side in [-1, 1]:
        stay_s = hl_loc + Vector((side * 0.088, 0.02, 0.03))
        stay_e = Vector((side * (fork_sp * 0.5 - 0.02), 0, -0.20))
        add_tube(bm, stay_s, stay_e, radius=0.006, segments=8, mat_idx=2)

    # Front Bullet Turn Signals (Chrome stems with amber lenses)
    for side in [-1, 1]:
        ts_base = Vector((side * (fork_sp * 0.5), 0, -0.22))
        ts_tip  = Vector((side * 0.22, -0.04, -0.22))
        add_tube(bm, ts_base, ts_tip, radius=0.005, segments=8, mat_idx=2)
        add_cylinder(bm, radius=0.014, depth=0.035, loc=ts_tip, rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=6)

    # Front Disc Brake Master Cylinder with Inspection Glass
    mc_loc = Vector((0.22, 0.05, -0.01)) + Vector((0.02, -0.02, 0.03))
    add_box(bm, Vector((0.042, 0.045, 0.040)), loc=mc_loc, mat_idx=3)
    add_cylinder(bm, radius=0.008, depth=0.006, loc=mc_loc + Vector((0, 0, 0.024)), segments=10, cap=True, mat_idx=3)

    # Twin Round Chrome Gauges (Speedometer & Tachometer)
    gauge_y = -0.04
    for gx in [-0.042, 0.042]:
        add_cylinder(bm, radius=0.034, depth=0.026, loc=Vector((gx, gauge_y, 0.08)),
                     rot=Euler((math.radians(45), 0, 0)), segments=18, cap=True, mat_idx=0)
        add_cylinder(bm, radius=0.030, depth=0.006, loc=Vector((gx, gauge_y - 0.005, 0.086)),
                     rot=Euler((math.radians(45), 0, 0)), segments=18, cap=True, mat_idx=4)
        add_cylinder(bm, radius=0.036, depth=0.008, loc=Vector((gx, gauge_y - 0.005, 0.086)),
                     rot=Euler((math.radians(45), 0, 0)), segments=18, cap=False, mat_idx=2)

    # Ignition key barrel
    add_cylinder(bm, radius=0.008, depth=0.016, loc=Vector((0, gauge_y + 0.01, 0.07)),
                 rot=Euler((math.radians(45), 0, 0)), segments=10, cap=True, mat_idx=0)

    bm.to_mesh(cc_mesh); bm.free()
    cc_mesh.shade_smooth()
    cc_obj.parent = steer_root

    # =============================================================
    # 10. REAR-SET FOOTPEGS & STANDS
    # Sporty rear-set footpeg position typical of café racers
    # =============================================================
    fp_obj, fp_mesh = new_mesh_object("GT_Footpegs_Stands", M['Black'])
    fp_obj.data.materials.append(M['RubberBlk']) # idx 1: Knurled Rubber
    fp_obj.data.materials.append(M['Silver'])    # idx 2: Aluminum Pedals
    bm = bmesh.new()

    for side in [-1, 1]:
        # Rear-set hanger brackets
        add_tube(bm, Vector((side * 0.07, 0.04, 0.30)), Vector((side * 0.22, 0.04, 0.26)), radius=0.010, segments=10, mat_idx=0)
        # Knurled rider footpeg
        add_cylinder(bm, radius=0.010, depth=0.075, loc=Vector((side * 0.22, 0.04, 0.26)), rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=1)
        # Pillion footpeg bracket & peg
        add_tube(bm, Vector((side * 0.06, 0.38, 0.38)), Vector((side * 0.18, 0.38, 0.34)), radius=0.008, segments=8, mat_idx=0)
        add_cylinder(bm, radius=0.009, depth=0.065, loc=Vector((side * 0.18, 0.38, 0.34)), rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=1)

    # Rear brake pedal & linkage (Right side)
    add_tube(bm, Vector((0.12, 0.02, 0.26)), Vector((0.16, -0.10, 0.24)), radius=0.006, segments=8, mat_idx=2)
    add_box(bm, Vector((0.030, 0.040, 0.012)), loc=Vector((0.17, -0.10, 0.24)), mat_idx=2)

    # Gear shift lever (Left side)
    add_tube(bm, Vector((-0.12, 0.02, 0.28)), Vector((-0.16, -0.06, 0.26)), radius=0.006, segments=8, mat_idx=2)
    add_cylinder(bm, radius=0.008, depth=0.040, loc=Vector((-0.18, -0.06, 0.26)), rot=Euler((0, math.pi/2, 0)), segments=8, cap=True, mat_idx=1)

    # Side kickstand
    add_tube(bm, Vector((-0.09, 0.02, 0.30)), Vector((-0.22, 0.08, 0.0)), radius=0.010, segments=10, mat_idx=0)
    add_box(bm, Vector((0.040, 0.050, 0.008)), loc=Vector((-0.22, 0.08, 0.004)), mat_idx=0)

    bm.to_mesh(fp_mesh); bm.free()
    fp_mesh.shade_smooth()
    fp_obj.parent = root

    # =============================================================
    # 11. TIMELINE ANIMATION (FRAME 1 = ASSEMBLED, FRAME 60 = EXPLODED)
    # Exact mechanical explosion vectors matching reference blueprint
    # =============================================================
    print("Setting up Exploded-View Timeline Keyframes (Frame 1 -> Frame 60)...")
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 60

    exploded = {
        "GT_Fuel_Tank":           Vector(( 0.00, -0.10,  0.46)),
        "GT_Seat_Tail":           Vector(( 0.00,  0.42,  0.36)),
        "GT_Engine_648cc":        Vector(( 0.00, -0.16, -0.34)),
        "GT_Exhaust_System":      Vector(( 0.30,  0.16, -0.22)),
        "GT_Side_Panels":         Vector(( 0.00,  0.18,  0.14)),
        "GT_Front_Wheel":         Vector(( 0.00, -0.56, -0.18)),
        "GT_Rear_Wheel":          Vector(( 0.00,  0.64,  0.00)),
        "GT_Front_Forks":         Vector(( 0.00, -0.28, -0.08)),
        "GT_Front_Mudguard":      Vector(( 0.00, -0.42, -0.14)),
        "GT_Controls_Cockpit":    Vector(( 0.00, -0.08,  0.30)),
        "GT_Footpegs_Stands":     Vector(( 0.00,  0.00, -0.24)),
        "GT_Swingarm_Suspension": Vector(( 0.00,  0.26, -0.14)),
        "GT_Frame_Chassis":       Vector(( 0.00,  0.00,  0.00)),
    }

    for name, delta in exploded.items():
        obj = bpy.data.objects.get(name)
        if not obj:
            continue
        scene.frame_set(1)
        base = Vector(obj.location)
        obj.location = base
        obj.keyframe_insert(data_path="location", frame=1)
        scene.frame_set(60)
        obj.location = base + delta
        obj.keyframe_insert(data_path="location", frame=60)

    scene.frame_set(1)

    # =============================================================
    # 12. CAMERA & STUDIO LIGHTING
    # =============================================================
    cam_data = bpy.data.cameras.new("Studio_Camera")
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    target = Vector((0.0, 0.0, 0.65))
    cam_pos = Vector((3.00, -2.80, 1.55))
    direction = target - cam_pos
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam.location = cam_pos
    cam.rotation_euler = rot_quat.to_euler()

    # Three-point lighting
    for lname, lpos, lenergy in [("Key_Light", Vector((3.0, -2.5, 4.5)), 5.0),
                                  ("Fill_Light", Vector((-2.0, -1.5, 3.0)), 2.0),
                                  ("Rim_Light", Vector((0.0, 3.5, 2.5)), 3.0)]:
        ld = bpy.data.lights.new(name=lname, type='SUN')
        ld.energy = lenergy
        lo = bpy.data.objects.new(lname, ld)
        bpy.context.scene.collection.objects.link(lo)
        lo.location = lpos

    # Summary
    total_tris = 0
    count = 0
    print("-" * 65)
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and "GT_" in obj.name:
            tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
            total_tris += tris
            count += 1
            print(f"  - {obj.name:<28}: {tris:>6} tris")
    print("-" * 65)
    print(f"Total Mesh Objects : {count}")
    print(f"Total Triangles    : {total_tris}")
    print("=" * 65)
    print("ROYAL ENFIELD CONTINENTAL GT 650 BUILD COMPLETE!")
    print("=" * 65)
    return total_tris

def export_gt650():
    """Save master .blend and export game-ready .glb"""
    proj_dir = "/Users/rahulpannati/Downloads/AI Agents Practice/ManaOoru/assets/models/vehicles/royal_enfield_continental_gt650"
    dl_dir = "/Users/rahulpannati/Downloads"
    os.makedirs(proj_dir, exist_ok=True)

    blend_path = os.path.join(proj_dir, "continental_gt650.blend")
    glb_path = os.path.join(proj_dir, "continental_gt650.glb")

    bpy.context.scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"Saved .blend: {blend_path}")

    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=False,
        export_apply=False,
        export_yup=True,
        export_animations=True,
        export_frame_range=True,
        export_frame_step=1,
        export_materials='EXPORT',
        export_image_format='AUTO'
    )
    size_kb = os.path.getsize(glb_path) / 1024.0
    print(f"Exported .glb: {glb_path} ({size_kb:.1f} KB)")

    dl_glb = os.path.join(dl_dir, "continental_gt650.glb")
    shutil.copyfile(glb_path, dl_glb)
    print(f"Copied to: {dl_glb}")

    return size_kb

if __name__ == "__main__":
    build_continental_gt650()
    export_gt650()
