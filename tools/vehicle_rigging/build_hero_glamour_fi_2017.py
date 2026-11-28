"""
Hero Glamour FI (2017, 125 cc) - Complete High-Fidelity Blueprint Redesign
Author: Antigravity (Advanced Agentic Coding)
Reference: Hero Glamour FI 2017 Complete Reference Pack & Blueprint (media_1794256599953_1ca4ba56.jpg)

Technical Dimensions (Exact Blueprint Alignment):
- Overall Length: 2,045 mm (2.045 m)
- Overall Width: 760 mm (0.760 m)
- Overall Height: 1,075 mm (1.075 m)
- Wheelbase: 1,290 mm (1.290 m) -> Front Axle: (0.0, -0.645, 0.320), Rear Axle: (0.0, 0.645, 0.320)
- Ground Clearance: 159 mm (0.159 m)
- Seat Height: 790 mm (0.790 m)
- Wheels: 18-inch 5-Spoke Split Star Alloys (Front 240mm Ventilated Disc, Rear 130mm Drum)
- Engine: 124.7 cc Air-Cooled 4-Stroke Single Cylinder OHC (Electronic Fuel Injection)
- Fuel Tank: 12.5 L Sculpted Metal Tank with 3D Shrouds & Flush Aircraft Cap
- Pillion Grab Rail: Split Sport Aero Rails in Techno Blue Metallic
- Materials: PBR Principled BSDF (Techno Blue Metallic, Gloss Black, Engine Aluminum, Chrome, Gold Caliper, Red Spring)
- Animation: Frame 1 = Assembled, Frame 60 = Technical Exploded View (Exact Match to Reference Diagram)
- Target: ~10,000–12,000 game-ready triangles, <350 KB GLB
"""

import bpy
import bmesh
import math
import os
import shutil
from mathutils import Vector, Matrix, Euler, Quaternion

def clear_scene_for_glamour():
    """Remove existing bike objects cleanly while preserving scene camera and lights."""
    for obj in list(bpy.data.objects):
        if obj.name not in ["Glamour_Cam", "Camera", "Sun", "Light"]:
            bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        bpy.data.meshes.remove(mesh, do_unlink=True)

def create_glamour_pbr_materials():
    """Create authentic 2017 Hero Glamour FI PBR materials using Blender 5.2 Principled BSDF."""
    mats = {}

    def get_or_create(name):
        mat = bpy.data.materials.get(name)
        if mat is None:
            mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        nodes.clear()
        node_bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
        node_output = nodes.new(type='ShaderNodeOutputMaterial')
        mat.node_tree.links.new(node_bsdf.outputs['BSDF'], node_output.inputs['Surface'])
        return mat, node_bsdf

    # 1. Paint_TechnoBlue (Hero Glamour Candy Techno Blue Metallic with Clearcoat)
    m, b = get_or_create("Glamour_Paint_TechnoBlue")
    b.inputs['Base Color'].default_value = (0.015, 0.20, 0.82, 1.0)
    b.inputs['Metallic'].default_value = 0.90
    b.inputs['Roughness'].default_value = 0.16
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = 1.0
        b.inputs['Coat Roughness'].default_value = 0.03
    mats['Paint_Blue'] = m

    # 2. Paint_GlossBlack (Sporty Gloss Black for Fairings, Side Panels & Belly Pan)
    m, b = get_or_create("Glamour_Paint_GlossBlack")
    b.inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1.0)
    b.inputs['Metallic'].default_value = 0.20
    b.inputs['Roughness'].default_value = 0.20
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = 0.8
    mats['Paint_GlossBlack'] = m

    # 3. Decal_SilverGraphic (Glamour FI Silver / Cyan Lightning Decal)
    m, b = get_or_create("Glamour_Decal_SilverGraphic")
    b.inputs['Base Color'].default_value = (0.88, 0.92, 0.96, 1.0)
    b.inputs['Metallic'].default_value = 0.85
    b.inputs['Roughness'].default_value = 0.22
    mats['Decal_Silver'] = m

    # 4. Alloy_Black (5-Spoke Split Star Wheels, Frame & Swingarm)
    m, b = get_or_create("Glamour_Alloy_Black")
    b.inputs['Base Color'].default_value = (0.03, 0.03, 0.03, 1.0)
    b.inputs['Metallic'].default_value = 0.45
    b.inputs['Roughness'].default_value = 0.32
    mats['Alloy_Black'] = m

    # 5. Silver_Alu (Engine Crankcase, Fork Sliders, Muffler Heat Shield)
    m, b = get_or_create("Glamour_Silver_Alu")
    b.inputs['Base Color'].default_value = (0.76, 0.78, 0.80, 1.0)
    b.inputs['Metallic'].default_value = 0.85
    b.inputs['Roughness'].default_value = 0.26
    mats['Silver_Alu'] = m

    # 6. Chrome_Mirror (Stanchions, Mirror Stalks, Filler Cap, Fasteners)
    m, b = get_or_create("Glamour_Chrome")
    b.inputs['Base Color'].default_value = (0.95, 0.95, 0.95, 1.0)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.04
    mats['Chrome'] = m

    # 7. Red_Spring (Rear Suspension Progressive Springs)
    m, b = get_or_create("Glamour_Red_Spring")
    b.inputs['Base Color'].default_value = (0.85, 0.05, 0.05, 1.0)
    b.inputs['Metallic'].default_value = 0.15
    b.inputs['Roughness'].default_value = 0.28
    mats['Red_Spring'] = m

    # 8. Gold_Caliper (Front 240mm Disc Brake Twin-Piston Caliper)
    m, b = get_or_create("Glamour_Gold_Caliper")
    b.inputs['Base Color'].default_value = (0.78, 0.62, 0.18, 1.0)
    b.inputs['Metallic'].default_value = 0.80
    b.inputs['Roughness'].default_value = 0.30
    mats['Gold_Caliper'] = m

    # 9. Steel_Rotor (Perforated Ventilated Brake Rotor)
    m, b = get_or_create("Glamour_Steel_Rotor")
    b.inputs['Base Color'].default_value = (0.70, 0.72, 0.74, 1.0)
    b.inputs['Metallic'].default_value = 0.92
    b.inputs['Roughness'].default_value = 0.25
    mats['Steel_Rotor'] = m

    # 10. Rubber_Tire (MRF / CEAT Tread Rubber)
    m, b = get_or_create("Glamour_Rubber_Tire")
    b.inputs['Base Color'].default_value = (0.025, 0.025, 0.025, 1.0)
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = 0.88
    mats['Rubber_Tire'] = m

    # 11. Rubber_Black (Grips, Footpegs, Gaiters, Hoses)
    m, b = get_or_create("Glamour_Rubber_Black")
    b.inputs['Base Color'].default_value = (0.04, 0.04, 0.04, 1.0)
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = 0.70
    mats['Rubber_Black'] = m

    # 12. Seat_Vinyl (Textured Double-Stitched Black Vinyl)
    m, b = get_or_create("Glamour_Seat_Vinyl")
    b.inputs['Base Color'].default_value = (0.05, 0.05, 0.05, 1.0)
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = 0.65
    mats['Seat_Vinyl'] = m

    # 13. Stitch_Red (Red Accent Piping)
    m, b = get_or_create("Glamour_Stitch_Red")
    b.inputs['Base Color'].default_value = (0.85, 0.08, 0.08, 1.0)
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = 0.50
    mats['Stitch_Red'] = m

    # 14. Glass_Clear (Headlight Clear Multi-Reflector Lens)
    m, b = get_or_create("Glamour_Glass_Clear")
    b.inputs['Base Color'].default_value = (0.90, 0.94, 0.98, 1.0)
    b.inputs['Roughness'].default_value = 0.05
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 0.88
    if 'IOR' in b.inputs:
        b.inputs['IOR'].default_value = 1.50
    mats['Glass_Clear'] = m

    # 15. Visor_Tinted (Aerodynamic Smoked Front Visor)
    m, b = get_or_create("Glamour_Visor_Tinted")
    b.inputs['Base Color'].default_value = (0.02, 0.02, 0.03, 1.0)
    b.inputs['Roughness'].default_value = 0.08
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 0.75
    mats['Visor_Tinted'] = m

    # 16. Amber_Lens (Turn Signal Lenses)
    m, b = get_or_create("Glamour_Amber_Lens")
    b.inputs['Base Color'].default_value = (1.0, 0.45, 0.02, 1.0)
    b.inputs['Roughness'].default_value = 0.12
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 0.70
    mats['Amber_Lens'] = m

    # 17. Red_Lens (LED Taillight & Brake Light)
    m, b = get_or_create("Glamour_Red_Lens")
    b.inputs['Base Color'].default_value = (0.90, 0.02, 0.02, 1.0)
    b.inputs['Roughness'].default_value = 0.12
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 0.70
    mats['Red_Lens'] = m

    # 18. Headlight_Bulb (Halogen / Pilot Lamp Emission)
    m, b = get_or_create("Glamour_Headlight_Bulb")
    b.inputs['Base Color'].default_value = (1.0, 0.95, 0.85, 1.0)
    b.inputs['Roughness'].default_value = 0.20
    if 'Emission Color' in b.inputs:
        b.inputs['Emission Color'].default_value = (1.0, 0.95, 0.85, 1.0)
    if 'Emission Strength' in b.inputs:
        b.inputs['Emission Strength'].default_value = 2.5
    mats['Headlight_Bulb'] = m

    return mats

def new_mesh_object(name, primary_material=None):
    """Utility to spawn a clean object and linked mesh."""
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
    start_face = len(bm.faces)
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal((*size, 1.0)))
    for f in bm.faces[start_face:]:
        f.material_index = mat_idx

