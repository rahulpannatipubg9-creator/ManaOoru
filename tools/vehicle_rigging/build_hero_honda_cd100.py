"""
Hero Honda CD100 (1998) - High-Fidelity Exploded-View Game Ready 3D Asset
Author: Antigravity (Advanced Agentic Coding)
Reference: 1998 Hero Honda CD100 Technical Exploded-View Reference Sheet

Specifications:
- Wheelbase: 1.235 m
- Front Axle: (0.0, -0.6175, 0.320)
- Rear Axle:  (0.0,  0.6175, 0.320)
- Rake Angle: 24.0 degrees
- Engine: 97.2 cc 4-Stroke Horizontal Sloper Single-Cylinder (Air-Cooled)
- Wheels: 18-inch Chrome Wire Spoked Wheels with Aluminum Drum Brakes
- Materials: PBR Principled BSDF (Deep Maroon Metallic, Polished Chrome, Cast Aluminum, Gloss Black Enamel, Textured Rubber)
- Modular Hierarchy: 17 separate game-ready mesh objects under 'Root_CD100'
- Timeline Animation: Frame 1 = Fully Assembled, Frame 60 = Technical Exploded View
- Low-poly Target: <= 12,000 tris, <= 300 KB GLB
"""

import bpy
import bmesh
import math
from mathutils import Vector, Matrix, Euler, Quaternion

def clear_existing_cd100():
    """Remove existing CD100 objects and materials cleanly."""
    for obj in list(bpy.data.objects):
        if "CD_" in obj.name or "Root_CD100" in obj.name:
            bpy.data.objects.remove(obj, do_unlink=True)
    
    for mesh in list(bpy.data.meshes):
        if "CD_" in mesh.name:
            bpy.data.meshes.remove(mesh, do_unlink=True)

def create_pbr_materials():
    """Create authentic 1998 Hero Honda CD100 PBR materials using Blender 5.2 Principled BSDF."""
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

    # 1. Paint_Maroon (Candy Burgundy / Deep Maroon Metallic)
    m, b = get_or_create("CD100_Paint_Maroon")
    b.inputs['Base Color'].default_value = (0.28, 0.02, 0.04, 1.0)
    b.inputs['Metallic'].default_value = 0.85
    b.inputs['Roughness'].default_value = 0.22
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = 1.0
        b.inputs['Coat Roughness'].default_value = 0.05
    mats['Paint_Maroon'] = m

    # 2. Paint_GoldDecal (Vintage CD100 Gold Graphics)
    m, b = get_or_create("CD100_Paint_GoldDecal")
    b.inputs['Base Color'].default_value = (0.86, 0.68, 0.16, 1.0)
    b.inputs['Metallic'].default_value = 0.90
    b.inputs['Roughness'].default_value = 0.28
    mats['Paint_GoldDecal'] = m

    # 3. Paint_WhiteDecal (Vintage Pinstripes)
    m, b = get_or_create("CD100_Paint_WhiteDecal")
    b.inputs['Base Color'].default_value = (0.92, 0.92, 0.90, 1.0)
    b.inputs['Roughness'].default_value = 0.35
    mats['Paint_WhiteDecal'] = m

    # 4. Chrome (Fenders, Rims, Spokes, Exhaust, Shocks, Luggage Rack)
    m, b = get_or_create("CD100_Chrome")
    b.inputs['Base Color'].default_value = (0.95, 0.95, 0.95, 1.0)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.04
    mats['Chrome'] = m

    # 5. Engine_Alu (Cast Bead-Blasted Aluminum Engine & Drum Hubs)
    m, b = get_or_create("CD100_Engine_Alu")
    b.inputs['Base Color'].default_value = (0.75, 0.77, 0.78, 1.0)
    b.inputs['Metallic'].default_value = 0.82
    b.inputs['Roughness'].default_value = 0.32
    mats['Engine_Alu'] = m

    # 6. Chassis_Black (Gloss Black Powder-Coated Steel Frame & Swingarm)
    m, b = get_or_create("CD100_Chassis_Black")
    b.inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1.0)
    b.inputs['Metallic'].default_value = 0.10
    b.inputs['Roughness'].default_value = 0.25
    mats['Chassis_Black'] = m

    # 7. Rubber_Black (Tires, Footpeg Covers, Gaiters)
    m, b = get_or_create("CD100_Rubber_Black")
    b.inputs['Base Color'].default_value = (0.03, 0.03, 0.03, 1.0)
    b.inputs['Roughness'].default_value = 0.75
    mats['Rubber_Black'] = m

    # 8. Seat_Vinyl (Black Grained Commuter Vinyl)
    m, b = get_or_create("CD100_Seat_Vinyl")
    b.inputs['Base Color'].default_value = (0.04, 0.04, 0.04, 1.0)
    b.inputs['Roughness'].default_value = 0.55
    mats['Seat_Vinyl'] = m

    # 9. Red_Lens (Taillight)
    m, b = get_or_create("CD100_Red_Lens")
    b.inputs['Base Color'].default_value = (0.85, 0.02, 0.02, 1.0)
    b.inputs['Roughness'].default_value = 0.12
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 0.65
    b.inputs['Emission Color'].default_value = (0.4, 0.01, 0.01, 1.0)
    b.inputs['Emission Strength'].default_value = 1.0
    mats['Red_Lens'] = m

    # 10. Amber_Lens (Turn Signal Indicators)
    m, b = get_or_create("CD100_Amber_Lens")
    b.inputs['Base Color'].default_value = (0.92, 0.45, 0.02, 1.0)
    b.inputs['Roughness'].default_value = 0.15
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 0.55
    b.inputs['Emission Color'].default_value = (0.4, 0.18, 0.01, 1.0)
    b.inputs['Emission Strength'].default_value = 1.0
    mats['Amber_Lens'] = m

    # 11. Glass_Clear (Headlamp Lens)
    m, b = get_or_create("CD100_Glass_Clear")
    b.inputs['Base Color'].default_value = (0.95, 0.95, 0.95, 1.0)
    b.inputs['Roughness'].default_value = 0.08
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 0.90
    mats['Glass_Clear'] = m

    # 12. Headlight_Bulb (Halogen Reflector)
    m, b = get_or_create("CD100_Headlight_Bulb")
    b.inputs['Base Color'].default_value = (1.0, 0.96, 0.85, 1.0)
    b.inputs['Roughness'].default_value = 0.15
    b.inputs['Emission Color'].default_value = (1.0, 0.95, 0.8, 1.0)
    b.inputs['Emission Strength'].default_value = 1.5
    mats['Headlight_Bulb'] = m

    # 13. Mirror_Glass
    m, b = get_or_create("CD100_Mirror_Glass")
    b.inputs['Base Color'].default_value = (1.0, 1.0, 1.0, 1.0)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = 0.0
    mats['Mirror_Glass'] = m

    return mats

# =====================================================================
# GEOMETRY GENERATION HELPERS WITH MATERIAL INDEXING
# =====================================================================

def new_mesh_object(name, primary_material):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(primary_material)
    bpy.context.scene.collection.objects.link(obj)
    return obj, mesh

def add_box(bm, size, loc=Vector((0,0,0)), rot=None, mat_idx=0):
    m = Matrix.Translation(loc)
    if rot:
        m = m @ rot.to_matrix().to_4x4()
    
    start_face = len(bm.faces)
    bmesh.ops.create_cube(bm, size=1.0, matrix=m @ Matrix.Diagonal(Vector((size[0], size[1], size[2], 1.0))))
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