def add_cylinder(bm, radius, depth, loc=Vector((0,0,0)), rot=None, segments=16, cap=True, mat_idx=0):
    m = Matrix.Translation(loc)
    if rot:
        m = m @ rot.to_matrix().to_4x4()
    start_face = len(bm.faces)
    bmesh.ops.create_cone(
        bm,
        cap_ends=cap,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius,
        depth=depth,
        matrix=m
    )
    for f in bm.faces[start_face:]:
        f.material_index = mat_idx

def add_tube_between(bm, p1, p2, radius, segments=12, mat_idx=0):
    delta = p2 - p1
    length = delta.length
    if length < 1e-5:
        return
    center = (p1 + p2) * 0.5
    rot = delta.to_track_quat('Z', 'X')
    m = Matrix.Translation(center) @ rot.to_matrix().to_4x4()
    start_face = len(bm.faces)
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segments,
        radius1=radius,
        radius2=radius,
        depth=length,
        matrix=m
    )
    for f in bm.faces[start_face:]:
        f.material_index = mat_idx

def add_hollow_tire(bm, r_outer, r_rim, width, segments=36, mat_idx=0):
    w_half = width * 0.5
    profile = [
        (-w_half * 0.48, r_rim),
        (-w_half * 0.85, r_rim + (r_outer - r_rim) * 0.35),
        (-w_half * 0.98, r_rim + (r_outer - r_rim) * 0.72),
        (-w_half * 0.62, r_outer),
        ( 0.0,          r_outer + 0.006),
        ( w_half * 0.62, r_outer),
        ( w_half * 0.98, r_rim + (r_outer - r_rim) * 0.72),
        ( w_half * 0.85, r_rim + (r_outer - r_rim) * 0.35),
        ( w_half * 0.48, r_rim)
    ]
    rings = []
    for step in range(segments):
        theta = step * (2 * math.pi / segments)
        cos_t, sin_t = math.cos(theta), math.sin(theta)
        ring = [bm.verts.new((px, pr * cos_t, pr * sin_t)) for (px, pr) in profile]
        rings.append(ring)

    start_face = len(bm.faces)
    for step in range(segments):
        r1 = rings[step]
        r2 = rings[(step + 1) % segments]
        for p in range(len(profile) - 1):
            f = bm.faces.new([r1[p], r2[p], r2[p+1], r1[p+1]])
            f.material_index = mat_idx

def add_front_mudguard(bm, center_loc, radius, width, alpha_start, alpha_end, segments=28, mat_idx=0):
    """
    Parametric front mudguard centered over front axle in steering-root local coordinates:
    Local -Y is FORWARD, Local +Z is UP (along fork column).
    alpha=0 is top crown (+Z), alpha > 0 reaches forward and down, alpha < 0 reaches rearward towards engine.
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
            # Local Y = -curr_r * sin(alpha), Local Z = curr_r * cos(alpha)
            p = center_loc + Vector((px, -curr_r * sin_a, curr_r * cos_a))
            ring.append(bm.verts.new(p))
        rings.append(ring)

    start_face = len(bm.faces)
    for i in range(segments):
        r1 = rings[i]
        r2 = rings[i+1]
        for p in range(len(profile) - 1):
            f = bm.faces.new([r1[p], r2[p], r2[p+1], r1[p+1]])
            f.material_index = mat_idx


# =====================================================================
# MASTER REDESIGN BUILDER
# =====================================================================

def build_hero_glamour_fi_2017():
    print("=================================================================")
    print("REDESIGNING 2017 HERO GLAMOUR FI (EXACT BLUEPRINT SPECIFICATIONS)...")
    print("=================================================================")

    clear_scene_for_glamour()
    materials = create_glamour_pbr_materials()

    # Exact Reference Wheelbase & Axle Alignment
    WHEELBASE = 1.290
    WHEEL_RADIUS = 0.320 # 18-inch wheels with 80/100-18 tire
    FRONT_AXLE = Vector((0.0, -WHEELBASE * 0.5, WHEEL_RADIUS)) # (0.0, -0.645, 0.320)
    REAR_AXLE  = Vector((0.0,  WHEELBASE * 0.5, WHEEL_RADIUS)) # (0.0,  0.645, 0.320)

    # 0. Root Hierarchy
    root = bpy.data.objects.new("Root_Glamour_FI", None)
    root.empty_display_type = 'ARROWS'
    root.empty_display_size = 0.25
    bpy.context.scene.collection.objects.link(root)

    # =============================================================
    # 1. MAIN FRAME & CHASSIS (Diamond Tubular Steel Frame)
    # =============================================================
    frame_obj, frame_mesh = new_mesh_object("Glamour_Frame_Chassis", materials['Alloy_Black'])
    frame_obj.data.materials.append(materials['Silver_Alu']) # idx 1: Engine mounting bolts & gusset plates
    bm_fr = bmesh.new()

    headstock_top = Vector((0.0, -0.380, 0.940))
    headstock_bot = Vector((0.0, -0.340, 0.860))
    add_tube_between(bm_fr, headstock_bot, headstock_top, radius=0.026, segments=16, mat_idx=0)

    backbone_f = headstock_bot + Vector((0.0, 0.04, -0.02))
    backbone_mid = Vector((0.0, -0.08, 0.810))
    backbone_rear = Vector((0.0, 0.16, 0.740))
    add_tube_between(bm_fr, backbone_f, backbone_mid, radius=0.024, segments=14, mat_idx=0)
    add_tube_between(bm_fr, backbone_mid, backbone_rear, radius=0.022, segments=14, mat_idx=0)

    downtube_top = headstock_bot + Vector((0.0, 0.02, -0.04))
    downtube_bot = Vector((0.0, -0.22, 0.360))
    add_tube_between(bm_fr, downtube_top, downtube_bot, radius=0.022, segments=14, mat_idx=0)

    cradle_rear = Vector((0.0, 0.12, 0.280))
    for side in [-1, 1]:
        c_x = side * 0.08
        add_tube_between(bm_fr, downtube_bot + Vector((0, 0, 0)), Vector((c_x, -0.10, 0.280)), radius=0.014, segments=10, mat_idx=0)
        add_tube_between(bm_fr, Vector((c_x, -0.10, 0.280)), Vector((c_x, 0.12, 0.280)), radius=0.014, segments=10, mat_idx=0)
        add_box(bm_fr, Vector((0.012, 0.045, 0.045)), loc=Vector((c_x, -0.10, 0.280)), mat_idx=1)
        add_box(bm_fr, Vector((0.012, 0.045, 0.045)), loc=Vector((c_x, 0.12, 0.350)), mat_idx=1)

    subframe_mid = Vector((0.0, 0.44, 0.770))
    subframe_end = Vector((0.0, 0.82, 0.760))
    for side in [-1, 1]:
        s_x = side * 0.09
        add_tube_between(bm_fr, backbone_rear + Vector((side * 0.04, 0, 0)), Vector((s_x, 0.44, 0.770)), radius=0.013, segments=12, mat_idx=0)
        add_tube_between(bm_fr, Vector((s_x, 0.44, 0.770)), Vector((side * 0.065, 0.82, 0.760)), radius=0.012, segments=10, mat_idx=0)
        add_tube_between(bm_fr, Vector((side * 0.06, 0.12, 0.360)), Vector((s_x, 0.44, 0.770)), radius=0.013, segments=10, mat_idx=0)

    add_tube_between(bm_fr, Vector((-0.065, 0.82, 0.760)), Vector((0.065, 0.82, 0.760)), radius=0.012, segments=10, mat_idx=0)
    add_cylinder(bm_fr, radius=0.024, depth=0.18, loc=Vector((0.0, 0.15, 0.380)), rot=Euler((0, math.pi/2, 0)), segments=16, cap=True, mat_idx=0)

    # Disc horn on front downtube
    horn_loc = Vector((0.0, -0.24, 0.58))
    add_cylinder(bm_fr, radius=0.042, depth=0.018, loc=horn_loc, rot=Euler((0, math.pi/2, 0)), segments=16, cap=True, mat_idx=0)
    add_cylinder(bm_fr, radius=0.015, depth=0.022, loc=horn_loc, rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=1)
    add_tube_between(bm_fr, horn_loc, downtube_top + Vector((0, 0, -0.15)), radius=0.006, segments=8, mat_idx=1)

    bm_fr.to_mesh(frame_mesh)
    bm_fr.free()
    frame_mesh.shade_smooth()
    frame_obj.parent = root

    # =============================================================
    # 2. 18" 5-SPOKE SPLIT STAR WHEELS & BRAKES
    # Front: 240mm Ventilated Disc Rotor + Gold Twin-Piston Caliper
    # Rear: 130mm Drum Brake Hub + Torque Arm
    # =============================================================
    def create_18inch_wheel(name, is_front):
        axle_loc = FRONT_AXLE if is_front else REAR_AXLE
        wheel_obj, wheel_mesh = new_mesh_object(name, materials['Alloy_Black'])
        wheel_obj.data.materials.append(materials['Rubber_Tire']) # idx 1
        wheel_obj.data.materials.append(materials['Steel_Rotor']) # idx 2: Disc Rotor
        wheel_obj.data.materials.append(materials['Gold_Caliper'])# idx 3: Caliper
        wheel_obj.data.materials.append(materials['Silver_Alu'])  # idx 4: Drum / Hardware
        wheel_obj.data.materials.append(materials['Rubber_Black'])# idx 5: Valve Stem & Hoses

        bm = bmesh.new()
        r_outer = 0.320
        r_rim = 0.235
        t_width = 0.080 if is_front else 0.095
        rot_x = Euler((0, math.pi/2, 0))

        # Hollow tire
        add_hollow_tire(bm, r_outer, r_rim, t_width, segments=36, mat_idx=1)

        # Rim Flanges
        add_cylinder(bm, radius=r_rim + 0.012, depth=t_width * 0.72, rot=rot_x, segments=32, cap=False, mat_idx=0)
        add_cylinder(bm, radius=r_rim - 0.008, depth=t_width * 0.76, rot=rot_x, segments=32, cap=False, mat_idx=0)

        # Center Hub
        hub_rad = 0.045 if is_front else 0.065
        hub_w = 0.085 if is_front else 0.120
        add_cylinder(bm, radius=hub_rad, depth=hub_w, rot=rot_x, segments=24, cap=True, mat_idx=0)
        add_cylinder(bm, radius=0.010, depth=hub_w + 0.035, rot=rot_x, segments=14, cap=True, mat_idx=4) # Axle bolt

        # 5-Spoke Split Star Alloy Pattern
        for i in range(5):
            angle = i * (2 * math.pi / 5)
            dir_vec = Vector((0, math.cos(angle), math.sin(angle)))
            perp_vec = Vector((0, -math.sin(angle), math.cos(angle)))
            for split_sign in [-1, 1]:
                p_hub = dir_vec * hub_rad + perp_vec * (split_sign * 0.009)
                p_rim = dir_vec * (r_rim - 0.008) + perp_vec * (split_sign * 0.022)
                add_tube_between(bm, p_hub, p_rim, radius=0.0075, segments=10, mat_idx=0)

        # Valve Stem
        v_angle = 1.25
        v_dir = Vector((0, math.cos(v_angle), math.sin(v_angle)))
        add_cylinder(bm, radius=0.004, depth=0.028, loc=v_dir * (r_rim + 0.004) + Vector((t_width * 0.32, 0, 0)), rot=Euler((math.radians(20), 0, 0)), segments=8, cap=True, mat_idx=5)

        if is_front:
            # 240mm Ventilated Disc Rotor on Right Side
            disc_x = 0.046
            add_cylinder(bm, radius=0.120, depth=0.0045, loc=Vector((disc_x, 0, 0)), rot=rot_x, segments=32, cap=True, mat_idx=2)
            add_cylinder(bm, radius=0.055, depth=0.0055, loc=Vector((disc_x, 0, 0)), rot=rot_x, segments=24, cap=True, mat_idx=0)
            # Rotor ventilation slots / holes
            for r_hole in [0.082, 0.104]:
                for h in range(12):
                    ha = h * (2 * math.pi / 12) + (0.1 if r_hole > 0.09 else 0.0)
                    add_cylinder(bm, radius=0.004, depth=0.007, loc=Vector((disc_x, r_hole * math.cos(ha), r_hole * math.sin(ha))), rot=rot_x, segments=8, cap=True, mat_idx=0)
            # 6 Carrier Mounting Bolts
            for b_idx in range(6):
                ba = b_idx * (2 * math.pi / 6)
                add_cylinder(bm, radius=0.0045, depth=0.010, loc=Vector((disc_x + 0.003, 0.065 * math.cos(ba), 0.065 * math.sin(ba))), rot=rot_x, segments=8, cap=True, mat_idx=4)

            # Gold Twin-Piston Brake Caliper
            cal_loc = Vector((disc_x + 0.004, 0.078, 0.085))
            add_box(bm, Vector((0.038, 0.082, 0.058)), loc=cal_loc, rot=Euler((math.radians(40), 0, 0)), mat_idx=3)
            add_cylinder(bm, radius=0.012, depth=0.018, loc=cal_loc + Vector((-0.015, -0.02, 0.01)), rot=rot_x, segments=12, cap=True, mat_idx=3)
            add_cylinder(bm, radius=0.012, depth=0.018, loc=cal_loc + Vector((-0.015, 0.02, -0.01)), rot=rot_x, segments=12, cap=True, mat_idx=3)
            # Bleeder screw & hydraulic banjo fitting
            add_cylinder(bm, radius=0.004, depth=0.015, loc=cal_loc + Vector((0.012, 0.03, 0.025)), segments=8, cap=True, mat_idx=4)
            add_cylinder(bm, radius=0.006, depth=0.014, loc=cal_loc + Vector((0.005, -0.035, -0.01)), rot=rot_x, segments=8, cap=True, mat_idx=4)
        else:
            # 130mm Drum Brake Hub on Left Side
            drum_x = -0.036
            add_cylinder(bm, radius=0.078, depth=0.045, loc=Vector((drum_x, 0, 0)), rot=rot_x, segments=28, cap=True, mat_idx=4)
            add_cylinder(bm, radius=0.018, depth=0.025, loc=Vector((drum_x - 0.025, 0, 0)), rot=rot_x, segments=14, cap=True, mat_idx=0)
            # Torque arm & brake actuator cam
            add_tube_between(bm, Vector((drum_x - 0.015, 0.05, 0.02)), Vector((drum_x - 0.015, -0.26, 0.06)), radius=0.008, segments=10, mat_idx=4)
            add_tube_between(bm, Vector((drum_x - 0.025, 0.05, 0.02)), Vector((drum_x - 0.025, 0.08, 0.06)), radius=0.006, segments=8, mat_idx=4)

            # Rear 42T Drive Sprocket on Right Side
            sprock_x = 0.055
            add_cylinder(bm, radius=0.108, depth=0.006, loc=Vector((sprock_x, 0, 0)), rot=rot_x, segments=36, cap=True, mat_idx=4)
            for sp_b in range(4):
                sa = sp_b * (math.pi / 2)
                add_cylinder(bm, radius=0.005, depth=0.012, loc=Vector((sprock_x + 0.003, 0.065 * math.cos(sa), 0.065 * math.sin(sa))), rot=rot_x, segments=8, cap=True, mat_idx=4)

        bm.to_mesh(wheel_mesh)
        bm.free()
        wheel_mesh.shade_smooth()
        wheel_obj.location = axle_loc
        return wheel_obj

    front_wheel_obj = create_18inch_wheel("Glamour_Front_Wheel", is_front=True)
    rear_wheel_obj  = create_18inch_wheel("Glamour_Rear_Wheel", is_front=False)
    rear_wheel_obj.parent = root

    # =============================================================
    # 3. 124.7 cc VERTICAL FI ENGINE & THROTTLE BODY
    # =============================================================
    engine_obj, engine_mesh = new_mesh_object("Glamour_Engine_125cc", materials['Paint_GlossBlack'])
    engine_obj.data.materials.append(materials['Silver_Alu'])   # idx 1: Silver Crankcase & Fin Edges
    engine_obj.data.materials.append(materials['Chrome'])       # idx 2: Kickstarter, Bolts & Plugs
    engine_obj.data.materials.append(materials['Rubber_Black']) # idx 3: Manifolds, Boots & Cables
    bm_en = bmesh.new()

    crank_loc = Vector((0.0, -0.06, 0.380))
    rot_x = Euler((0, math.pi/2, 0))

    # Crankcase Central Block
    add_cylinder(bm_en, radius=0.130, depth=0.22, loc=crank_loc, rot=rot_x, segments=24, cap=True, mat_idx=0)
    add_box(bm_en, Vector((0.21, 0.16, 0.13)), loc=crank_loc + Vector((0.0, 0.06, -0.03)), mat_idx=0)

    # Left Alternator Cover with "Hero" Badge
    add_cylinder(bm_en, radius=0.095, depth=0.038, loc=crank_loc + Vector((-0.125, -0.01, 0.0)), rot=rot_x, segments=24, cap=True, mat_idx=1)
    add_box(bm_en, Vector((0.010, 0.075, 0.024)), loc=crank_loc + Vector((-0.146, -0.01, 0.0)), mat_idx=2)
    # Electric Starter Motor Housing (Top-front of crankcase)
    add_cylinder(bm_en, radius=0.032, depth=0.14, loc=crank_loc + Vector((-0.02, -0.10, 0.08)), rot=rot_x, segments=16, cap=True, mat_idx=1)

    # Right Clutch Cover & Oil Sight Glass
    add_cylinder(bm_en, radius=0.100, depth=0.042, loc=crank_loc + Vector((0.130, 0.02, 0.0)), rot=rot_x, segments=24, cap=True, mat_idx=1)
    add_cylinder(bm_en, radius=0.024, depth=0.016, loc=crank_loc + Vector((0.155, 0.06, 0.06)), rot=rot_x, segments=14, cap=True, mat_idx=2) # Oil cap
    add_cylinder(bm_en, radius=0.014, depth=0.008, loc=crank_loc + Vector((0.152, -0.02, -0.04)), rot=rot_x, segments=12, cap=True, mat_idx=2) # Sight glass
    add_box(bm_en, Vector((0.015, 0.045, 0.020)), loc=crank_loc + Vector((0.12, 0.08, 0.11)), rot=Euler((math.radians(20), 0, 0)), mat_idx=2)

    # Upright Cylinder Block & Air-Cooled Fins (silver edges)
    cyl_loc = crank_loc + Vector((0.0, -0.08, 0.18))
    add_cylinder(bm_en, radius=0.068, depth=0.16, loc=cyl_loc, segments=20, cap=True, mat_idx=0)
    for f in range(8):
        f_z = cyl_loc.z - 0.07 + f * 0.020
        add_box(bm_en, Vector((0.168, 0.152, 0.006)), loc=Vector((cyl_loc.x, cyl_loc.y, f_z)), mat_idx=0)
        add_box(bm_en, Vector((0.170, 0.154, 0.002)), loc=Vector((cyl_loc.x, cyl_loc.y, f_z)), mat_idx=1)

    # Cylinder Head & Rocker Cover
    head_loc = cyl_loc + Vector((0.0, 0.0, 0.14))
    add_cylinder(bm_en, radius=0.072, depth=0.07, loc=head_loc, segments=20, cap=True, mat_idx=1)
    # Spark plug angled forward with rubber boot & ignition HT lead
    add_cylinder(bm_en, radius=0.011, depth=0.055, loc=head_loc + Vector((0.04, -0.05, 0.03)), rot=Euler((math.radians(35), 0, 0)), segments=10, cap=True, mat_idx=2)
    add_tube_between(bm_en, head_loc + Vector((0.04, -0.07, 0.05)), head_loc + Vector((0.02, 0.08, 0.10)), radius=0.005, segments=8, mat_idx=3)

    # Keihin Electronic Fuel Injection (FI) Throttle Body & Airbox
    fi_loc = cyl_loc + Vector((0.0, 0.12, 0.08))
    add_tube_between(bm_en, head_loc + Vector((0.0, 0.04, -0.02)), fi_loc, radius=0.018, segments=12, mat_idx=0)
    add_box(bm_en, Vector((0.068, 0.065, 0.075)), loc=fi_loc, mat_idx=0)
    add_cylinder(bm_en, radius=0.018, depth=0.035, loc=fi_loc + Vector((0.04, 0.0, 0.02)), rot=rot_x, segments=12, cap=True, mat_idx=1)
    add_cylinder(bm_en, radius=0.008, depth=0.040, loc=fi_loc + Vector((-0.03, -0.01, 0.04)), segments=8, cap=True, mat_idx=2)
    add_tube_between(bm_en, fi_loc + Vector((0.0, 0.03, 0.0)), Vector((0.0, 0.22, 0.48)), radius=0.026, segments=12, mat_idx=3)
    add_cylinder(bm_en, radius=0.028, depth=0.010, loc=fi_loc + Vector((0.0, 0.05, 0.02)), rot=Euler((math.radians(45), 0, 0)), segments=12, cap=True, mat_idx=2)
    add_box(bm_en, Vector((0.16, 0.18, 0.16)), loc=Vector((0.0, 0.26, 0.50)), mat_idx=0)

    # Chrome Kickstarter Lever (Right Side)
    kick_pivot = crank_loc + Vector((0.150, 0.06, -0.02))
    add_cylinder(bm_en, radius=0.016, depth=0.035, loc=kick_pivot, rot=rot_x, segments=12, cap=True, mat_idx=2)
    add_tube_between(bm_en, kick_pivot + Vector((0.015, 0.0, 0.0)), kick_pivot + Vector((0.045, 0.08, 0.18)), radius=0.009, segments=10, mat_idx=2)
    add_cylinder(bm_en, radius=0.012, depth=0.065, loc=kick_pivot + Vector((0.075, 0.08, 0.18)), rot=rot_x, segments=10, cap=True, mat_idx=3)

    # Dual-Ended Toe-Heel Gear Shift Pedal (Left Side)
    shift_pivot = crank_loc + Vector((-0.145, -0.02, -0.04))
    add_cylinder(bm_en, radius=0.013, depth=0.035, loc=shift_pivot, rot=rot_x, segments=10, cap=True, mat_idx=2)
    add_tube_between(bm_en, shift_pivot, shift_pivot + Vector((-0.02, -0.08, -0.01)), radius=0.007, segments=8, mat_idx=2)
    add_cylinder(bm_en, radius=0.010, depth=0.045, loc=shift_pivot + Vector((-0.04, -0.08, -0.01)), rot=rot_x, segments=10, cap=True, mat_idx=3)
    add_tube_between(bm_en, shift_pivot, shift_pivot + Vector((-0.02, 0.08, -0.01)), radius=0.007, segments=8, mat_idx=2)
    add_cylinder(bm_en, radius=0.010, depth=0.045, loc=shift_pivot + Vector((-0.04, 0.08, -0.01)), rot=rot_x, segments=10, cap=True, mat_idx=3)

    bm_en.to_mesh(engine_mesh)
    bm_en.free()
    engine_mesh.shade_smooth()
    engine_obj.parent = root

    # =============================================================
    # 4. SPORTY EXHAUST SYSTEM (Header, O2 Sensor, Canister & Heat Shield)
    # =============================================================
    exhaust_obj, exhaust_mesh = new_mesh_object("Glamour_Exhaust_System", materials['Paint_GlossBlack'])
    exhaust_obj.data.materials.append(materials['Silver_Alu']) # idx 1: Angular Satin Heat Shield
    exhaust_obj.data.materials.append(materials['Chrome'])     # idx 2: Tip & O2 Sensor
    bm_ex = bmesh.new()

    ex_port = head_loc + Vector((0.0, -0.07, -0.02))
    add_tube_between(bm_ex, ex_port, Vector((0.08, -0.18, 0.26)), radius=0.018, segments=14, mat_idx=0)
    add_cylinder(bm_ex, radius=0.008, depth=0.022, loc=Vector((0.07, -0.14, 0.28)), rot=Euler((math.radians(45), 0, 0)), segments=8, cap=True, mat_idx=2)
    add_tube_between(bm_ex, Vector((0.08, -0.18, 0.26)), Vector((0.14, 0.10, 0.24)), radius=0.020, segments=14, mat_idx=0)

    # Upswept Oval/Polygon Muffler
    muffler_start = Vector((0.14, 0.10, 0.24))
    muffler_end   = Vector((0.17, 0.78, 0.36))
    add_tube_between(bm_ex, muffler_start, muffler_end, radius=0.046, segments=18, mat_idx=0)
    add_cylinder(bm_ex, radius=0.022, depth=0.040, loc=muffler_end + Vector((0.0, 0.02, 0.01)), rot=Euler((math.radians(12), 0, 0)), segments=14, cap=True, mat_idx=2)

    # Angular Sculpted Satin Heat Shield with airflow vents & Allen bolts
    hs_loc = Vector((0.190, 0.38, 0.30))
    add_box(bm_ex, Vector((0.012, 0.32, 0.095)), loc=hs_loc, rot=Euler((math.radians(11), 0, 0)), mat_idx=1)
    add_box(bm_ex, Vector((0.014, 0.060, 0.012)), loc=hs_loc + Vector((0.002, -0.05, 0.01)), rot=Euler((math.radians(11), 0, 0)), mat_idx=0)
    add_box(bm_ex, Vector((0.014, 0.060, 0.012)), loc=hs_loc + Vector((0.002,  0.05, 0.01)), rot=Euler((math.radians(11), 0, 0)), mat_idx=0)
    add_cylinder(bm_ex, radius=0.006, depth=0.016, loc=hs_loc + Vector((0.008, -0.12, 0.0)), rot=Euler((0, math.pi/2, 0)), segments=8, cap=True, mat_idx=2)
    add_cylinder(bm_ex, radius=0.006, depth=0.016, loc=hs_loc + Vector((0.008,  0.12, 0.0)), rot=Euler((0, math.pi/2, 0)), segments=8, cap=True, mat_idx=2)

    bm_ex.to_mesh(exhaust_mesh)
    bm_ex.free()
    exhaust_mesh.shade_smooth()
    exhaust_obj.parent = root

    # =============================================================
    # 5. MUSCULAR 12.5L FUEL TANK & 3D FRONT SHROUDS (Techno Blue)
    # =============================================================
    tank_obj, tank_mesh = new_mesh_object("Glamour_Fuel_Tank", materials['Paint_Blue'])
    tank_obj.data.materials.append(materials['Paint_GlossBlack']) # idx 1: Shroud vents & knee grip
    tank_obj.data.materials.append(materials['Decal_Silver'])    # idx 2: "Glamour FI" Silver graphic
    tank_obj.data.materials.append(materials['Silver_Alu'])      # idx 3: Flush Aircraft Fuel Cap
    tank_obj.data.materials.append(materials['Chrome'])          # idx 4: Fuel Cap Screws & Key Flap
    bm_tk = bmesh.new()

    tank_stations = [
        (-0.35, [(0.0, 0.88), (0.08, 0.87), (0.13, 0.84), (0.13, 0.76), (0.08, 0.73), (0.0, 0.73)]),
        (-0.22, [(0.0, 0.96), (0.12, 0.95), (0.19, 0.89), (0.19, 0.78), (0.11, 0.74), (0.0, 0.74)]),
        (-0.08, [(0.0, 0.98), (0.13, 0.97), (0.20, 0.90), (0.20, 0.78), (0.11, 0.74), (0.0, 0.74)]),
        ( 0.04, [(0.0, 0.93), (0.10, 0.92), (0.16, 0.86), (0.16, 0.78), (0.09, 0.75), (0.0, 0.75)]),
        ( 0.14, [(0.0, 0.84), (0.07, 0.83), (0.11, 0.79), (0.11, 0.76), (0.06, 0.75), (0.0, 0.75)])
    ]

    tk_rings = []
    for y, pts in tank_stations:
        ring = []
        for x, z in reversed(pts[1:]):
            ring.append(bm_tk.verts.new((-x, y, z)))
        for x, z in pts:
            ring.append(bm_tk.verts.new((x, y, z)))
        tk_rings.append(ring)

    for i in range(len(tk_rings) - 1):
        r1 = tk_rings[i]
        r2 = tk_rings[i+1]
        for j in range(len(r1) - 1):
            f = bm_tk.faces.new([r1[j], r2[j], r2[j+1], r1[j+1]])
            f.material_index = 0

    front_cap = tk_rings[0]
    bm_tk.faces.new([front_cap[0], front_cap[1], front_cap[2], front_cap[3], front_cap[4], front_cap[5]])
    bm_tk.faces.new([front_cap[5], front_cap[6], front_cap[7], front_cap[8], front_cap[9], front_cap[0]])
    rear_cap = tk_rings[-1]
    bm_tk.faces.new([rear_cap[0], rear_cap[9], rear_cap[8], rear_cap[7], rear_cap[6], rear_cap[5]])
    bm_tk.faces.new([rear_cap[5], rear_cap[4], rear_cap[3], rear_cap[2], rear_cap[1], rear_cap[0]])

    # 3D Aerodynamic Shrouds extending forward from tank flanks with air intake vents
    for side in [-1, 1]:
        s_sign = 1 if side == 1 else -1
        # Shroud body in Techno Blue
        add_box(bm_tk, Vector((0.024, 0.18, 0.14)), loc=Vector((side * 0.21, -0.26, 0.82)), rot=Euler((math.radians(12), side * math.radians(-10), 0)), mat_idx=0)
        # Recessed Air Intake Scoop (Gloss Black)
        add_box(bm_tk, Vector((0.016, 0.12, 0.05)), loc=Vector((side * 0.22, -0.26, 0.79)), rot=Euler((math.radians(12), side * math.radians(-10), 0)), mat_idx=1)
        # "Glamour FI" Silver Graphic Slashes
        add_box(bm_tk, Vector((0.005, 0.16, 0.02)), loc=Vector((side * 0.225, -0.25, 0.84)), rot=Euler((math.radians(8), side * math.radians(-10), 0)), mat_idx=2)
        # Knee Grip Pads (Matte Black)
        add_box(bm_tk, Vector((0.010, 0.15, 0.08)), loc=Vector((side * 0.185, -0.02, 0.84)), rot=Euler((math.radians(-6), 0, 0)), mat_idx=1)

    # Flush Aircraft Fuel Filler Cap (Silver Alu with 6 Allen bolts & Keyway flap)
    cap_center = Vector((0.0, -0.10, 0.985))
    add_cylinder(bm_tk, radius=0.052, depth=0.010, loc=cap_center, segments=24, cap=True, mat_idx=3)
    add_cylinder(bm_tk, radius=0.032, depth=0.014, loc=cap_center + Vector((0, 0, 0.004)), segments=20, cap=True, mat_idx=3)
    add_box(bm_tk, Vector((0.015, 0.028, 0.006)), loc=cap_center + Vector((0, 0.005, 0.012)), mat_idx=4)
    for i in range(6):
        a = i * (math.pi / 3)
        add_cylinder(bm_tk, radius=0.0035, depth=0.008, loc=cap_center + Vector((0.042 * math.cos(a), 0.042 * math.sin(a), 0.008)), segments=8, cap=True, mat_idx=4)

    bm_tk.to_mesh(tank_mesh)
    bm_tk.free()
    tank_mesh.shade_smooth()
    tank_obj.parent = root

    # =============================================================
    # 6. SIDE PANELS, BATTERY BOX & FI LOGOS
    # =============================================================
    side_panels_obj, side_panels_mesh = new_mesh_object("Glamour_Side_Panels", materials['Paint_GlossBlack'])
    side_panels_obj.data.materials.append(materials['Decal_Silver']) # idx 1: Silver Stripe
    side_panels_obj.data.materials.append(materials['Chrome'])       # idx 2: Side panel lock
    bm_sp = bmesh.new()

    for side in [-1, 1]:
        sp_x = side * 0.145
        add_box(bm_sp, Vector((0.038, 0.28, 0.18)), loc=Vector((sp_x, 0.18, 0.62)), rot=Euler((math.radians(-8), 0, 0)), mat_idx=0)
        add_box(bm_sp, Vector((0.006, 0.22, 0.032)), loc=Vector((side * 0.165, 0.18, 0.63)), rot=Euler((math.radians(-8), 0, 0)), mat_idx=1)
        if side == -1:
            add_cylinder(bm_sp, radius=0.009, depth=0.012, loc=Vector((-0.166, 0.12, 0.65)), rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=2)

    bm_sp.to_mesh(side_panels_mesh)
    bm_sp.free()
    side_panels_mesh.shade_smooth()
    side_panels_obj.parent = root

    # =============================================================
    # 7. STEPPED DUAL SEAT, SPLIT BLUE PILLION GRAB RAIL & TAIL COWL
    # =============================================================
    seat_obj, seat_mesh = new_mesh_object("Glamour_Seat_Tail", materials['Seat_Vinyl'])
    seat_obj.data.materials.append(materials['Paint_Blue'])       # idx 1: Split Grab Rail & Tail Cowl
    seat_obj.data.materials.append(materials['Red_Lens'])         # idx 2: LED Taillight
    seat_obj.data.materials.append(materials['Paint_GlossBlack']) # idx 3: Rear Fender Extender
    seat_obj.data.materials.append(materials['Amber_Lens'])       # idx 4: Rear Turn Indicators
    seat_obj.data.materials.append(materials['Stitch_Red'])       # idx 5: Red Accent Stitching
    bm_st = bmesh.new()

    seat_stations = [
        (0.12, [(0.0, 0.83), (0.08, 0.83), (0.12, 0.81), (0.11, 0.74), (0.0, 0.74)]),
        (0.26, [(0.0, 0.81), (0.09, 0.81), (0.14, 0.79), (0.12, 0.73), (0.0, 0.73)]),
        (0.42, [(0.0, 0.84), (0.10, 0.84), (0.14, 0.81), (0.12, 0.74), (0.0, 0.74)]),
        (0.58, [(0.0, 0.84), (0.10, 0.84), (0.13, 0.81), (0.11, 0.74), (0.0, 0.74)]),
        (0.70, [(0.0, 0.83), (0.07, 0.83), (0.09, 0.80), (0.08, 0.75), (0.0, 0.75)])
    ]

    st_rings = []
    for y, pts in seat_stations:
        ring = []
        for x, z in reversed(pts[1:]):
            ring.append(bm_st.verts.new((-x, y, z)))
        for x, z in pts:
            ring.append(bm_st.verts.new((x, y, z)))
        st_rings.append(ring)

    for i in range(len(st_rings) - 1):
        r1 = st_rings[i]
        r2 = st_rings[i+1]
        for j in range(len(r1) - 1):
            f = bm_st.faces.new([r1[j], r2[j], r2[j+1], r1[j+1]])
            f.material_index = 0

    front_st = st_rings[0]
    bm_st.faces.new([front_st[0], front_st[1], front_st[2], front_st[3], front_st[4]])
    bm_st.faces.new([front_st[4], front_st[5], front_st[6], front_st[7], front_st[0]])
    rear_st = st_rings[-1]
    bm_st.faces.new([rear_st[0], rear_st[7], rear_st[6], rear_st[5], rear_st[4]])
    bm_st.faces.new([rear_st[4], rear_st[3], rear_st[2], rear_st[1], rear_st[0]])

    # Red sport stitching piping along seat contours
    for side in [-1, 1]:
        add_tube_between(bm_st, Vector((side * 0.12, 0.14, 0.81)), Vector((side * 0.14, 0.28, 0.79)), radius=0.003, segments=6, mat_idx=5)
        add_tube_between(bm_st, Vector((side * 0.14, 0.28, 0.79)), Vector((side * 0.14, 0.44, 0.81)), radius=0.003, segments=6, mat_idx=5)
        add_tube_between(bm_st, Vector((side * 0.14, 0.44, 0.81)), Vector((side * 0.10, 0.68, 0.80)), radius=0.003, segments=6, mat_idx=5)

    # Authentic 2-Piece Split Aero Pillion Grab Rail in Candy Techno Blue
    for side in [-1, 1]:
        # Aerodynamic horn-shaped wing handle flanking pillion seat
        add_tube_between(bm_st, Vector((side * 0.12, 0.54, 0.80)), Vector((side * 0.14, 0.66, 0.84)), radius=0.012, segments=10, mat_idx=1)
        add_tube_between(bm_st, Vector((side * 0.14, 0.66, 0.84)), Vector((side * 0.11, 0.78, 0.82)), radius=0.011, segments=10, mat_idx=1)
        add_tube_between(bm_st, Vector((side * 0.11, 0.78, 0.82)), Vector((side * 0.08, 0.79, 0.78)), radius=0.009, segments=8, mat_idx=1)

    # Sleek Upswept Blue Tail Cowl
    tail_loc = Vector((0.0, 0.76, 0.76))
    add_box(bm_st, Vector((0.17, 0.18, 0.09)), loc=tail_loc, rot=Euler((math.radians(-14), 0, 0)), mat_idx=1)

    # Clear/Red LED Taillight
    add_box(bm_st, Vector((0.14, 0.03, 0.07)), loc=tail_loc + Vector((0.0, 0.10, 0.01)), rot=Euler((math.radians(-14), 0, 0)), mat_idx=2)

    # Rear Box Turn Indicators on stems
    for side in [-1, 1]:
        ind_x = side * 0.155
        add_cylinder(bm_st, radius=0.006, depth=0.06, loc=Vector((side * 0.11, 0.82, 0.68)), rot=Euler((0, math.pi/2, 0)), segments=8, cap=True, mat_idx=3)
        add_box(bm_st, Vector((0.055, 0.040, 0.045)), loc=Vector((ind_x, 0.82, 0.68)), mat_idx=4)

    # Rear Fender Mudguard Extender & License Plate Holder
    add_box(bm_st, Vector((0.13, 0.22, 0.035)), loc=Vector((0.0, 0.88, 0.58)), rot=Euler((math.radians(-32), 0, 0)), mat_idx=3)
    add_box(bm_st, Vector((0.15, 0.015, 0.08)), loc=Vector((0.0, 0.94, 0.48)), rot=Euler((math.radians(-15), 0, 0)), mat_idx=3)
    add_cylinder(bm_st, radius=0.016, depth=0.008, loc=Vector((0.0, 0.95, 0.42)), rot=Euler((math.radians(-15), 0, 0)), segments=12, cap=True, mat_idx=2)

    bm_st.to_mesh(seat_mesh)
    bm_st.free()
    seat_mesh.shade_smooth()
    seat_obj.parent = root

    # =============================================================
    # 8. REAR SWINGARM, CHAIN DRIVE & RED HYDRAULIC SHOCKS
    # =============================================================
    swingarm_obj, swingarm_mesh = new_mesh_object("Glamour_Swingarm_Drive", materials['Paint_GlossBlack'])
    swingarm_obj.data.materials.append(materials['Silver_Alu']) # idx 1: Axle bolts & adjusters
    bm_sw = bmesh.new()

    for side in [-1, 1]:
        sw_x = side * 0.09
        add_tube_between(bm_sw, Vector((sw_x, 0.15, 0.380)), Vector((side * 0.11, REAR_AXLE.y, REAR_AXLE.z)), radius=0.018, segments=12, mat_idx=0)
        add_box(bm_sw, Vector((0.024, 0.052, 0.038)), loc=Vector((side * 0.11, REAR_AXLE.y, REAR_AXLE.z)), mat_idx=1)
        add_cylinder(bm_sw, radius=0.006, depth=0.022, loc=Vector((side * 0.11, REAR_AXLE.y + 0.035, REAR_AXLE.z)), rot=Euler((math.radians(90), 0, 0)), segments=8, cap=True, mat_idx=1)

    add_cylinder(bm_sw, radius=0.022, depth=0.18, loc=Vector((0.0, 0.22, 0.370)), rot=Euler((0, math.pi/2, 0)), segments=14, cap=True, mat_idx=0)
    add_box(bm_sw, Vector((0.045, 0.52, 0.11)), loc=Vector((0.065, 0.38, 0.355)), mat_idx=0) # Chain guard

    bm_sw.to_mesh(swingarm_mesh)
    bm_sw.free()
    swingarm_mesh.shade_smooth()
    swingarm_obj.parent = root

    # Dual 5-Step Adjustable Hydraulic Rear Shocks with Red Springs
    shocks_obj, shocks_mesh = new_mesh_object("Glamour_Rear_Shocks", materials['Red_Spring'])
    shocks_obj.data.materials.append(materials['Chrome'])     # idx 1: Damper rod & mounting eyes
    shocks_obj.data.materials.append(materials['Alloy_Black'])# idx 2: Lower adjuster cam
    shocks_obj.data.materials.append(materials['Rubber_Black'])# idx 3: Bump stop
    bm_sk = bmesh.new()

    for side in [-1, 1]:
        s_top = Vector((side * 0.115, 0.48, 0.680))
        s_bot = Vector((side * 0.125, REAR_AXLE.y - 0.08, REAR_AXLE.z + 0.04))
        add_cylinder(bm_sk, radius=0.014, depth=0.024, loc=s_top, rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=1)
        add_cylinder(bm_sk, radius=0.014, depth=0.024, loc=s_bot, rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=1)
        add_tube_between(bm_sk, s_top, s_bot, radius=0.007, segments=10, mat_idx=1)
        add_tube_between(bm_sk, s_top, (s_top + s_bot) * 0.5, radius=0.019, segments=14, mat_idx=1)
        # Red Coiled Progressive Spring
        add_tube_between(bm_sk, s_top + Vector((0, 0.01, -0.04)), s_bot + Vector((0, -0.01, 0.04)), radius=0.028, segments=16, mat_idx=0)
        # 5-step preload adjuster collar
        add_cylinder(bm_sk, radius=0.024, depth=0.035, loc=s_bot + Vector((0, -0.01, 0.03)), segments=12, cap=True, mat_idx=2)
        # Rubber bump stop
        add_cylinder(bm_sk, radius=0.015, depth=0.022, loc=s_top + Vector((0, 0.01, -0.12)), segments=10, cap=True, mat_idx=3)

    bm_sk.to_mesh(shocks_mesh)
    bm_sk.free()
    shocks_mesh.shade_smooth()
    shocks_obj.parent = root

    # =============================================================
    # 9. FRONT STEERING ASSEMBLY & DETAILED AERODYNAMIC COWL
    # Telescopic Forks, Parametric Mudguard, V-Cowl, Visor, Headlight & Meter
    # =============================================================
    rake = math.radians(26.5)
    steering_pivot = Vector((0.0, -0.360, 0.905))
    steering_root = bpy.data.objects.new("Glamour_Steering_Assembly", None)
    steering_root.location = steering_pivot
    steering_root.rotation_euler = Euler((rake, 0, 0), 'XYZ')
    bpy.context.scene.collection.objects.link(steering_root)
    steering_root.parent = root

    fork_length = 0.655
    fork_spacing = 0.170

    # 1. Front Fork Telescopic Tubes
    fork_obj, fork_mesh = new_mesh_object("Glamour_Front_Forks", materials['Chrome'])
    fork_obj.data.materials.append(materials['Silver_Alu'])  # idx 1: Sliders
    fork_obj.data.materials.append(materials['Alloy_Black']) # idx 2: Triple clamp
    fork_obj.data.materials.append(materials['Rubber_Black'])# idx 3: Dust seals & brake hose
    bm_fk = bmesh.new()

    # Upper & Lower Triple Clamps
    add_box(bm_fk, Vector((fork_spacing + 0.05, 0.05, 0.024)), loc=Vector((0.0, 0.0, 0.02)), mat_idx=2)
    add_box(bm_fk, Vector((fork_spacing + 0.05, 0.05, 0.028)), loc=Vector((0.0, 0.0, -0.14)), mat_idx=2)

    for side in [-1, 1]:
        fx = side * (fork_spacing * 0.5)
        # Upper Chrome Stanchions
        add_tube_between(bm_fk, Vector((fx, 0.0, 0.04)), Vector((fx, 0.0, -0.30)), radius=0.015, segments=16, mat_idx=0)
        # Rubber Dust Seals
        add_cylinder(bm_fk, radius=0.024, depth=0.018, loc=Vector((fx, 0.0, -0.31)), segments=14, cap=True, mat_idx=3)
        # Lower Aluminum Sliders
        add_tube_between(bm_fk, Vector((fx, 0.0, -0.30)), Vector((fx, 0.0, -fork_length)), radius=0.021, segments=16, mat_idx=1)
        # Axle dropout boss
        add_box(bm_fk, Vector((0.040, 0.058, 0.068)), loc=Vector((fx, 0.0, -fork_length)), mat_idx=1)
        add_cylinder(bm_fk, radius=0.005, depth=0.015, loc=Vector((fx, 0.025, -fork_length + 0.015)), segments=8, cap=True, mat_idx=0)

    # Front hydraulic brake hose running from right fork slider up to handlebars
    add_tube_between(bm_fk, Vector((0.05, 0.02, -fork_length + 0.10)), Vector((0.08, 0.03, -0.10)), radius=0.004, segments=8, mat_idx=3)
    add_tube_between(bm_fk, Vector((0.08, 0.03, -0.10)), Vector((0.14, 0.05, 0.12)), radius=0.004, segments=8, mat_idx=3)

    bm_fk.to_mesh(fork_mesh)
    bm_fk.free()
    fork_mesh.shade_smooth()
    fork_obj.parent = steering_root

    # 2. Aerodynamic Candy Blue Front Mudguard (Accurate Parametric Arc)
    fender_obj, fender_mesh = new_mesh_object("Glamour_Front_Fender", materials['Paint_Blue'])
    fender_obj.data.materials.append(materials['Paint_GlossBlack'])
    fender_obj.data.materials.append(materials['Silver_Alu'])
    bm_fd = bmesh.new()

    f_axle_local = Vector((0.0, 0.0, -fork_length))
    # Alpha: 0 is top crown, +52 deg reaches forward/down, -68 deg reaches back towards engine
    add_front_mudguard(bm_fd, center_loc=f_axle_local, radius=0.342, width=0.108,
                       alpha_start=math.radians(-68), alpha_end=math.radians(52), segments=28, mat_idx=0)
    # Rear mud flap extension (Gloss Black)
    flap_rear_p = f_axle_local + Vector((0.0, -0.342 * math.sin(math.radians(-68)), 0.342 * math.cos(math.radians(-68))))
    add_box(bm_fd, Vector((0.10, 0.014, 0.06)), loc=flap_rear_p + Vector((0, 0.02, -0.02)), rot=Euler((math.radians(35), 0, 0)), mat_idx=1)
    # Fork mounting stays (Silver)
    for side in [-1, 1]:
        add_box(bm_fd, Vector((0.006, 0.025, 0.060)), loc=Vector((side * (fork_spacing * 0.5 - 0.01), 0.0, -fork_length + 0.14)), mat_idx=2)

    bm_fd.to_mesh(fender_mesh)
    bm_fd.free()
    fender_mesh.shade_smooth()
    fender_obj.parent = steering_root

    # 3. Sculpted Aerodynamic Front Cowl, Tinted Visor & Multi-Reflector Headlamp
    cowl_obj, cowl_mesh = new_mesh_object("Glamour_Headlamp_Cowl", materials['Paint_Blue'])
    cowl_obj.data.materials.append(materials['Visor_Tinted'])   # idx 1: Tinted Polycarbonate Visor
    cowl_obj.data.materials.append(materials['Glass_Clear'])    # idx 2: Headlight Fluted Glass Lens
    cowl_obj.data.materials.append(materials['Headlight_Bulb']) # idx 3: Reflector & Halogen Bulb
    cowl_obj.data.materials.append(materials['Amber_Lens'])     # idx 4: Clear/Amber Indicators
    cowl_obj.data.materials.append(materials['Paint_GlossBlack'])# idx 5: Visor trim & inner cowl
    bm_cw = bmesh.new()

    # Sleek wedge-shaped cowl cheeks in Candy Techno Blue
    # Front center chin:
    add_box(bm_cw, Vector((0.18, 0.08, 0.12)), loc=Vector((0.0, -0.16, -0.10)), rot=Euler((math.radians(16), 0, 0)), mat_idx=0)
    # Left & Right swept aerodynamic cheek fairings
    for side in [-1, 1]:
        c_rot = Euler((math.radians(14), side * math.radians(-12), side * math.radians(6)))
        add_box(bm_cw, Vector((0.045, 0.16, 0.18)), loc=Vector((side * 0.10, -0.14, -0.03)), rot=c_rot, mat_idx=0)
        # Gloss black inner shroud liner
        add_box(bm_cw, Vector((0.025, 0.12, 0.14)), loc=Vector((side * 0.08, -0.11, -0.03)), rot=c_rot, mat_idx=5)

    # Multi-Reflector Trapezoidal Diamond Headlamp Clear Glass Lens
    # Distinct Glamour FI headlight shape: wider at top, tapering down to a wedge
    hl_loc = Vector((0.0, -0.185, -0.04))
    hl_rot = Euler((math.radians(15), 0, 0))
    add_box(bm_cw, Vector((0.15, 0.015, 0.13)), loc=hl_loc, rot=hl_rot, mat_idx=2)
    # Interior chrome parabolic reflector cup & bulb
    add_cylinder(bm_cw, radius=0.048, depth=0.035, loc=hl_loc + Vector((0.0, 0.02, 0.0)), rot=hl_rot, segments=16, cap=False, mat_idx=3)
    add_cylinder(bm_cw, radius=0.014, depth=0.020, loc=hl_loc + Vector((0.0, 0.03, 0.0)), rot=hl_rot, segments=10, cap=True, mat_idx=3)
    # Twin Pilot light jewels at top corners
    for p_side in [-0.055, 0.055]:
        add_cylinder(bm_cw, radius=0.008, depth=0.010, loc=hl_loc + Vector((p_side, 0.01, 0.045)), rot=hl_rot, segments=8, cap=True, mat_idx=3)

    # Dark Smoked Aerodynamic Visor (Angled smoothly back over the top)
    v_loc = Vector((0.0, -0.14, 0.10))
    v_rot = Euler((math.radians(34), 0, 0))
    add_box(bm_cw, Vector((0.19, 0.012, 0.14)), loc=v_loc, rot=v_rot, mat_idx=1)
    # Aerodynamic crest trim
    add_box(bm_cw, Vector((0.21, 0.025, 0.018)), loc=v_loc + Vector((0.0, 0.01, -0.06)), rot=v_rot, mat_idx=5)
    # 4 Chrome Visor Fixing Screws
    for vx, vz in [(-0.065, -0.03), (0.065, -0.03), (-0.050, 0.04), (0.050, 0.04)]:
        add_cylinder(bm_cw, radius=0.0035, depth=0.008, loc=v_loc + Vector((vx, -0.006, vz)), rot=v_rot, segments=8, cap=True, mat_idx=3)

    # Clear-Lens Arrowhead Turn Indicators on Rubber Stalks
    for side in [-1, 1]:
        ind_stalk_start = Vector((side * 0.11, -0.12, -0.04))
        ind_pod_loc = Vector((side * 0.17, -0.13, -0.04))
        # Flexible black rubber mounting stalk
        add_tube_between(bm_cw, ind_stalk_start, ind_pod_loc, radius=0.007, segments=8, mat_idx=5)
        # Arrowhead indicator lens with amber bulb
        add_box(bm_cw, Vector((0.045, 0.035, 0.035)), loc=ind_pod_loc, rot=hl_rot, mat_idx=2)
        add_cylinder(bm_cw, radius=0.010, depth=0.018, loc=ind_pod_loc, rot=hl_rot, segments=8, cap=True, mat_idx=4)

    bm_cw.to_mesh(cowl_mesh)
    bm_cw.free()
    cowl_mesh.shade_smooth()
    cowl_obj.parent = steering_root

    # 4. Handlebars, Controls, Master Cylinder & Mirrors
    hbar_obj, hbar_mesh = new_mesh_object("Glamour_Handlebar_Controls", materials['Alloy_Black'])
    hbar_obj.data.materials.append(materials['Rubber_Black']) # idx 1: Grips & Switch Blocks
    hbar_obj.data.materials.append(materials['Chrome'])       # idx 2: Levers & Mirror Stalks
    hbar_obj.data.materials.append(materials['Silver_Alu'])   # idx 3: Master Cylinder & Bar Ends
    bm_hb = bmesh.new()

    # Riser clamps
    add_cylinder(bm_hb, radius=0.016, depth=0.048, loc=Vector((-0.06, 0.0, 0.05)), segments=12, cap=True, mat_idx=0)
    add_cylinder(bm_hb, radius=0.016, depth=0.048, loc=Vector(( 0.06, 0.0, 0.05)), segments=12, cap=True, mat_idx=0)
    for c_bolt in [-0.06, 0.06]:
        add_cylinder(bm_hb, radius=0.004, depth=0.008, loc=Vector((c_bolt, 0.0, 0.075)), segments=8, cap=True, mat_idx=2)

    bar_pts = [
        Vector((-0.35, 0.08, 0.18)),
        Vector((-0.26, 0.06, 0.17)),
        Vector((-0.14, 0.02, 0.12)),
        Vector((-0.06, 0.00, 0.07)),
        Vector(( 0.06, 0.00, 0.07)),
        Vector(( 0.14, 0.02, 0.12)),
        Vector(( 0.26, 0.06, 0.17)),
        Vector(( 0.35, 0.08, 0.18))
    ]
    for p in range(len(bar_pts) - 1):
        add_tube_between(bm_hb, bar_pts[p], bar_pts[p+1], radius=0.011, segments=12, mat_idx=0)

    for side in [-1, 1]:
        tip = bar_pts[0] if side == -1 else bar_pts[-1]
        ctrl = bar_pts[1] if side == -1 else bar_pts[-2]
        # Grip rubber sleeve
        add_tube_between(bm_hb, tip, ctrl, radius=0.015, segments=14, mat_idx=1)
        # Bar end weight
        add_cylinder(bm_hb, radius=0.015, depth=0.025, loc=tip + Vector((side * 0.012, 0, 0)), rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=3)
        # Switchgear pod
        add_box(bm_hb, Vector((0.040, 0.048, 0.044)), loc=ctrl + Vector((side * 0.025, 0.0, 0.0)), mat_idx=1)
        # Clutch / Brake Lever
        add_tube_between(bm_hb, ctrl + Vector((side * 0.01, -0.02, 0.0)), ctrl + Vector((side * 0.11, -0.06, -0.01)), radius=0.006, segments=8, mat_idx=2)
        add_cylinder(bm_hb, radius=0.009, depth=0.018, loc=ctrl + Vector((side * 0.11, -0.06, -0.01)), segments=8, cap=True, mat_idx=2)

        # Rear View Mirrors
        m_stalk_base = ctrl + Vector((side * 0.02, -0.01, 0.03))
        m_head_loc   = m_stalk_base + Vector((side * 0.14, -0.08, 0.16))
        add_tube_between(bm_hb, m_stalk_base, m_head_loc, radius=0.006, segments=8, mat_idx=2)
        add_box(bm_hb, Vector((0.11, 0.025, 0.07)), loc=m_head_loc, rot=Euler((math.radians(22), side * math.radians(-15), 0)), mat_idx=1)
        add_box(bm_hb, Vector((0.095, 0.005, 0.055)), loc=m_head_loc + Vector((0, 0.013, 0)), rot=Euler((math.radians(22), side * math.radians(-15), 0)), mat_idx=2)

    # Front Disc Brake Master Cylinder & Fluid Reservoir (Right Handbar)
    add_box(bm_hb, Vector((0.045, 0.048, 0.042)), loc=bar_pts[-2] + Vector((0.02, -0.02, 0.03)), mat_idx=3)
    add_cylinder(bm_hb, radius=0.008, depth=0.006, loc=bar_pts[-2] + Vector((0.02, -0.02, 0.052)), segments=10, cap=True, mat_idx=3)

    bm_hb.to_mesh(hbar_mesh)
    bm_hb.free()
    hbar_mesh.shade_smooth()
    hbar_obj.parent = steering_root

    # 5. Digital-Analog Instrument Cluster Console
    meter_obj, meter_mesh = new_mesh_object("Glamour_Instrument_Cluster", materials['Paint_GlossBlack'])
    meter_obj.data.materials.append(materials['Silver_Alu']) # idx 1: Dial rings
    meter_obj.data.materials.append(materials['Glass_Clear'])# idx 2: Glass Cover
    meter_obj.data.materials.append(materials['Amber_Lens']) # idx 3: LCD Backlight & Telltales
    bm_mt = bmesh.new()

    meter_loc = Vector((0.0, -0.06, 0.10))
    meter_rot = Euler((math.radians(35), 0, 0))
    add_box(bm_mt, Vector((0.18, 0.11, 0.055)), loc=meter_loc, rot=meter_rot, mat_idx=0)
    # Analog Speedometer Dial
    add_cylinder(bm_mt, radius=0.038, depth=0.010, loc=meter_loc + Vector((-0.038, -0.005, 0.028)), rot=meter_rot, segments=20, cap=True, mat_idx=1)
    add_cylinder(bm_mt, radius=0.034, depth=0.004, loc=meter_loc + Vector((-0.038, -0.005, 0.034)), rot=meter_rot, segments=20, cap=True, mat_idx=0)
    # Digital LCD Window (Fuel gauge, Odo, FI Indicator)
    add_box(bm_mt, Vector((0.052, 0.038, 0.006)), loc=meter_loc + Vector((0.042, -0.005, 0.030)), rot=meter_rot, mat_idx=3)
    # Protective Clear Acrylic Cover
    add_box(bm_mt, Vector((0.165, 0.095, 0.006)), loc=meter_loc + Vector((0.0, -0.005, 0.036)), rot=meter_rot, mat_idx=2)

    bm_mt.to_mesh(meter_mesh)
    bm_mt.free()
    meter_mesh.shade_smooth()
    meter_obj.parent = steering_root

    # =============================================================
    # 10. FOOT CONTROLS, UNDER-ENGINE BELLY COWL & STANDS
    # =============================================================
    stands_obj, stands_mesh = new_mesh_object("Glamour_Footpegs_Stands", materials['Paint_GlossBlack'])
    stands_obj.data.materials.append(materials['Rubber_Black']) # idx 1: Rubber Pads
    stands_obj.data.materials.append(materials['Silver_Alu'])   # idx 2: Pillion brackets & brake pedal
    stands_obj.data.materials.append(materials['Paint_Blue'])   # idx 3: Under-engine belly cowl
    bm_stnd = bmesh.new()

    # Underbelly Engine Guard / Belly Pan (Candy Blue + Gloss Black accents)
    add_box(bm_stnd, Vector((0.18, 0.26, 0.08)), loc=Vector((0.0, -0.14, 0.26)), rot=Euler((math.radians(15), 0, 0)), mat_idx=3)
    add_box(bm_stnd, Vector((0.14, 0.06, 0.02)), loc=Vector((0.0, -0.18, 0.29)), rot=Euler((math.radians(15), 0, 0)), mat_idx=0)

    # Footpeg cross-member bar
    add_cylinder(bm_stnd, radius=0.013, depth=0.48, loc=Vector((0.0, -0.06, 0.22)), rot=Euler((0, math.pi/2, 0)), segments=14, cap=True, mat_idx=0)
    for side in [-1, 1]:
        add_cylinder(bm_stnd, radius=0.022, depth=0.10, loc=Vector((side * 0.23, -0.06, 0.22)), rot=Euler((0, math.pi/2, 0)), segments=16, cap=True, mat_idx=1)
        add_box(bm_stnd, Vector((0.020, 0.065, 0.12)), loc=Vector((side * 0.15, 0.32, 0.38)), rot=Euler((math.radians(-25), 0, 0)), mat_idx=2)
        add_cylinder(bm_stnd, radius=0.016, depth=0.085, loc=Vector((side * 0.17, 0.36, 0.33)), rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=1)

    # Rear brake pedal & linkage
    add_tube_between(bm_stnd, Vector((0.13, -0.04, 0.22)), Vector((0.15, -0.16, 0.20)), radius=0.007, segments=8, mat_idx=2)
    add_box(bm_stnd, Vector((0.035, 0.045, 0.015)), loc=Vector((0.16, -0.16, 0.20)), mat_idx=2)
    add_tube_between(bm_stnd, Vector((0.13, -0.04, 0.22)), Vector((-0.06, 0.60, 0.32)), radius=0.004, segments=6, mat_idx=2)

    # Center stand & kickstand
    add_tube_between(bm_stnd, Vector((-0.09, 0.10, 0.27)), Vector((-0.13, 0.10, 0.0)), radius=0.011, segments=10, mat_idx=0)
    add_tube_between(bm_stnd, Vector(( 0.09, 0.10, 0.27)), Vector(( 0.13, 0.10, 0.0)), radius=0.011, segments=10, mat_idx=0)
    add_tube_between(bm_stnd, Vector((-0.13, 0.10, 0.0)),  Vector(( 0.13, 0.10, 0.0)), radius=0.011, segments=10, mat_idx=0)
    add_tube_between(bm_stnd, Vector((-0.10, -0.02, 0.27)), Vector((-0.24, 0.04, 0.0)), radius=0.011, segments=10, mat_idx=0)
    add_box(bm_stnd, Vector((0.045, 0.055, 0.010)), loc=Vector((-0.24, 0.04, 0.005)), mat_idx=0)

    bm_stnd.to_mesh(stands_mesh)
    bm_stnd.free()
    stands_mesh.shade_smooth()
    stands_obj.parent = root

    # =============================================================
    # 11. TIMELINE ANIMATION: ASSEMBLED (FR 1) -> EXPLODED (FR 60)
    # Matching Reference Pack Exploded View Layout Exactly
    # =============================================================
    print("Setting up Exploded-View Timeline Keyframes (Frame 1 -> Frame 60)...")
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 60

    exploded_deltas = {
        "Glamour_Fuel_Tank":          Vector(( 0.00, -0.10,  0.45)),
        "Glamour_Seat_Tail":          Vector(( 0.00,  0.42,  0.38)),
        "Glamour_Engine_125cc":       Vector(( 0.00, -0.14, -0.35)),
        "Glamour_Exhaust_System":     Vector(( 0.32,  0.15, -0.24)),
        "Glamour_Side_Panels":        Vector(( 0.00,  0.18,  0.14)),
        "Glamour_Rear_Shocks":        Vector(( 0.22,  0.16,  0.18)),
        "Glamour_Front_Wheel":        Vector(( 0.00, -0.55, -0.22)),
        "Glamour_Rear_Wheel":         Vector(( 0.00,  0.64,  0.00)),
        "Glamour_Front_Forks":        Vector(( 0.00, -0.28, -0.06)),
        "Glamour_Front_Fender":       Vector(( 0.00, -0.42, -0.12)),
        "Glamour_Headlamp_Cowl":      Vector(( 0.00, -0.35,  0.26)),
        "Glamour_Handlebar_Controls": Vector(( 0.00, -0.06,  0.30)),
        "Glamour_Instrument_Cluster": Vector(( 0.00, -0.12,  0.36)),
        "Glamour_Footpegs_Stands":    Vector(( 0.00,  0.00, -0.24)),
        "Glamour_Swingarm_Drive":     Vector(( 0.00,  0.26, -0.14)),
        "Glamour_Frame_Chassis":      Vector(( 0.00,  0.00,  0.00)),
    }

    for name, delta in exploded_deltas.items():
        obj = bpy.data.objects.get(name)
        if not obj:
            continue
        scene.frame_set(1)
        base_loc = Vector(obj.location)
        obj.location = base_loc
        obj.keyframe_insert(data_path="location", frame=1)

        scene.frame_set(60)
        obj.location = base_loc + delta
        obj.keyframe_insert(data_path="location", frame=60)

    scene.frame_set(1)

    # =============================================================
    # 12. CAMERA & STUDIO LIGHTING SETUP
    # =============================================================
    cam = bpy.data.objects.get("Glamour_Cam")
    if not cam:
        cam_data = bpy.data.cameras.new("Glamour_Cam")
        cam = bpy.data.objects.new("Glamour_Cam", cam_data)
        bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cam.location = Vector((2.70, -2.50, 1.65))
    cam.rotation_euler = Euler((math.radians(64), 0, math.radians(48)), 'XYZ')

    # Studio Sun Light
    sun = bpy.data.objects.get("Sun")
    if not sun:
        sun_data = bpy.data.lights.new(name="Sun", type='SUN')
        sun = bpy.data.objects.new("Sun", sun_data)
        bpy.context.scene.collection.objects.link(sun)
    sun.data.energy = 4.0
    sun.location = Vector((2.5, -3.0, 4.0))

    # Summary
    total_tris = 0
    total_mesh_objs = 0
    print("-----------------------------------------------------------------")
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and "Glamour_" in obj.name:
            tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
            total_tris += tris
            total_mesh_objs += 1
            print(f"  - {obj.name:<27}: {tris:>6} triangles")

    print("-----------------------------------------------------------------")
    print(f"Total Modular Mesh Objects: {total_mesh_objs}")
    print(f"Total Triangles            : {total_tris}")
    print("=================================================================")
    print("2017 HERO GLAMOUR FI BLUEPRINT ASSET GENERATED SUCCESSFULLY!")
    print("=================================================================")
    return total_tris

def export_hero_glamour_assets():
    """Save master .blend and export game-ready .glb with animations."""
    downloads_dir = "/Users/rahulpannati/Downloads/Hero_Glamour_FI_2017_Game_Asset/03_Models"
    project_dir = "/Users/rahulpannati/Downloads/AI Agents Practice/ManaOoru/assets/models/vehicles/hero_glamour_fi_2017"

    os.makedirs(downloads_dir, exist_ok=True)
    os.makedirs(project_dir, exist_ok=True)

    blend_dl = os.path.join(downloads_dir, "hero_glamour_fi_2017.blend")
    blend_proj = os.path.join(project_dir, "hero_glamour_fi_2017.blend")
    glb_dl = os.path.join(downloads_dir, "hero_glamour_fi_2017.glb")
    glb_proj = os.path.join(project_dir, "hero_glamour_fi_2017.glb")

    # Reset frame to 1 before saving/exporting
    bpy.context.scene.frame_set(1)

    # Save .blend
    bpy.ops.wm.save_as_mainfile(filepath=blend_proj)
    shutil.copyfile(blend_proj, blend_dl)
    print(f"Saved master .blend to:\n  - {blend_proj}\n  - {blend_dl}")

    # Export .glb
    bpy.ops.export_scene.gltf(
        filepath=glb_proj,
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
    shutil.copyfile(glb_proj, glb_dl)
    size_kb = os.path.getsize(glb_proj) / 1024.0
    print(f"Exported game-ready .glb ({size_kb:.1f} KB) to:\n  - {glb_proj}\n  - {glb_dl}")
    return size_kb

if __name__ == "__main__":
    build_hero_glamour_fi_2017()
    export_hero_glamour_assets()