def add_hollow_tire(bm, r_outer, r_rim, width, segments=32, mat_idx=0):
    w_half = width * 0.5
    profile = [
        (-w_half * 0.50, r_rim),
        (-w_half * 0.88, r_rim + (r_outer - r_rim) * 0.35),
        (-w_half * 0.98, r_rim + (r_outer - r_rim) * 0.70),
        (-w_half * 0.60, r_outer),
        ( 0.0,          r_outer + 0.005),
        ( w_half * 0.60, r_outer),
        ( w_half * 0.98, r_rim + (r_outer - r_rim) * 0.70),
        ( w_half * 0.88, r_rim + (r_outer - r_rim) * 0.35),
        ( w_half * 0.50, r_rim)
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

def add_rim_hoop(bm, rim_r, rim_w, segments=32, mat_idx=0):
    profile = [
        (-rim_w * 0.50, rim_r + 0.007),
        (-rim_w * 0.40, rim_r - 0.012),
        ( rim_w * 0.40, rim_r - 0.012),
        ( rim_w * 0.50, rim_r + 0.007)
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

def add_stamped_mudguard(bm, radius, width, theta_start, theta_end, loc=Vector((0,0,0)), rot=None, segments=24, mat_idx=0):
    """
    Creates an authentic pressed steel motorcycle mudguard with a curved crowned cross-section
    and rolled lips along the edges so it catches light realistically.
    """
    m = Matrix.Translation(loc)
    if rot:
        m = m @ rot.to_matrix().to_4x4()

    w_half = width * 0.5
    # Crowned profile offsets: (x_offset, delta_radius)
    profile = [
        (-w_half,        -0.012),
        (-w_half * 0.55,  0.002),
        ( 0.0,            0.006),
        ( w_half * 0.55,  0.002),
        ( w_half,        -0.012)
    ]

    rings = []
    for i in range(segments + 1):
        t = i / segments
        theta = theta_start + t * (theta_end - theta_start)
        cos_t = math.cos(theta)
        sin_t = math.sin(theta)

        ring = []
        for px, dr in profile:
            curr_r = radius + dr
            # Arc in Y-Z plane: Y = R * cos(theta), Z = R * sin(theta)
            p_local = Vector((px, curr_r * cos_t, curr_r * sin_t))
            ring.append(bm.verts.new(m @ p_local))
        rings.append(ring)

    start_face = len(bm.faces)
    for i in range(segments):
        r1 = rings[i]
        r2 = rings[i+1]
        for p in range(len(profile) - 1):
            # Normal facing outwards: counter-clockwise order
            f = bm.faces.new([r1[p], r2[p], r2[p+1], r1[p+1]])
            f.material_index = mat_idx

# =====================================================================
# MASTER BUILDER
# =====================================================================

def build_hero_honda_cd100():
    print("=================================================================")
    print("BUILDING 1998 HERO HONDA CD100 (EXPLODED VIEW ASSET)...")
    print("=================================================================")

    clear_existing_cd100()
    materials = create_pbr_materials()

    # Base Root Empty
    root = bpy.data.objects.new("Root_CD100", None)
    root.empty_display_type = 'ARROWS'
    root.empty_display_size = 0.5
    bpy.context.scene.collection.objects.link(root)

    # Metric Reference Specs
    # Wheelbase = 1.235m
    f_axle = Vector((0.0, -0.6175, 0.320))
    r_axle = Vector((0.0,  0.6175, 0.320))
    rake_deg = 24.0
    rake_rad = math.radians(rake_deg)
    headstock_loc = Vector((0.0, -0.360, 0.900))

    # =============================================================
    # 1. 18-INCH CHROME SPOKED WHEELS & ALUMINUM DRUM BRAKES
    # =============================================================
    def create_spoked_wheel(name, axle_pos, is_rear=False):
        obj, mesh = new_mesh_object(name, materials['Rubber_Black'])
        obj.data.materials.append(materials['Chrome'])      # idx 1: Rim & Spokes
        obj.data.materials.append(materials['Engine_Alu'])  # idx 2: Drum Hub
        bm = bmesh.new()

        tire_r = 0.320
        tire_w = 0.076 if not is_rear else 0.084
        rim_r  = 0.229
        rim_w  = tire_w * 0.65

        # Hollow Rubber Tire (mat 0)
        add_hollow_tire(bm, r_outer=tire_r, r_rim=rim_r, width=tire_w, segments=32, mat_idx=0)

        # Chrome Rolled Rim Hoop (mat 1)
        add_rim_hoop(bm, rim_r=rim_r, rim_w=rim_w, segments=30, mat_idx=1)

        # Cast Aluminum Drum Hub (mat 2)
        rot_x = Euler((0, math.pi / 2, 0))
        hub_r = 0.078
        hub_w = 0.088
        add_cylinder(bm, radius=hub_r, depth=hub_w, loc=Vector((0, 0, 0)), rot=rot_x, segments=24, cap=True, mat_idx=2)
        # Cooling ribs on drum
        for r_off in [-0.026, 0.0, 0.026]:
            add_cylinder(bm, radius=hub_r + 0.006, depth=0.005, loc=Vector((r_off, 0, 0)), rot=rot_x, segments=24, cap=False, mat_idx=2)
        # Brake backing plate & actuating cam arm
        arm_side = 1 if not is_rear else -1
        add_cylinder(bm, radius=hub_r * 0.88, depth=0.016, loc=Vector((arm_side * 0.050, 0, 0)), rot=rot_x, segments=20, cap=True, mat_idx=2)
        add_box(bm, Vector((0.012, 0.080, 0.020)), loc=Vector((arm_side * 0.060, 0.040, 0.030)), rot=Euler((math.radians(30), 0, 0)), mat_idx=1)

        # 24 Chrome Wire Spokes (Cross-Laced Tangential Pattern, mat 1)
        spoke_count = 24
        for s in range(spoke_count):
            angle = s * (2 * math.pi / spoke_count)
            flange_x = -0.035 if (s % 2 == 0) else 0.035
            hub_p = Vector((flange_x, hub_r * math.cos(angle), hub_r * math.sin(angle)))
            lead_angle = angle + (0.42 if (s % 4 < 2) else -0.42)
            rim_x = -0.008 if (flange_x < 0) else 0.008
            rim_p = Vector((rim_x, rim_r * math.cos(lead_angle), rim_r * math.sin(lead_angle)))
            add_tube_between(bm, hub_p, rim_p, radius=0.0016, segments=6, mat_idx=1)

        bm.to_mesh(mesh)
        bm.free()
        mesh.shade_smooth()
        obj.location = axle_pos
        obj.parent = root
        return obj

    front_wheel = create_spoked_wheel("CD_Front_Wheel", f_axle, is_rear=False)
    rear_wheel  = create_spoked_wheel("CD_Rear_Wheel",  r_axle, is_rear=True)

    # =============================================================
    # 2. FRAME & CHASSIS (Single-Cradle Steel Backbone)
    # =============================================================
    frame_obj, frame_mesh = new_mesh_object("CD_Frame_Chassis", materials['Chassis_Black'])
    bm_fr = bmesh.new()

    # Steering Headstock Tube
    add_cylinder(bm_fr, radius=0.034, depth=0.22, loc=headstock_loc, rot=Euler((-rake_rad, 0, 0)), segments=18, cap=True, mat_idx=0)

    # Main Backbone Spine Tube (from headstock to center seat pillar)
    add_tube_between(bm_fr, headstock_loc + Vector((0.0, 0.02, -0.04)), Vector((0.0, 0.10, 0.62)), radius=0.036, segments=16, mat_idx=0)

    # Front Down-Tube (from headstock curving down in front of horizontal cylinder)
    add_tube_between(bm_fr, headstock_loc + Vector((0.0, 0.0, -0.08)), Vector((0.0, -0.26, 0.36)), radius=0.026, segments=14, mat_idx=0)

    # Lower Engine Cradle Tubes (Twin tubes supporting engine crankcase)
    for side in [-1, 1]:
        c_x = side * 0.095
        # Front cradle split
        add_tube_between(bm_fr, Vector((0.0, -0.26, 0.36)), Vector((c_x, -0.22, 0.28)), radius=0.018, segments=12, mat_idx=0)
        # Bottom rail
        add_tube_between(bm_fr, Vector((c_x, -0.22, 0.28)), Vector((c_x, 0.12, 0.28)), radius=0.018, segments=12, mat_idx=0)
        # Upright to swingarm pivot
        add_tube_between(bm_fr, Vector((c_x, 0.12, 0.28)), Vector((c_x, 0.12, 0.40)), radius=0.018, segments=12, mat_idx=0)
        # Diagonal support strut up to rear shock mount
        add_tube_between(bm_fr, Vector((c_x, 0.12, 0.40)), Vector((side * 0.105, 0.44, 0.68)), radius=0.016, segments=12, mat_idx=0)
        # Rear subframe seat rail
        add_tube_between(bm_fr, Vector((side * 0.10, 0.08, 0.72)), Vector((side * 0.10, 0.68, 0.70)), radius=0.018, segments=12, mat_idx=0)

    # Center Vertical Pillar Tube behind engine
    add_tube_between(bm_fr, Vector((0.0, 0.10, 0.62)), Vector((0.0, 0.12, 0.40)), radius=0.028, segments=14, mat_idx=0)

    # Swingarm Pivot Cross-Tube
    add_cylinder(bm_fr, radius=0.024, depth=0.24, loc=Vector((0.0, 0.12, 0.40)), rot=Euler((0, math.pi/2, 0)), segments=14, cap=True, mat_idx=0)

    # Rear Subframe Arch Loop at rear of seat
    add_tube_between(bm_fr, Vector((-0.10, 0.68, 0.70)), Vector((0.10, 0.68, 0.70)), radius=0.016, segments=12, mat_idx=0)

    bm_fr.to_mesh(frame_mesh)
    bm_fr.free()
    frame_mesh.shade_smooth()
    frame_obj.parent = root

    # =============================================================
    # 3. 97.2 cc HORIZONTAL SLOPER 4-STROKE ENGINE
    # =============================================================
    engine_obj, engine_mesh = new_mesh_object("CD_Engine_97cc", materials['Engine_Alu'])
    engine_obj.data.materials.append(materials['Chrome'])        # idx 1: Kickstarter & fasteners
    engine_obj.data.materials.append(materials['Chassis_Black']) # idx 2: Intake manifold & rubber
    bm_en = bmesh.new()

    # 1. Crankcase Body
    crank_loc = Vector((0.0, -0.04, 0.38))
    add_box(bm_en, Vector((0.21, 0.26, 0.19)), loc=crank_loc, mat_idx=0)

    # Left Generator / Magneto Round Cover (with embossed stripe)
    rot_x = Euler((0, math.pi / 2, 0))
    add_cylinder(bm_en, radius=0.098, depth=0.045, loc=crank_loc + Vector((-0.125, 0.01, 0.0)), rot=rot_x, segments=24, cap=True, mat_idx=0)
    add_box(bm_en, Vector((0.012, 0.14, 0.025)), loc=crank_loc + Vector((-0.150, 0.01, 0.0)), mat_idx=1) # "HONDA" badge band

    # Right Clutch Cover (rounded forward bell shape)
    add_cylinder(bm_en, radius=0.094, depth=0.045, loc=crank_loc + Vector((0.125, 0.02, 0.0)), rot=rot_x, segments=24, cap=True, mat_idx=0)
    add_cylinder(bm_en, radius=0.022, depth=0.015, loc=crank_loc + Vector((0.150, 0.06, 0.06)), rot=rot_x, segments=14, cap=True, mat_idx=1) # Oil filler cap

    # 2. Forward-Slanting Horizontal Cylinder (Sloper @ 14 deg tilt)
    slope_angle = math.radians(14.0)
    slope_rot = Euler((slope_angle, 0, 0))

    cyl_start = crank_loc + Vector((0.0, -0.13, 0.01))
    cyl_end   = crank_loc + Vector((0.0, -0.28, 0.05))
    add_cylinder(bm_en, radius=0.058, depth=0.16, loc=(cyl_start + cyl_end) * 0.5, rot=slope_rot, segments=18, cap=True, mat_idx=0)

    # 7 Rectangular Horizontal Cooling Fins
    for f_idx in range(7):
        t = f_idx / 6.0
        fin_loc = cyl_start + (cyl_end - cyl_start) * t
        add_box(bm_en, Vector((0.155, 0.008, 0.140)), loc=fin_loc, rot=slope_rot, mat_idx=0)

    # Cylinder Head & Rocker Tappet Cover
    head_loc = crank_loc + Vector((0.0, -0.34, 0.065))
    add_cylinder(bm_en, radius=0.064, depth=0.065, loc=head_loc, rot=slope_rot, segments=20, cap=True, mat_idx=0)
    # Tappet inspection caps (intake & exhaust)
    add_cylinder(bm_en, radius=0.024, depth=0.018, loc=head_loc + Vector((0.0, 0.02, 0.045)), rot=Euler((math.radians(45), 0, 0)), segments=12, cap=True, mat_idx=1)
    add_cylinder(bm_en, radius=0.024, depth=0.018, loc=head_loc + Vector((0.0, -0.02, -0.045)), rot=Euler((math.radians(-45), 0, 0)), segments=12, cap=True, mat_idx=1)
    # Angled Spark Plug & Cap
    add_cylinder(bm_en, radius=0.010, depth=0.055, loc=head_loc + Vector((0.05, 0.0, 0.04)), rot=Euler((0, math.radians(40), 0)), segments=10, cap=True, mat_idx=2)

    # 3. Keihin Carburetor & Curved Intake Manifold
    carb_loc = Vector((0.0, -0.11, 0.53))
    # Intake pipe from cylinder head back up to carb
    add_tube_between(bm_en, head_loc + Vector((0.0, 0.04, 0.03)), carb_loc + Vector((0.0, -0.05, 0.0)), radius=0.016, segments=12, mat_idx=0)
    # Carburetor body & round float bowl
    add_box(bm_en, Vector((0.062, 0.062, 0.075)), loc=carb_loc, mat_idx=0)
    add_cylinder(bm_en, radius=0.028, depth=0.038, loc=carb_loc + Vector((0.0, 0.0, -0.045)), segments=16, cap=True, mat_idx=0)
    # Throttle slide tower
    add_cylinder(bm_en, radius=0.016, depth=0.055, loc=carb_loc + Vector((0.0, 0.0, 0.045)), segments=12, cap=True, mat_idx=0)
    # Airbox intake rubber boot extending backward
    add_tube_between(bm_en, carb_loc + Vector((0.0, 0.03, 0.0)), Vector((0.0, 0.09, 0.53)), radius=0.024, segments=12, mat_idx=2)

    # 4. Chrome Kickstarter Lever (Right Side)
    kick_pivot = crank_loc + Vector((0.145, 0.05, -0.03))
    add_cylinder(bm_en, radius=0.016, depth=0.035, loc=kick_pivot, rot=rot_x, segments=14, cap=True, mat_idx=1)
    add_tube_between(bm_en, kick_pivot + Vector((0.015, 0.0, 0.0)), kick_pivot + Vector((0.045, 0.09, 0.17)), radius=0.009, segments=10, mat_idx=1)
    add_cylinder(bm_en, radius=0.012, depth=0.068, loc=kick_pivot + Vector((0.078, 0.09, 0.17)), rot=rot_x, segments=12, cap=True, mat_idx=2) # Rubber foot pad

    # 5. Dual-Ended Gear Shift Pedal (Left Side)
    shift_pivot = crank_loc + Vector((-0.140, -0.02, -0.04))
    add_cylinder(bm_en, radius=0.014, depth=0.035, loc=shift_pivot, rot=rot_x, segments=12, cap=True, mat_idx=1)
    add_tube_between(bm_en, shift_pivot, shift_pivot + Vector((-0.02, -0.08, -0.01)), radius=0.007, segments=8, mat_idx=1)
    add_cylinder(bm_en, radius=0.011, depth=0.050, loc=shift_pivot + Vector((-0.045, -0.08, -0.01)), rot=rot_x, segments=10, cap=True, mat_idx=2)
    add_tube_between(bm_en, shift_pivot, shift_pivot + Vector((-0.02, 0.08, -0.01)), radius=0.007, segments=8, mat_idx=1)
    add_cylinder(bm_en, radius=0.011, depth=0.050, loc=shift_pivot + Vector((-0.045, 0.08, -0.01)), rot=rot_x, segments=10, cap=True, mat_idx=2)

    bm_en.to_mesh(engine_mesh)
    bm_en.free()
    engine_mesh.shade_smooth()
    engine_obj.parent = root

    # =============================================================
    # 4. CHROME EXHAUST SYSTEM (Header & Pea-Shooter Silencer)
    # =============================================================
    exhaust_obj, exhaust_mesh = new_mesh_object("CD_Exhaust_System", materials['Chrome'])
    bm_ex = bmesh.new()

    # Exhaust header flange bolting to cylinder head bottom
    ex_flange = head_loc + Vector((0.04, -0.03, -0.04))
    add_tube_between(bm_ex, ex_flange, Vector((0.13, -0.16, 0.24)), radius=0.017, segments=14, mat_idx=0)
    add_tube_between(bm_ex, Vector((0.13, -0.16, 0.24)), Vector((0.15, 0.20, 0.24)), radius=0.019, segments=14, mat_idx=0)

    # Classic CD100 Cylindrical Pea-Shooter Silencer
    muffler_start = Vector((0.15, 0.20, 0.24))
    muffler_end   = Vector((0.17, 0.88, 0.29))
    add_tube_between(bm_ex, muffler_start, muffler_end, radius=0.042, segments=20, mat_idx=0)
    # Pea-shooter narrow tip outlet at rear
    add_tube_between(bm_ex, muffler_end, muffler_end + Vector((0.0, 0.06, 0.006)), radius=0.018, segments=14, mat_idx=0)
    # Chrome stamped heat shield on front of silencer
    add_box(bm_ex, Vector((0.010, 0.28, 0.090)), loc=Vector((0.185, 0.35, 0.26)), rot=Euler((math.radians(5), 0, 0)), mat_idx=0)

    bm_ex.to_mesh(exhaust_mesh)
    bm_ex.free()
    exhaust_mesh.shade_smooth()
    exhaust_obj.parent = root

    # =============================================================
    # 5. FUEL TANK & VINTAGE DECALS (Candy Maroon + Gold Striping)
    # =============================================================
    tank_obj, tank_mesh = new_mesh_object("CD_Fuel_Tank", materials['Paint_Maroon'])
    tank_obj.data.materials.append(materials['Paint_GoldDecal'])  # idx 1: Gold Stripes & "HERO HONDA"
    tank_obj.data.materials.append(materials['Paint_WhiteDecal']) # idx 2: White Pinstripes
    tank_obj.data.materials.append(materials['Chrome'])           # idx 3: Chrome Fuel Cap & Tap
    bm_tk = bmesh.new()

    # Closed Lofted Fuel Tank Mesh matching 1998 CD100 proportions
    tank_stations = [
        # Y-coord, [(x, z)...] profile from center-top to center-bottom
        (-0.36, [(0.0, 0.86), (0.06, 0.85), (0.11, 0.81), (0.11, 0.75), (0.06, 0.73), (0.0, 0.73)]),
        (-0.24, [(0.0, 0.92), (0.09, 0.91), (0.16, 0.86), (0.16, 0.76), (0.09, 0.73), (0.0, 0.73)]),
        (-0.10, [(0.0, 0.94), (0.10, 0.93), (0.17, 0.87), (0.17, 0.77), (0.09, 0.74), (0.0, 0.74)]),
        ( 0.02, [(0.0, 0.90), (0.08, 0.89), (0.14, 0.84), (0.14, 0.77), (0.08, 0.75), (0.0, 0.75)]),
        ( 0.12, [(0.0, 0.83), (0.06, 0.82), (0.10, 0.79), (0.10, 0.76), (0.06, 0.75), (0.0, 0.75)])
    ]

    tk_rings = []
    for y, pts in tank_stations:
        ring = []
        # Left side
        for x, z in reversed(pts[1:]):
            ring.append(bm_tk.verts.new((-x, y, z)))
        # Right side
        for x, z in pts:
            ring.append(bm_tk.verts.new((x, y, z)))
        tk_rings.append(ring)

    # Loft the skin
    for i in range(len(tk_rings) - 1):
        r1 = tk_rings[i]
        r2 = tk_rings[i+1]
        for j in range(len(r1) - 1):
            f = bm_tk.faces.new([r1[j], r2[j], r2[j+1], r1[j+1]])
            f.material_index = 0

    # Cap front & rear of tank cleanly
    front_cap = tk_rings[0]
    bm_tk.faces.new([front_cap[0], front_cap[1], front_cap[2], front_cap[3], front_cap[4]])
    bm_tk.faces.new([front_cap[4], front_cap[5], front_cap[6], front_cap[7], front_cap[8], front_cap[0]])
    rear_cap = tk_rings[-1]
    bm_tk.faces.new([rear_cap[0], rear_cap[8], rear_cap[7], rear_cap[6], rear_cap[5], rear_cap[4]])
    bm_tk.faces.new([rear_cap[4], rear_cap[3], rear_cap[2], rear_cap[1], rear_cap[0]])

    # Chrome Screw-on Fuel Filler Cap
    add_cylinder(bm_tk, radius=0.038, depth=0.016, loc=Vector((0.0, -0.16, 0.945)), rot=Euler((math.radians(8), 0, 0)), segments=20, cap=True, mat_idx=3)

    # Gold & White Vintage Decal Bands along sides
    for side in [-1, 1]:
        d_x = side * 0.162
        add_box(bm_tk, Vector((0.004, 0.30, 0.038)), loc=Vector((d_x, -0.12, 0.835)), rot=Euler((math.radians(6), 0, 0)), mat_idx=1)
        add_box(bm_tk, Vector((0.005, 0.28, 0.008)), loc=Vector((d_x + side * 0.001, -0.12, 0.812)), rot=Euler((math.radians(6), 0, 0)), mat_idx=2)

    # Fuel Petcock Tap on bottom-left of tank
    add_box(bm_tk, Vector((0.025, 0.035, 0.040)), loc=Vector((-0.08, -0.06, 0.72)), mat_idx=3)
    add_cylinder(bm_tk, radius=0.008, depth=0.025, loc=Vector((-0.095, -0.06, 0.72)), rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=3)

    bm_tk.to_mesh(tank_mesh)
    bm_tk.free()
    tank_mesh.shade_smooth()
    tank_obj.parent = root

    # =============================================================
    # 6. SIDE COVERS / TOOLBOX ("CD100" Gold Badge under seat)
    # =============================================================
    side_cov_obj, side_cov_mesh = new_mesh_object("CD_Side_Covers", materials['Paint_Maroon'])
    side_cov_obj.data.materials.append(materials['Paint_GoldDecal']) # idx 1: CD100 Gold Badge
    side_cov_obj.data.materials.append(materials['Chrome'])          # idx 2: Keyhole lock
    bm_sc = bmesh.new()

    for side in [-1, 1]:
        sc_x = side * 0.138
        # Triangular-trapezoidal contoured side cover
        add_box(bm_sc, Vector((0.046, 0.29, 0.18)), loc=Vector((sc_x, 0.18, 0.60)), rot=Euler((math.radians(-5), 0, 0)), mat_idx=0)
        # Gold "CD100" Badge plaque
        add_box(bm_sc, Vector((0.006, 0.14, 0.038)), loc=Vector((side * 0.162, 0.18, 0.61)), rot=Euler((math.radians(-5), 0, 0)), mat_idx=1)
        # Keyhole lock on left side cover
        if side == -1:
            add_cylinder(bm_sc, radius=0.010, depth=0.014, loc=Vector((-0.163, 0.11, 0.64)), rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=2)

    bm_sc.to_mesh(side_cov_mesh)
    bm_sc.free()
    side_cov_mesh.shade_smooth()
    side_cov_obj.parent = root

    # =============================================================
    # 7. SEAT & CHROME REAR LUGGAGE CARRIER RACK
    # =============================================================
    seat_obj, seat_mesh = new_mesh_object("CD_Seat_Carrier", materials['Seat_Vinyl'])
    seat_obj.data.materials.append(materials['Chrome'])           # idx 1: Chrome Carrier Rack
    seat_obj.data.materials.append(materials['Paint_WhiteDecal']) # idx 2: White Seat Piping
    bm_st = bmesh.new()

    seat_stations = [
        (0.10, [(0.0, 0.81), (0.08, 0.81), (0.12, 0.79), (0.11, 0.73), (0.0, 0.73)]),
        (0.24, [(0.0, 0.80), (0.09, 0.80), (0.13, 0.78), (0.12, 0.72), (0.0, 0.72)]),
        (0.40, [(0.0, 0.80), (0.09, 0.80), (0.13, 0.78), (0.12, 0.72), (0.0, 0.72)]),
        (0.56, [(0.0, 0.80), (0.09, 0.80), (0.13, 0.78), (0.12, 0.72), (0.0, 0.72)]),
        (0.68, [(0.0, 0.79), (0.08, 0.79), (0.11, 0.77), (0.10, 0.73), (0.0, 0.73)])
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

    # Cap front & back of seat
    front_st = st_rings[0]
    bm_st.faces.new([front_st[0], front_st[1], front_st[2], front_st[3], front_st[4]])
    bm_st.faces.new([front_st[4], front_st[5], front_st[6], front_st[7], front_st[0]])
    rear_st = st_rings[-1]
    bm_st.faces.new([rear_st[0], rear_st[7], rear_st[6], rear_st[5], rear_st[4]])
    bm_st.faces.new([rear_st[4], rear_st[3], rear_st[2], rear_st[1], rear_st[0]])

    # Center Passenger Grab Strap (Vinyl, mat 0)
    add_box(bm_st, Vector((0.27, 0.026, 0.086)), loc=Vector((0.0, 0.38, 0.765)), mat_idx=0)
    # Grab strap chrome buckles
    add_cylinder(bm_st, radius=0.012, depth=0.015, loc=Vector((-0.136, 0.38, 0.73)), rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=1)
    add_cylinder(bm_st, radius=0.012, depth=0.015, loc=Vector(( 0.136, 0.38, 0.73)), rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=1)

    # Heavy-Duty Flat Chrome Rear Luggage Carrier Rack (mat 1)
    # Outer rectangular frame loop
    add_tube_between(bm_st, Vector((-0.13, 0.68, 0.76)), Vector((-0.13, 0.95, 0.78)), radius=0.008, segments=10, mat_idx=1)
    add_tube_between(bm_st, Vector(( 0.13, 0.68, 0.76)), Vector(( 0.13, 0.95, 0.78)), radius=0.008, segments=10, mat_idx=1)
    add_tube_between(bm_st, Vector((-0.13, 0.95, 0.78)), Vector(( 0.13, 0.95, 0.78)), radius=0.008, segments=10, mat_idx=1)
    # Transverse carrier cross-bars
    for cb_y in [0.75, 0.82, 0.89]:
        add_tube_between(bm_st, Vector((-0.13, cb_y, 0.77)), Vector((0.13, cb_y, 0.77)), radius=0.006, segments=8, mat_idx=1)
    # Angled support stays bolting to top shock mounts
    for side in [-1, 1]:
        add_tube_between(bm_st, Vector((side * 0.13, 0.72, 0.76)), Vector((side * 0.135, 0.44, 0.68)), radius=0.007, segments=8, mat_idx=1)

    bm_st.to_mesh(seat_mesh)
    bm_st.free()
    seat_mesh.shade_smooth()
    seat_obj.parent = root

    # =============================================================
    # 8. REAR SWINGARM, ENCLOSED CHAIN CASE & DUAL SHOCKS
    # =============================================================
    swingarm_obj, swingarm_mesh = new_mesh_object("CD_Swingarm", materials['Chassis_Black'])
    bm_sw = bmesh.new()
    for side in [-1, 1]:
        add_box(bm_sw, Vector((0.035, 0.52, 0.055)), loc=Vector((side * 0.10, 0.38, 0.33)), rot=Euler((math.radians(-6), 0, 0)), mat_idx=0)
        add_box(bm_sw, Vector((0.038, 0.075, 0.075)), loc=Vector((side * 0.10, 0.6175, 0.32)), mat_idx=0)
    add_box(bm_sw, Vector((0.21, 0.07, 0.06)), loc=Vector((0.0, 0.16, 0.36)), mat_idx=0)
    bm_sw.to_mesh(swingarm_mesh)
    bm_sw.free()
    swingarm_mesh.shade_smooth()
    swingarm_obj.parent = root

    # Fully Enclosed Black Sheet Metal Chain Guard ("Oil-Bath" Case)
    chaincase_obj, chaincase_mesh = new_mesh_object("CD_Chain_Case", materials['Chassis_Black'])
    chaincase_obj.data.materials.append(materials['Chrome']) # idx 1: Inspection hole cap
    bm_cc = bmesh.new()
    # Main enclosed case enclosing upper & lower run of chain
    add_box(bm_cc, Vector((0.038, 0.58, 0.14)), loc=Vector((-0.09, 0.36, 0.34)), rot=Euler((math.radians(-4), 0, 0)), mat_idx=0)
    # Rear circular shroud covering rear sprocket
    add_cylinder(bm_cc, radius=0.125, depth=0.042, loc=Vector((-0.09, 0.6175, 0.32)), rot=Euler((0, math.pi/2, 0)), segments=24, cap=True, mat_idx=0)
    # Front countershaft sprocket round cap
    add_cylinder(bm_cc, radius=0.042, depth=0.045, loc=Vector((-0.09, 0.12, 0.38)), rot=Euler((0, math.pi/2, 0)), segments=16, cap=True, mat_idx=0)
    # Chrome circular inspection plug on side
    add_cylinder(bm_cc, radius=0.024, depth=0.048, loc=Vector((-0.09, 0.38, 0.37)), rot=Euler((0, math.pi/2, 0)), segments=14, cap=True, mat_idx=1)
    bm_cc.to_mesh(chaincase_mesh)
    bm_cc.free()
    chaincase_mesh.shade_smooth()
    chaincase_obj.parent = root

    # Dual Hydraulic Rear Shocks (Upper Maroon Shroud + Lower Chrome Spring)
    shocks_obj, shocks_mesh = new_mesh_object("CD_Rear_Shocks", materials['Paint_Maroon'])
    shocks_obj.data.materials.append(materials['Chrome']) # idx 1: Chrome Spring & Damping Rod
    bm_sh = bmesh.new()
    for side in [-1, 1]:
        shk_x = side * 0.138
        p_top = Vector((shk_x, 0.44, 0.68))
        p_bot = Vector((shk_x, 0.58, 0.34))
        p_mid = (p_top + p_bot) * 0.5

        # Upper Maroon Metal Shroud (mat 0)
        add_tube_between(bm_sh, p_top, p_mid, radius=0.024, segments=16, mat_idx=0)
        # Lower Progressive Coil Spring (mat 1)
        add_tube_between(bm_sh, p_mid, p_bot, radius=0.022, segments=16, mat_idx=1)
        # Inner Damper Rod (mat 1)
        add_tube_between(bm_sh, p_top, p_bot, radius=0.010, segments=12, mat_idx=1)
        # Top & bottom mounting eyelets (mat 1)
        add_cylinder(bm_sh, radius=0.016, depth=0.024, loc=p_top, rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=1)
        add_cylinder(bm_sh, radius=0.016, depth=0.024, loc=p_bot, rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=1)

    bm_sh.to_mesh(shocks_mesh)
    bm_sh.free()
    shocks_mesh.shade_smooth()
    shocks_obj.parent = root

    # =============================================================
    # 9. CHROME REAR MUDGUARD, TAILLIGHT & REAR INDICATORS
    # =============================================================
    fenders_obj, fenders_mesh = new_mesh_object("CD_Fenders_Tail", materials['Chrome'])
    fenders_obj.data.materials.append(materials['Red_Lens'])     # idx 1: Taillight
    fenders_obj.data.materials.append(materials['Amber_Lens'])   # idx 2: Indicators
    fenders_obj.data.materials.append(materials['Rubber_Black']) # idx 3: Rubber Mud Flap
    bm_fe = bmesh.new()

    # Stamped Chrome Mudguard Arc over Rear Wheel (from 30 deg up to 175 deg)
    add_stamped_mudguard(bm_fe, radius=0.342, width=0.115, theta_start=math.radians(30), theta_end=math.radians(175), loc=r_axle, segments=22, mat_idx=0)

    # Black Rubber Mud Flap at base of rear fender
    add_box(bm_fe, Vector((0.14, 0.012, 0.13)), loc=Vector((0.0, 0.95, 0.33)), rot=Euler((math.radians(-18), 0, 0)), mat_idx=3)

    # Rectangular Red Taillight Assembly
    tl_loc = Vector((0.0, 0.92, 0.55))
    tl_rot = Euler((math.radians(-14), 0, 0))
    add_box(bm_fe, Vector((0.13, 0.05, 0.08)), loc=tl_loc, rot=tl_rot, mat_idx=0) # Chrome bracket
    add_box(bm_fe, Vector((0.12, 0.02, 0.07)), loc=tl_loc + Vector((0, 0.025, 0.0)), rot=tl_rot, mat_idx=1) # Red Lens

    # Rear Box Turn Signal Indicators (Chrome stems + Amber lenses)
    for side in [-1, 1]:
        ind_x = side * 0.165
        add_cylinder(bm_fe, radius=0.007, depth=0.08, loc=Vector((side * 0.11, 0.88, 0.57)), rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=0)
        add_box(bm_fe, Vector((0.065, 0.045, 0.052)), loc=Vector((ind_x, 0.88, 0.57)), mat_idx=2)

    bm_fe.to_mesh(fenders_mesh)
    bm_fe.free()
    fenders_mesh.shade_smooth()
    fenders_obj.parent = root

    # =============================================================
    # 10. STEERING ASSEMBLY (Forks, Front Mudguard, Headlamp, Bars)
    # Pivots at headstock_loc: (0.0, -0.360, 0.900), Rake = -24.0 deg
    # =============================================================
    steering_root = bpy.data.objects.new("CD_Steering_Assembly", None)
    steering_root.empty_display_type = 'ARROWS'
    steering_root.empty_display_size = 0.35
    steering_root.location = headstock_loc
    steering_root.rotation_euler = Euler((-rake_rad, 0, 0))
    bpy.context.scene.collection.objects.link(steering_root)
    steering_root.parent = root

    # In local coordinates of steering_root:
    # Axis Z points UP along the steering column.
    # Axis Y points FORWARD perpendicular to fork.
    # The front axle is at distance 0.6346 m directly along -Z!
    fork_length = (f_axle - headstock_loc).length # exactly 0.6346 m

    # 1. Front Telescopic Forks with Black Rubber Accordion Gaiters
    fork_obj, fork_mesh = new_mesh_object("CD_Front_Forks", materials['Chrome'])
    fork_obj.data.materials.append(materials['Rubber_Black'])  # idx 1: Gaiters
    fork_obj.data.materials.append(materials['Chassis_Black']) # idx 2: Triple Tree Clamps
    fork_obj.data.materials.append(materials['Engine_Alu'])    # idx 3: Lower Sliders
    bm_fk = bmesh.new()

    fork_spacing = 0.165
    # Upper & Lower Triple Clamps
    add_box(bm_fk, Vector((0.24, 0.060, 0.034)), loc=Vector((0.0, 0.0, 0.03)), mat_idx=2)
    add_box(bm_fk, Vector((0.24, 0.060, 0.042)), loc=Vector((0.0, 0.0, -0.16)), mat_idx=2)

    for side in [-1, 1]:
        fx = side * (fork_spacing * 0.5)
        # Upper Chrome Stanchion Tubes
        add_tube_between(bm_fk, Vector((fx, 0.0, 0.03)), Vector((fx, 0.0, -0.28)), radius=0.016, segments=16, mat_idx=0)
        # Black Corrugated Accordion Gaiters (6 rings)
        for g in range(6):
            g_z = -0.28 - g * 0.024
            add_cylinder(bm_fk, radius=0.025, depth=0.016, loc=Vector((fx, 0.0, g_z)), segments=16, cap=True, mat_idx=1)
        # Lower Aluminum Fork Sliders
        add_tube_between(bm_fk, Vector((fx, 0.0, -0.42)), Vector((fx, 0.0, -fork_length)), radius=0.019, segments=16, mat_idx=3)
        # Axle Dropout Lugs at fork bottom
        add_box(bm_fk, Vector((0.038, 0.055, 0.065)), loc=Vector((fx, 0.0, -fork_length)), mat_idx=3)

    # Front Chrome Stamped Mudguard (Mounted rigidly to fork assembly)
    # In steering_root local coordinates:
    # Wheel axle is at Vector((0.0, 0.0, -fork_length))
    # Mudguard wraps around top of wheel from -55 deg to +110 deg
    f_axle_local = Vector((0.0, 0.0, -fork_length))
    add_stamped_mudguard(bm_fk, radius=0.342, width=0.105, theta_start=math.radians(-55), theta_end=math.radians(110), loc=f_axle_local, segments=22, mat_idx=0)
    # Tubular Chrome Mudguard Stays bolting to fork sliders
    for side in [-1, 1]:
        stay_fx = side * (fork_spacing * 0.5)
        stay_mx = side * 0.054
        # Front stay
        add_tube_between(bm_fk, Vector((stay_fx, 0.0, -fork_length + 0.12)), f_axle_local + Vector((stay_mx, 0.32 * math.cos(math.radians(-30)), 0.32 * math.sin(math.radians(-30)))), radius=0.005, segments=8, mat_idx=0)
        # Rear stay
        add_tube_between(bm_fk, Vector((stay_fx, 0.0, -fork_length + 0.12)), f_axle_local + Vector((stay_mx, 0.32 * math.cos(math.radians(70)), 0.32 * math.sin(math.radians(70)))), radius=0.005, segments=8, mat_idx=0)

    bm_fk.to_mesh(fork_mesh)
    bm_fk.free()
    fork_mesh.shade_smooth()
    fork_obj.parent = steering_root

    # 2. Rectangular Headlamp & Box Turn Signals
    headlamp_obj, headlamp_mesh = new_mesh_object("CD_Headlamp_Assembly", materials['Chrome'])
    headlamp_obj.data.materials.append(materials['Chassis_Black']) # idx 1: Rear Bucket
    headlamp_obj.data.materials.append(materials['Glass_Clear'])   # idx 2: Fluted Glass Lens
    headlamp_obj.data.materials.append(materials['Headlight_Bulb'])# idx 3: Reflector & Bulb
    headlamp_obj.data.materials.append(materials['Amber_Lens'])    # idx 4: Front Indicators
    bm_hl = bmesh.new()

    hl_loc = Vector((0.0, -0.15, -0.06))
    hl_rot = Euler((math.radians(10), 0, 0))
    # Rear black housing
    add_box(bm_hl, Vector((0.18, 0.11, 0.13)), loc=hl_loc, rot=hl_rot, mat_idx=1)
    # Chrome front rectangular bezel ring
    add_box(bm_hl, Vector((0.185, 0.016, 0.135)), loc=hl_loc + Vector((0, -0.055, 0.0)), rot=hl_rot, mat_idx=0)
    # Fluted glass lens
    add_box(bm_hl, Vector((0.170, 0.006, 0.120)), loc=hl_loc + Vector((0, -0.063, 0.0)), rot=hl_rot, mat_idx=2)
    # Internal bulb
    add_cylinder(bm_hl, radius=0.020, depth=0.020, loc=hl_loc + Vector((0, -0.020, 0.0)), segments=12, cap=True, mat_idx=3)

    # Front Box Turn Signal Indicators on chrome stalks
    for side in [-1, 1]:
        ind_x = side * 0.165
        add_cylinder(bm_hl, radius=0.007, depth=0.08, loc=Vector((side * 0.11, -0.08, -0.06)), rot=Euler((0, math.pi/2, 0)), segments=10, cap=True, mat_idx=0)
        add_box(bm_hl, Vector((0.065, 0.045, 0.052)), loc=Vector((ind_x, -0.08, -0.06)), mat_idx=4)

    bm_hl.to_mesh(headlamp_mesh)
    bm_hl.free()
    headlamp_mesh.shade_smooth()
    headlamp_obj.parent = steering_root

    # 3. Handlebars & Controls
    handlebar_obj, handlebar_mesh = new_mesh_object("CD_Handlebar_Controls", materials['Chrome'])
    handlebar_obj.data.materials.append(materials['Rubber_Black']) # idx 1: Grips & Switchgear
    handlebar_obj.data.materials.append(materials['Mirror_Glass']) # idx 2: Mirror Reflectors
    bm_hb = bmesh.new()

    # Riser clamps on top triple tree clamp
    add_cylinder(bm_hb, radius=0.015, depth=0.045, loc=Vector((-0.06, 0.0, 0.05)), segments=12, cap=True, mat_idx=0)
    add_cylinder(bm_hb, radius=0.015, depth=0.045, loc=Vector(( 0.06, 0.0, 0.05)), segments=12, cap=True, mat_idx=0)

    # One-Piece Curved Chrome Commuter Handlebar
    bar_pts = [
        Vector((-0.34, 0.08, 0.18)),  # Left grip tip
        Vector((-0.26, 0.06, 0.17)),  # Left control area
        Vector((-0.14, 0.02, 0.13)),  # Left bend
        Vector((-0.06, 0.00, 0.07)),  # Left clamp
        Vector(( 0.06, 0.00, 0.07)),  # Right clamp
        Vector(( 0.14, 0.02, 0.13)),  # Right bend
        Vector(( 0.26, 0.06, 0.17)),  # Right control area
        Vector(( 0.34, 0.08, 0.18))   # Right grip tip
    ]
    for p_idx in range(len(bar_pts) - 1):
        add_tube_between(bm_hb, bar_pts[p_idx], bar_pts[p_idx + 1], radius=0.011, segments=12, mat_idx=0)

    # Rubber Grips, Switch Cubes & Hand Levers
    for side in [-1, 1]:
        tip = bar_pts[0] if side == -1 else bar_pts[-1]
        ctrl = bar_pts[1] if side == -1 else bar_pts[-2]
        # Black textured rubber grip
        add_tube_between(bm_hb, tip, ctrl, radius=0.015, segments=14, mat_idx=1)
        # Switch box cube
        add_box(bm_hb, Vector((0.038, 0.048, 0.044)), loc=ctrl + Vector((side * 0.025, 0.0, 0.0)), mat_idx=1)
        # Clutch / Brake Lever
        add_tube_between(bm_hb, ctrl + Vector((side * 0.01, -0.02, 0.0)), ctrl + Vector((side * 0.10, -0.06, -0.01)), radius=0.006, segments=8, mat_idx=0)

        # Chrome Stem Mirrors with Rectangular Heads
        m_stalk_base = ctrl + Vector((side * 0.015, 0.015, 0.025))
        m_head_loc   = m_stalk_base + Vector((side * 0.08, -0.05, 0.16))
        add_tube_between(bm_hb, m_stalk_base, m_head_loc, radius=0.005, segments=8, mat_idx=0)
        # Mirror rectangular back
        add_box(bm_hb, Vector((0.11, 0.022, 0.065)), loc=m_head_loc, rot=Euler((math.radians(15), side * math.radians(-10), 0)), mat_idx=1)
        # Mirror glass face
        add_box(bm_hb, Vector((0.102, 0.004, 0.058)), loc=m_head_loc + Vector((0, -0.011, 0)), rot=Euler((math.radians(15), side * math.radians(-10), 0)), mat_idx=2)

    bm_hb.to_mesh(handlebar_mesh)
    bm_hb.free()
    handlebar_mesh.shade_smooth()
    handlebar_obj.parent = steering_root

    # 4. Twin Analog Meter Pods (Speedometer & Odo / Warning Lights)
    meter_obj, meter_mesh = new_mesh_object("CD_Instrument_Cluster", materials['Chassis_Black'])
    meter_obj.data.materials.append(materials['Chrome'])      # idx 1: Chrome Meter Rings
    meter_obj.data.materials.append(materials['Glass_Clear']) # idx 2: Glass Gauge Faces
    bm_mt = bmesh.new()

    for side in [-1, 1]:
        m_pod = Vector((side * 0.055, -0.06, 0.10))
        m_rot = Euler((math.radians(45), 0, 0))
        # Black bucket
        add_box(bm_mt, Vector((0.075, 0.075, 0.055)), loc=m_pod, rot=m_rot, mat_idx=0)
        # Chrome top ring
        add_cylinder(bm_mt, radius=0.034, depth=0.010, loc=m_pod + Vector((0, -0.02, 0.02)), rot=m_rot, segments=16, cap=True, mat_idx=1)
        # Glass face
        add_cylinder(bm_mt, radius=0.030, depth=0.004, loc=m_pod + Vector((0, -0.025, 0.025)), rot=m_rot, segments=16, cap=True, mat_idx=2)

    # Ignition Key Barrel in center
    add_cylinder(bm_mt, radius=0.015, depth=0.035, loc=Vector((0.0, -0.04, 0.07)), rot=Euler((math.radians(35), 0, 0)), segments=12, cap=True, mat_idx=1)

    bm_mt.to_mesh(meter_mesh)
    bm_mt.free()
    meter_mesh.shade_smooth()
    meter_obj.parent = steering_root

    # =============================================================
    # 11. FOOTPEGS, CENTER STAND & SIDE STAND
    # =============================================================
    stands_obj, stands_mesh = new_mesh_object("CD_Footpegs_Stands", materials['Chassis_Black'])
    stands_obj.data.materials.append(materials['Rubber_Black']) # idx 1: Footpeg Rubber Pads
    stands_obj.data.materials.append(materials['Chrome'])       # idx 2: Rear Brake Pedal
    bm_stnd = bmesh.new()

    # Heavy Steel Cross-Bar beneath engine crankcase
    add_cylinder(bm_stnd, radius=0.013, depth=0.48, loc=Vector((0.0, -0.08, 0.22)), rot=Euler((0, math.pi/2, 0)), segments=14, cap=True, mat_idx=0)
    for side in [-1, 1]:
        # Rider Footpeg Rubber Sleeve
        add_cylinder(bm_stnd, radius=0.022, depth=0.10, loc=Vector((side * 0.23, -0.08, 0.22)), rot=Euler((0, math.pi/2, 0)), segments=16, cap=True, mat_idx=1)
        # Passenger Folding Footpegs on swingarm
        add_cylinder(bm_stnd, radius=0.016, depth=0.085, loc=Vector((side * 0.16, 0.38, 0.33)), rot=Euler((0, math.pi/2, 0)), segments=12, cap=True, mat_idx=1)

    # Chrome Rear Brake Foot Pedal (Right side)
    add_tube_between(bm_stnd, Vector((0.13, -0.06, 0.22)), Vector((0.15, -0.18, 0.20)), radius=0.007, segments=8, mat_idx=2)
    add_box(bm_stnd, Vector((0.035, 0.045, 0.015)), loc=Vector((0.16, -0.18, 0.20)), mat_idx=2)

    # Dual-Leg Tubular Center Stand (Resting at Ground Z = 0)
    add_tube_between(bm_stnd, Vector((-0.09, 0.08, 0.27)), Vector((-0.13, 0.08, 0.0)), radius=0.011, segments=10, mat_idx=0)
    add_tube_between(bm_stnd, Vector(( 0.09, 0.08, 0.27)), Vector(( 0.13, 0.08, 0.0)), radius=0.011, segments=10, mat_idx=0)
    add_tube_between(bm_stnd, Vector((-0.13, 0.08, 0.0)),  Vector(( 0.13, 0.08, 0.0)), radius=0.011, segments=10, mat_idx=0)

    # Side Kickstand
    add_tube_between(bm_stnd, Vector((-0.10, -0.02, 0.27)), Vector((-0.24, 0.04, 0.0)), radius=0.011, segments=10, mat_idx=0)
    add_box(bm_stnd, Vector((0.045, 0.055, 0.010)), loc=Vector((-0.24, 0.04, 0.005)), mat_idx=0)

    bm_stnd.to_mesh(stands_mesh)
    bm_stnd.free()
    stands_mesh.shade_smooth()
    stands_obj.parent = root

    # =============================================================
    # 12. EXPLODED-VIEW TIMELINE ANIMATION (Frame 1 = Assembled, Frame 60 = Exploded)
    # =============================================================
    print("Setting up Exploded-View Timeline Keyframes (Frame 1 -> Frame 60)...")
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 60

    # Exploded delta offsets matching the technical reference exploded view layout
    exploded_deltas = {
        "CD_Fuel_Tank":          Vector(( 0.00, -0.10,  0.42)), # Floats up and forward
        "CD_Seat_Carrier":       Vector(( 0.00,  0.35,  0.40)), # Floats up and back
        "CD_Engine_97cc":        Vector(( 0.00, -0.18, -0.32)), # Drops down and forward
        "CD_Exhaust_System":     Vector(( 0.28,  0.14, -0.25)), # Slides out to right
        "CD_Chain_Case":         Vector((-0.26,  0.18, -0.06)), # Slides out to left
        "CD_Rear_Shocks":        Vector(( 0.24,  0.14,  0.15)), # Explodes outward
        "CD_Side_Covers":        Vector(( 0.00,  0.14,  0.20)), # Floats back/up
        "CD_Front_Wheel":        Vector(( 0.00, -0.50, -0.16)), # Slides forward along rake
        "CD_Rear_Wheel":         Vector(( 0.00,  0.55,  0.00)), # Slides straight back
        "CD_Front_Forks":        Vector(( 0.00, -0.30,  0.08)), # Fork stanchions explode forward
        "CD_Headlamp_Assembly":  Vector(( 0.00, -0.32,  0.26)), # Headlamp floats forward & up
        "CD_Handlebar_Controls": Vector(( 0.00, -0.08,  0.28)), # Handlebars float up
        "CD_Instrument_Cluster": Vector(( 0.00, -0.12,  0.34)), # Meters float up higher
        "CD_Fenders_Tail":       Vector(( 0.00,  0.45,  0.20)), # Rear fender floats back & up
        "CD_Footpegs_Stands":    Vector(( 0.00,  0.00, -0.22)), # Stands drop down
        "CD_Swingarm":           Vector(( 0.00,  0.22, -0.14)), # Swingarm slides back/down
        "CD_Frame_Chassis":      Vector(( 0.00,  0.00,  0.00)), # Chassis remains central benchmark
    }

    for name, delta in exploded_deltas.items():
        obj = bpy.data.objects.get(name)
        if not obj:
            continue
        
        # Frame 1: Resting assembled position
        scene.frame_set(1)
        base_loc = Vector(obj.location)
        obj.location = base_loc
        obj.keyframe_insert(data_path="location", frame=1)

        # Frame 60: Exploded position
        scene.frame_set(60)
        obj.location = base_loc + delta
        obj.keyframe_insert(data_path="location", frame=60)

    # Return to Frame 1 (Assembled)
    scene.frame_set(1)

    # Summary of geometry
    total_tris = 0
    total_mesh_objs = 0
    print("-----------------------------------------------------------------")
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and "CD_" in obj.name:
            tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
            total_tris += tris
            total_mesh_objs += 1
            print(f"  - {obj.name:<25}: {tris:>6} triangles")

    print("-----------------------------------------------------------------")
    print(f"Total Mesh Objects: {total_mesh_objs}")
    print(f"Total Triangles   : {total_tris}")
    print("=================================================================")
    print("HERO HONDA CD100 (1998) GAME-READY ASSET GENERATED SUCCESSFULLY!")
    print("=================================================================")
    return total_tris

if __name__ == "__main__":
    build_hero_honda_cd100()
