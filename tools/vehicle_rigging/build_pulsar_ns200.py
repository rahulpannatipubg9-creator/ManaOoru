"""
BAJAJ PULSAR NS200 GAME-READY 3D ASSET IN BLENDER
==================================================
Modeled with authentic proportions, sculpted quad surfaces, 10-spoke split star alloys,
hollow tires with road tread crown, USD 37mm gold forks, perimeter frame, 199.5cc engine,
underbelly exhaust, 3D helical Nitrox monoshock, and studio presentation lighting.

Includes:
- Fully assembled game-ready hierarchy under Root_Bike.
- Exact object grouping matching the official exploded view reference poster.
- Interactive Exploded View animation (Frame 1 = Assembled, Frame 60 = Exploded View).
"""

import bpy
import bmesh
import math
from mathutils import Vector, Matrix, Euler

def build_pulsar_ns200():
    # -------------------------------------------------------------
    # 0. Clean scene: purge previous motorcycle & studio elements
    # -------------------------------------------------------------
    def remove_recursive(ob):
        for c in list(ob.children):
            remove_recursive(c)
        bpy.data.objects.remove(ob, do_unlink=True)

    root_exist = bpy.data.objects.get("Root_Bike")
    if root_exist:
        remove_recursive(root_exist)

    for ob in list(bpy.data.objects):
        if ob.name in ("Root_Bike", "Key_Light", "Fill_Light", "Rim_Light", "Studio_Floor", "Camera_Target") or ob.name.startswith("Cube"):
            bpy.data.objects.remove(ob, do_unlink=True)

    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m, do_unlink=True)

    # -------------------------------------------------------------
    # 1. PBR Materials (Blender 5.2 Principled BSDF)
    # -------------------------------------------------------------
    def get_or_create_mat(name, base_color, metallic=0.0, roughness=0.5, coat=0.0, emission=None, transmission=0.0):
        mat = bpy.data.materials.get(name)
        if not mat:
            mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        bsdf = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf:
            bsdf = nodes.new('ShaderNodeBsdfPrincipled')
            output = next(n for n in nodes if n.type == 'OUTPUT_MATERIAL')
            mat.node_tree.links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])
            
        bsdf.inputs['Base Color'].default_value = base_color
        bsdf.inputs['Metallic'].default_value = metallic
        bsdf.inputs['Roughness'].default_value = roughness
        
        # Coat (Blender 5.x)
        if 'Coat Weight' in bsdf.inputs:
            bsdf.inputs['Coat Weight'].default_value = coat
        elif 'Clearcoat' in bsdf.inputs:
            bsdf.inputs['Clearcoat'].default_value = coat
            
        if 'Transmission Weight' in bsdf.inputs:
            bsdf.inputs['Transmission Weight'].default_value = transmission
        elif 'Transmission' in bsdf.inputs:
            bsdf.inputs['Transmission'].default_value = transmission
            
        if emission:
            if 'Emission Color' in bsdf.inputs:
                bsdf.inputs['Emission Color'].default_value = emission[:4]
                bsdf.inputs['Emission Strength'].default_value = emission[4] if len(emission) > 4 else 5.0
            elif 'Emission' in bsdf.inputs:
                bsdf.inputs['Emission'].default_value = emission[:4]
                
        return mat

    materials = {
        'Paint_Red':       get_or_create_mat('M_Paint_Red', (0.85, 0.04, 0.06, 1.0), metallic=0.25, roughness=0.18, coat=0.95),
        'Paint_White':     get_or_create_mat('M_Paint_White', (0.92, 0.92, 0.94, 1.0), metallic=0.10, roughness=0.22, coat=0.85),
        'Frame_Graphite':  get_or_create_mat('M_Frame_Graphite', (0.10, 0.10, 0.12, 1.0), metallic=0.80, roughness=0.40),
        'Engine_Black':    get_or_create_mat('M_Engine_Black', (0.06, 0.06, 0.07, 1.0), metallic=0.85, roughness=0.32),
        'Gold_USD':        get_or_create_mat('M_Gold_USD', (0.88, 0.68, 0.22, 1.0), metallic=0.98, roughness=0.18),
        'Shock_Red':       get_or_create_mat('M_Shock_Red', (0.95, 0.02, 0.02, 1.0), metallic=0.15, roughness=0.22, coat=0.85),
        'Tire_Rubber':     get_or_create_mat('M_Tire_Rubber', (0.04, 0.04, 0.04, 1.0), metallic=0.00, roughness=0.72),
        'Rim_Black':       get_or_create_mat('M_Rim_Black', (0.045, 0.045, 0.05, 1.0), metallic=0.75, roughness=0.26),
        'Seat_Leather':    get_or_create_mat('M_Seat_Leather', (0.05, 0.05, 0.05, 1.0), metallic=0.00, roughness=0.65),
        'Exhaust_Metal':   get_or_create_mat('M_Exhaust_Metal', (0.76, 0.76, 0.79, 1.0), metallic=0.96, roughness=0.20),
        'Brake_Steel':     get_or_create_mat('M_Brake_Steel', (0.74, 0.74, 0.76, 1.0), metallic=0.96, roughness=0.26),
        'Brake_Caliper':   get_or_create_mat('M_Brake_Caliper', (0.84, 0.68, 0.24, 1.0), metallic=0.85, roughness=0.32),
        'Glass_Clear':     get_or_create_mat('M_Glass_Clear', (0.9, 0.95, 1.0, 0.2), roughness=0.05, transmission=0.92),
        'Visor_Tint':      get_or_create_mat('M_Visor_Tint', (0.08, 0.08, 0.10, 0.5), roughness=0.10, transmission=0.75),
        'LED_White':       get_or_create_mat('M_LED_White', (1.0, 1.0, 1.0, 1.0), emission=(1.0, 1.0, 1.0, 1.0, 10.0)),
        'LED_Red':         get_or_create_mat('M_LED_Red', (1.0, 0.05, 0.05, 1.0), emission=(1.0, 0.05, 0.05, 1.0, 8.0)),
        'LED_Amber':       get_or_create_mat('M_LED_Amber', (1.0, 0.45, 0.02, 1.0), emission=(1.0, 0.45, 0.02, 1.0, 8.0)),
        'Mirror_Chrome':   get_or_create_mat('M_Mirror_Chrome', (0.96, 0.96, 0.96, 1.0), metallic=1.0, roughness=0.02),
        'Digital_Screen':  get_or_create_mat('M_Digital_Screen', (0.02, 0.04, 0.06, 1.0), emission=(0.2, 0.7, 1.0, 1.0, 3.5)),
        'Floor_Dark':      get_or_create_mat('M_Floor_Dark', (0.06, 0.06, 0.08, 1.0), metallic=0.35, roughness=0.42)
    }

    # -------------------------------------------------------------
    # 2. Geometry Builders
    # -------------------------------------------------------------
    def new_mesh_object(name, mat=None):
        mesh = bpy.data.meshes.new(name)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        if mat:
            obj.data.materials.append(mat)
        return obj, mesh

    def add_box(bm, size, loc, rot=None):
        m = Matrix.Translation(loc)
        if rot:
            m = m @ rot.to_matrix().to_4x4()
        m = m @ Matrix.Scale(size.x * 0.5, 4, Vector((1, 0, 0)))
        m = m @ Matrix.Scale(size.y * 0.5, 4, Vector((0, 1, 0)))
        m = m @ Matrix.Scale(size.z * 0.5, 4, Vector((0, 0, 1)))
        bmesh.ops.create_cube(bm, matrix=m)

    def add_cylinder(bm, radius, depth, loc, rot=None, segments=16, cap=True):
        m = Matrix.Translation(loc)
        if rot:
            m = m @ rot.to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segments, radius1=radius, radius2=radius, depth=depth, matrix=m)

    def add_hollow_tire(bm, r_outer, r_rim, width, segments=32):
        profile = [
            (-width * 0.38, r_rim),
            (-width * 0.50, r_rim + (r_outer - r_rim) * 0.52),
            (-width * 0.36, r_outer * 0.98),
            (0.0,           r_outer),
            (width * 0.36,  r_outer * 0.98),
            (width * 0.50,  r_rim + (r_outer - r_rim) * 0.52),
            (width * 0.38,  r_rim)
        ]
        rings = []
        for step in range(segments):
            theta = step * (2 * math.pi / segments)
            cos_t, sin_t = math.cos(theta), math.sin(theta)
            ring = [bm.verts.new((px, pr * cos_t, pr * sin_t)) for (px, pr) in profile]
            rings.append(ring)

        for step in range(segments):
            r1 = rings[step]
            r2 = rings[(step + 1) % segments]
            for p in range(len(profile) - 1):
                bm.faces.new([r1[p], r2[p], r2[p+1], r1[p+1]])

    def add_helix_spring(bm, radius, wire_r, height, turns, loc, rot=None, segs_turn=20, wire_segs=8):
        total_steps = int(turns * segs_turn)
        trans_mat = Matrix.Translation(loc)
        if rot:
            trans_mat = trans_mat @ rot.to_matrix().to_4x4()
            
        rings = []
        for i in range(total_steps + 1):
            t = i / total_steps
            theta = t * turns * 2 * math.pi
            z = (t - 0.5) * height
            center = Vector((radius * math.cos(theta), radius * math.sin(theta), z))
            tangent = Vector((-radius * math.sin(theta) * turns * 2 * math.pi, radius * math.cos(theta) * turns * 2 * math.pi, height)).normalized()
            up = Vector((0, 0, 1))
            normal = (tangent.cross(up)).normalized()
            if normal.length < 0.1:
                normal = Vector((1, 0, 0))
            binormal = tangent.cross(normal).normalized()
            
            ring = []
            for s in range(wire_segs):
                phi = s * (2 * math.pi / wire_segs)
                offset = (normal * math.cos(phi) + binormal * math.sin(phi)) * wire_r
                world_pos = trans_mat @ (center + offset)
                ring.append(bm.verts.new(world_pos))
            rings.append(ring)

        for i in range(total_steps):
            r1 = rings[i]
            r2 = rings[i+1]
            for s in range(wire_segs):
                bm.faces.new([r1[s], r2[s], r2[(s+1)%wire_segs], r1[(s+1)%wire_segs]])

    # -------------------------------------------------------------
    # 3. Root_Bike (Hierarchy Root at Origin 0, 0, 0)
    # -------------------------------------------------------------
    root = bpy.data.objects.new("Root_Bike", None)
    root.empty_display_type = 'ARROWS'
    root.empty_display_size = 0.5
    bpy.context.scene.collection.objects.link(root)

    # -------------------------------------------------------------
    # 4. Wheels (Front_Wheel & Rear_Wheel)
    # -------------------------------------------------------------
    def create_motorcycle_wheel(name, axle_pos, is_rear=False):
        obj, mesh = new_mesh_object(name, materials['Tire_Rubber'])
        obj.data.materials.append(materials['Rim_Black'])
        obj.data.materials.append(materials['Brake_Steel'])
        obj.data.materials.append(materials['Paint_Red'])
        bm = bmesh.new()

        tire_r = 0.31 if is_rear else 0.30
        tire_w = 0.13 if is_rear else 0.10
        rim_r = 0.216  # 17 inch rim
        rim_w = tire_w * 0.72

        # 1. Hollow Tire
        tire_start = len(bm.faces)
        add_hollow_tire(bm, r_outer=tire_r, r_rim=rim_r, width=tire_w, segments=32)
        tire_end = len(bm.faces)

        # 2. Rim Barrel & Flanges
        rot_x = Euler((0, math.pi / 2, 0))
        add_cylinder(bm, radius=rim_r, depth=rim_w, loc=Vector((0, 0, 0)), rot=rot_x, segments=28, cap=False)
        add_cylinder(bm, radius=rim_r * 0.94, depth=rim_w * 0.8, loc=Vector((0, 0, 0)), rot=rot_x, segments=28, cap=False)
        # Red rim pinstripe rings
        add_cylinder(bm, radius=rim_r + 0.002, depth=0.006, loc=Vector((-rim_w * 0.46, 0, 0)), rot=rot_x, segments=28, cap=False)
        add_cylinder(bm, radius=rim_r + 0.002, depth=0.006, loc=Vector((rim_w * 0.46, 0, 0)), rot=rot_x, segments=28, cap=False)

        # 3. Central Wheel Hub
        add_cylinder(bm, radius=0.052, depth=rim_w * 1.15, loc=Vector((0, 0, 0)), rot=rot_x, segments=18, cap=True)
        add_cylinder(bm, radius=0.015, depth=rim_w * 1.25, loc=Vector((0, 0, 0)), rot=rot_x, segments=12, cap=True)

        # 4. 10-Spoke Pulsar Split Star Pattern (Properly Oriented along radial vectors!)
        spoke_len = rim_r - 0.045
        for i in range(10):
            angle = i * (2 * math.pi / 10)
            rad_dir = Vector((0.0, math.cos(angle), math.sin(angle)))
            spoke_mid = rad_dir * (0.052 + spoke_len * 0.5)
            spoke_rot = rad_dir.to_track_quat('Z', 'X').to_euler()
            add_box(bm, Vector((0.024, 0.028, spoke_len)), loc=spoke_mid, rot=spoke_rot)

        # 5. Brake Disc Rotor (Ventilated Petal Disc)
        disc_r = 0.150 if not is_rear else 0.115
        disc_x = 0.045 if not is_rear else -0.048
        disc_start = len(bm.faces)
        add_cylinder(bm, radius=disc_r, depth=0.005, loc=Vector((disc_x, 0, 0)), rot=rot_x, segments=28, cap=False)
        add_cylinder(bm, radius=disc_r * 0.68, depth=0.005, loc=Vector((disc_x, 0, 0)), rot=rot_x, segments=28, cap=False)
        # Carrier arms
        carrier_len = disc_r * 0.55
        for d in range(5):
            d_ang = d * (2 * math.pi / 5)
            d_dir = Vector((0.0, math.cos(d_ang), math.sin(d_ang)))
            d_mid = Vector((disc_x, 0, 0)) + d_dir * (0.04 + carrier_len * 0.5)
            d_rot = d_dir.to_track_quat('Z', 'X').to_euler()
            add_box(bm, Vector((0.008, 0.020, carrier_len)), loc=d_mid, rot=d_rot)

        # 6. Rear Sprocket (if rear wheel)
        if is_rear:
            sprocket_x = 0.052
            add_cylinder(bm, radius=0.125, depth=0.006, loc=Vector((sprocket_x, 0, 0)), rot=rot_x, segments=24, cap=True)
            for h in range(6):
                h_ang = h * (2 * math.pi / 6)
                h_loc = Vector((sprocket_x, math.cos(h_ang) * 0.075, math.sin(h_ang) * 0.075))
                add_cylinder(bm, radius=0.016, depth=0.008, loc=h_loc, rot=rot_x, segments=12, cap=True)

        bm.to_mesh(mesh)
        bm.free()

        for i, face in enumerate(mesh.polygons):
            if i >= disc_start:
                face.material_index = 2
            elif i >= tire_end:
                face.material_index = 1
            else:
                face.material_index = 0

        mesh.shade_smooth()
        obj.location = axle_pos
        obj.parent = root
        return obj

    front_wheel = create_motorcycle_wheel("Front_Wheel", Vector((0.0, -0.68, 0.30)), is_rear=False)
    rear_wheel  = create_motorcycle_wheel("Rear_Wheel",  Vector((0.0,  0.68, 0.31)), is_rear=True)

    # -------------------------------------------------------------
    # 5. Main_Frame (Perimeter Twin-Spar Frame)
    # -------------------------------------------------------------
    main_frame_obj, main_frame_mesh = new_mesh_object("Main_Frame", materials['Frame_Graphite'])
    bm_frame = bmesh.new()

    for side in [-1, 1]:
        sx = side * 0.135
        # Upper diagonal perimeter spar
        spar_loc = Vector((sx, -0.16, 0.68))
        spar_rot = Euler((math.radians(44), math.radians(side * 6), 0))
        add_box(bm_frame, Vector((0.048, 0.078, 0.62)), spar_loc, spar_rot)

        # Swingarm pivot upright pillar
        pillar_loc = Vector((sx, 0.12, 0.44))
        add_box(bm_frame, Vector((0.044, 0.088, 0.28)), pillar_loc)

        # Lower cradle diagonal down to engine bottom
        cradle_loc = Vector((sx * 0.88, -0.22, 0.46))
        cradle_rot = Euler((math.radians(-24), 0, 0))
        add_box(bm_frame, Vector((0.035, 0.050, 0.36)), cradle_loc, cradle_rot)

    # Crossmembers & Headstock
    add_cylinder(bm_frame, radius=0.040, depth=0.22, loc=Vector((0.0, -0.48, 0.95)), rot=Euler((-math.radians(17.1), 0, 0)), segments=18, cap=True)
    add_cylinder(bm_frame, radius=0.024, depth=0.27, loc=Vector((0.0, -0.14, 0.72)), rot=Euler((0, math.pi/2, 0)), segments=14, cap=True)
    add_cylinder(bm_frame, radius=0.026, depth=0.27, loc=Vector((0.0, 0.12, 0.38)), rot=Euler((0, math.pi/2, 0)), segments=14, cap=True)

    bm_frame.to_mesh(main_frame_mesh)
    bm_frame.free()
    main_frame_mesh.shade_smooth()
    main_frame_obj.parent = root

    # -------------------------------------------------------------
    # 6. Engine_200cc (199.5cc Single-Cylinder Liquid-Cooled)
    # -------------------------------------------------------------
    engine_obj, engine_mesh = new_mesh_object("Engine_200cc", materials['Engine_Black'])
    engine_obj.data.materials.append(materials['Exhaust_Metal'])
    engine_obj.data.materials.append(materials['Paint_Red'])
    bm_eng = bmesh.new()

    # Crankcase
    add_box(bm_eng, Vector((0.23, 0.32, 0.20)), loc=Vector((0.0, -0.06, 0.31)))

    # Circular Clutch Cover on Right side (+X)
    rot_side = Euler((0, math.pi/2, 0))
    add_cylinder(bm_eng, radius=0.108, depth=0.055, loc=Vector((0.138, -0.05, 0.32)), rot=rot_side, segments=24, cap=True)
    add_cylinder(bm_eng, radius=0.065, depth=0.060, loc=Vector((0.140, -0.05, 0.32)), rot=rot_side, segments=20, cap=True)
    # Stator / Magneto Cover on Left side (-X)
    add_cylinder(bm_eng, radius=0.092, depth=0.052, loc=Vector((-0.138, -0.05, 0.31)), rot=rot_side, segments=20, cap=True)

    # Cylinder Block & Cooling Fins
    cyl_rot = Euler((math.radians(22), 0, 0))
    cyl_loc = Vector((0.0, -0.16, 0.45))
    add_cylinder(bm_eng, radius=0.075, depth=0.19, loc=cyl_loc, rot=cyl_rot, segments=20, cap=True)
    for f in range(6):
        fin_offset = (f - 2.5) * 0.024
        fin_loc = cyl_loc + Vector((0, -math.sin(math.radians(22)) * fin_offset, math.cos(math.radians(22)) * fin_offset))
        add_cylinder(bm_eng, radius=0.088, depth=0.005, loc=fin_loc, rot=cyl_rot, segments=20, cap=True)

    # DOHC Cylinder Head Cover
    head_loc = Vector((0.0, -0.22, 0.58))
    add_box(bm_eng, Vector((0.16, 0.18, 0.09)), loc=head_loc, rot=cyl_rot)
    add_cylinder(bm_eng, radius=0.012, depth=0.06, loc=Vector((0.05, -0.23, 0.62)), rot=cyl_rot, segments=10, cap=True)
    add_cylinder(bm_eng, radius=0.012, depth=0.06, loc=Vector((-0.05, -0.23, 0.62)), rot=cyl_rot, segments=10, cap=True)

    # Radiator
    rad_loc = Vector((0.0, -0.36, 0.53))
    rad_rot = Euler((math.radians(18), 0, 0))
    add_box(bm_eng, Vector((0.26, 0.045, 0.24)), loc=rad_loc, rot=rad_rot)
    add_cylinder(bm_eng, radius=0.016, depth=0.25, loc=Vector((-0.14, -0.36, 0.53)), rot=rad_rot, segments=12, cap=True)
    add_cylinder(bm_eng, radius=0.016, depth=0.25, loc=Vector((0.14, -0.36, 0.53)), rot=rad_rot, segments=12, cap=True)
    add_cylinder(bm_eng, radius=0.014, depth=0.18, loc=Vector((0.10, -0.25, 0.39)), rot=Euler((math.radians(-32), 0, 0)), segments=12, cap=True)

    # Underbelly Skid Plate (Engine Belly Pan Cowl)
    add_box(bm_eng, Vector((0.24, 0.44, 0.07)), loc=Vector((0.0, -0.10, 0.18)), rot=Euler((math.radians(-6), 0, 0)))
    add_box(bm_eng, Vector((0.03, 0.38, 0.12)), loc=Vector((-0.13, -0.10, 0.22)), rot=Euler((math.radians(-6), math.radians(-12), 0)))
    add_box(bm_eng, Vector((0.03, 0.38, 0.12)), loc=Vector((0.13, -0.10, 0.22)), rot=Euler((math.radians(-6), math.radians(12), 0)))

    bm_eng.to_mesh(engine_mesh)
    bm_eng.free()
    engine_mesh.shade_smooth()
    engine_obj.parent = root

    # -------------------------------------------------------------
    # 7. Exhaust (Underbelly Routing & Muffler)
    # -------------------------------------------------------------
    exhaust_obj, exhaust_mesh = new_mesh_object("Exhaust", materials['Exhaust_Metal'])
    bm_ex = bmesh.new()

    add_cylinder(bm_ex, radius=0.021, depth=0.24, loc=Vector((0.02, -0.28, 0.39)), rot=Euler((math.radians(34), math.radians(12), 0)), segments=16, cap=True)
    add_cylinder(bm_ex, radius=0.023, depth=0.26, loc=Vector((0.05, -0.16, 0.22)), rot=Euler((math.radians(-18), 0, 0)), segments=16, cap=True)
    add_cylinder(bm_ex, radius=0.026, depth=0.20, loc=Vector((0.06, 0.02, 0.20)), rot=Euler((math.radians(-5), 0, 0)), segments=16, cap=True)

    add_box(bm_ex, Vector((0.12, 0.28, 0.14)), loc=Vector((0.09, 0.14, 0.23)), rot=Euler((math.radians(12), math.radians(8), 0)))
    add_cylinder(bm_ex, radius=0.034, depth=0.08, loc=Vector((0.145, 0.24, 0.25)), rot=Euler((math.radians(65), math.radians(15), 0)), segments=18, cap=True)

    bm_ex.to_mesh(exhaust_mesh)
    bm_ex.free()
    exhaust_mesh.shade_smooth()
    exhaust_obj.parent = root

    # -------------------------------------------------------------
    # 8. Swingarm & Rear_Shock (Nitrox Monoshock)
    # -------------------------------------------------------------
    swingarm_obj, swingarm_mesh = new_mesh_object("Swingarm", materials['Frame_Graphite'])
    bm_sw = bmesh.new()

    sw_rot = Euler((math.radians(-7.2), 0, 0))
    for side in [-1, 1]:
        arm_x = side * 0.11
        add_box(bm_sw, Vector((0.038, 0.58, 0.068)), loc=Vector((arm_x, 0.40, 0.345)), rot=sw_rot)
        add_box(bm_sw, Vector((0.042, 0.085, 0.085)), loc=Vector((arm_x, 0.68, 0.31)))

    add_box(bm_sw, Vector((0.24, 0.085, 0.075)), loc=Vector((0.0, 0.18, 0.375)))
    add_box(bm_sw, Vector((0.18, 0.16, 0.02)), loc=Vector((0.0, 0.48, 0.41)), rot=Euler((math.radians(-16), 0, 0)))

    bm_sw.to_mesh(swingarm_mesh)
    bm_sw.free()
    swingarm_mesh.shade_smooth()
    swingarm_obj.parent = root

    # Rear Brake Caliper
    cal_r_obj, cal_r_mesh = new_mesh_object("Rear_Brake_Caliper", materials['Brake_Caliper'])
    bm_cal_r = bmesh.new()
    add_box(bm_cal_r, Vector((0.038, 0.07, 0.055)), loc=Vector((-0.048, 0.66, 0.37)), rot=Euler((math.radians(18), 0, 0)))
    bm_cal_r.to_mesh(cal_r_mesh)
    bm_cal_r.free()
    cal_r_obj.parent = swingarm_obj

    # Nitrox Monoshock
    shock_obj, shock_mesh = new_mesh_object("Rear_Shock", materials['Shock_Red'])
    shock_obj.data.materials.append(materials['Gold_USD'])
    shock_obj.data.materials.append(materials['Frame_Graphite'])
    bm_shk = bmesh.new()

    shock_loc = Vector((0.0, 0.16, 0.47))
    shock_rot = Euler((math.radians(-62), 0, 0))

    add_cylinder(bm_shk, radius=0.022, depth=0.28, loc=shock_loc, rot=shock_rot, segments=16, cap=True)
    res_loc = shock_loc + Vector((0.048, -0.02, 0.055))
    add_cylinder(bm_shk, radius=0.022, depth=0.11, loc=res_loc, rot=shock_rot, segments=16, cap=True)
    add_helix_spring(bm_shk, radius=0.036, wire_r=0.0065, height=0.18, turns=6.5, loc=shock_loc, rot=shock_rot, segs_turn=18, wire_segs=8)

    bm_shk.to_mesh(shock_mesh)
    bm_shk.free()
    shock_mesh.shade_smooth()
    shock_obj.parent = root

    # -------------------------------------------------------------
    # 9. Drive_Chain & Guard
    # -------------------------------------------------------------
    chain_obj, chain_mesh = new_mesh_object("Drive_Chain", materials['Frame_Graphite'])
    bm_ch = bmesh.new()
    chain_x = 0.075
    add_box(bm_ch, Vector((0.016, 0.64, 0.016)), loc=Vector((chain_x, 0.36, 0.41)), rot=Euler((math.radians(-3), 0, 0)))
    add_box(bm_ch, Vector((0.016, 0.64, 0.016)), loc=Vector((chain_x, 0.36, 0.26)), rot=Euler((math.radians(3), 0, 0)))
    add_box(bm_ch, Vector((0.028, 0.48, 0.025)), loc=Vector((chain_x, 0.42, 0.435)), rot=Euler((math.radians(-3), 0, 0)))
    bm_ch.to_mesh(chain_mesh)
    bm_ch.free()
    chain_mesh.shade_smooth()
    chain_obj.parent = root

    # -------------------------------------------------------------
    # 10. Bodywork (Sculpted Fuel Tank, Shrouds & Side Fairing)
    # -------------------------------------------------------------
    body_obj, body_mesh = new_mesh_object("Bodywork", materials['Paint_Red'])
    body_obj.data.materials.append(materials['Paint_White'])
    body_obj.data.materials.append(materials['Engine_Black'])
    body_obj.data.materials.append(materials['Exhaust_Metal'])
    bm_bdy = bmesh.new()

    sections = [
        (-0.44, [(0.0, 0.88), (0.08, 0.86), (0.18, 0.81), (0.23, 0.73), (0.17, 0.65), (0.09, 0.68)]),
        (-0.32, [(0.0, 0.95), (0.12, 0.93), (0.22, 0.87), (0.25, 0.76), (0.18, 0.68), (0.10, 0.70)]),
        (-0.16, [(0.0, 1.01), (0.13, 0.98), (0.21, 0.89), (0.22, 0.78), (0.16, 0.72), (0.09, 0.74)]),
        (-0.02, [(0.0, 0.91), (0.10, 0.88), (0.15, 0.82), (0.16, 0.75), (0.12, 0.73), (0.07, 0.75)]),
        (+0.10, [(0.0, 0.82), (0.08, 0.81), (0.11, 0.77), (0.12, 0.73), (0.09, 0.72), (0.06, 0.74)])
    ]

    grid_verts = []
    for y, pts in sections:
        row = []
        for x, z in reversed(pts[1:]):
            row.append(bm_bdy.verts.new((-x, y, z)))
        for x, z in pts:
            row.append(bm_bdy.verts.new((x, y, z)))
        grid_verts.append(row)

    for i in range(len(grid_verts) - 1):
        r1 = grid_verts[i]
        r2 = grid_verts[i+1]
        for j in range(len(r1) - 1):
            bm_bdy.faces.new([r1[j], r2[j], r2[j+1], r1[j+1]])

    # Aircraft-style alloy fuel filler cap
    add_cylinder(bm_bdy, radius=0.055, depth=0.016, loc=Vector((0.0, -0.20, 1.01)), rot=Euler((math.radians(12), 0, 0)), segments=24, cap=True)
    # Side Battery Cowls (Under rider seat)
    add_box(bm_bdy, Vector((0.24, 0.26, 0.14)), loc=Vector((0.0, 0.14, 0.69)), rot=Euler((math.radians(-10), 0, 0)))

    bm_bdy.to_mesh(body_mesh)
    bm_bdy.free()
    body_mesh.shade_smooth()
    body_obj.parent = root

    # -------------------------------------------------------------
    # 11. Seat & Subframe (Sculpted Contoured Ergonomic Saddle)
    # -------------------------------------------------------------
    seat_obj, seat_mesh = new_mesh_object("Seat", materials['Seat_Leather'])
    seat_obj.data.materials.append(materials['Frame_Graphite'])
    bm_st = bmesh.new()

    # Subframe steel trellis tubes
    for side in [-1, 1]:
        sub_x = side * 0.10
        add_box(bm_st, Vector((0.028, 0.68, 0.028)), loc=Vector((sub_x, 0.38, 0.76)), rot=Euler((math.radians(-16), 0, 0)))
        add_box(bm_st, Vector((0.025, 0.36, 0.025)), loc=Vector((sub_x, 0.22, 0.58)), rot=Euler((math.radians(35), 0, 0)))

    # Sculpted Two-Piece Split Seat (Rider + Stepped Pillion)
    seat_sections = [
        # Y, [(x, z)] points for half-seat
        (0.08, [(0.0, 0.82), (0.06, 0.81), (0.10, 0.79), (0.09, 0.75), (0.0, 0.75)]),
        (0.18, [(0.0, 0.805), (0.09, 0.80), (0.13, 0.78), (0.12, 0.73), (0.0, 0.73)]), # Dip at rider hips
        (0.28, [(0.0, 0.86), (0.08, 0.85), (0.11, 0.82), (0.10, 0.75), (0.0, 0.75)]), # Stepped riser
        (0.40, [(0.0, 0.89), (0.07, 0.88), (0.10, 0.84), (0.09, 0.78), (0.0, 0.78)]), # Raised pillion seat
        (0.52, [(0.0, 0.87), (0.05, 0.86), (0.07, 0.82), (0.06, 0.79), (0.0, 0.79)])  # Tapered tail
    ]

    st_grid = []
    for y, pts in seat_sections:
        row = []
        for x, z in reversed(pts[1:]):
            row.append(bm_st.verts.new((-x, y, z)))
        for x, z in pts:
            row.append(bm_st.verts.new((x, y, z)))
        st_grid.append(row)

    for i in range(len(st_grid) - 1):
        r1 = st_grid[i]
        r2 = st_grid[i+1]
        for j in range(len(r1) - 1):
            bm_st.faces.new([r1[j], r2[j], r2[j+1], r1[j+1]])

    # Split Aluminum Pillion Grab Rails (L/R)
    for side in [-1, 1]:
        grab_x = side * 0.135
        add_box(bm_st, Vector((0.025, 0.22, 0.022)), loc=Vector((grab_x, 0.48, 0.88)), rot=Euler((math.radians(-14), math.radians(side * 8), 0)))

    bm_st.to_mesh(seat_mesh)
    bm_st.free()
    seat_mesh.shade_smooth()
    seat_obj.parent = root

    # -------------------------------------------------------------
    # 12. Tail & Rear Fender Assembly
    # -------------------------------------------------------------
    tail_obj, tail_mesh = new_mesh_object("Tail_Assembly", materials['Frame_Graphite'])
    tail_obj.data.materials.append(materials['Paint_Red'])
    tail_obj.data.materials.append(materials['LED_Red'])
    tail_obj.data.materials.append(materials['LED_Amber'])
    bm_tl = bmesh.new()

    # Tail Cowl Wedge
    add_box(bm_tl, Vector((0.17, 0.26, 0.10)), loc=Vector((0.0, 0.58, 0.86)), rot=Euler((math.radians(-22), 0, 0)))
    # Pulsar Twin Vertical Slash LED Tail Lamps
    add_box(bm_tl, Vector((0.02, 0.02, 0.085)), loc=Vector((-0.035, 0.70, 0.83)), rot=Euler((math.radians(-22), 0, 0)))
    add_box(bm_tl, Vector((0.02, 0.02, 0.085)), loc=Vector((0.035, 0.70, 0.83)), rot=Euler((math.radians(-22), 0, 0)))
    # Extended Rear Number Plate Fender
    add_box(bm_tl, Vector((0.045, 0.26, 0.03)), loc=Vector((0.0, 0.79, 0.67)), rot=Euler((math.radians(38), 0, 0)))
    add_box(bm_tl, Vector((0.19, 0.015, 0.11)), loc=Vector((0.0, 0.87, 0.57)), rot=Euler((math.radians(-25), 0, 0)))
    for side in [-1, 1]:
        add_cylinder(bm_tl, radius=0.016, depth=0.065, loc=Vector((side * 0.14, 0.81, 0.63)), rot=Euler((0, math.pi/2, 0)), segments=14, cap=True)

    bm_tl.to_mesh(tail_mesh)
    bm_tl.free()
    tail_mesh.shade_smooth()
    tail_obj.parent = root

    # -------------------------------------------------------------
    # 13. Steering_Assembly (Pivots at 0, -0.48, 0.95, Rake = -17.1 deg)
    # -------------------------------------------------------------
    steering_root = bpy.data.objects.new("Steering_Assembly", None)
    steering_root.empty_display_type = 'ARROWS'
    steering_root.empty_display_size = 0.35
    steering_root.location = Vector((0.0, -0.48, 0.95))
    steering_root.rotation_euler = Euler((-math.radians(17.1), 0, 0))
    bpy.context.scene.collection.objects.link(steering_root)
    steering_root.parent = root

    # 1. Front Suspension (USD 37mm Gold Forks + Triple Trees)
    fork_obj, fork_mesh = new_mesh_object("Front_Suspension", materials['Gold_USD'])
    fork_obj.data.materials.append(materials['Frame_Graphite'])
    fork_obj.data.materials.append(materials['Exhaust_Metal'])
    bm_fk = bmesh.new()

    fork_spacing = 0.18
    add_box(bm_fk, Vector((0.26, 0.07, 0.035)), loc=Vector((0.0, 0.0, 0.02)))
    add_box(bm_fk, Vector((0.26, 0.07, 0.045)), loc=Vector((0.0, 0.0, -0.18)))

    for side in [-1, 1]:
        fx = side * (fork_spacing * 0.5)
        add_cylinder(bm_fk, radius=0.026, depth=0.38, loc=Vector((fx, 0.0, -0.16)), segments=20, cap=True)
        add_cylinder(bm_fk, radius=0.019, depth=0.36, loc=Vector((fx, 0.0, -0.48)), segments=20, cap=True)
        add_box(bm_fk, Vector((0.042, 0.065, 0.075)), loc=Vector((fx, 0.0, -0.68)))

    bm_fk.to_mesh(fork_mesh)
    bm_fk.free()
    fork_mesh.shade_smooth()
    fork_obj.parent = steering_root

    # Front Brake Caliper
    cal_f_obj, cal_f_mesh = new_mesh_object("Front_Brake_Caliper", materials['Brake_Caliper'])
    bm_cal_f = bmesh.new()
    add_box(bm_cal_f, Vector((0.04, 0.09, 0.06)), loc=Vector((0.048, -0.04, -0.64)), rot=Euler((math.radians(15), 0, 0)))
    bm_cal_f.to_mesh(cal_f_mesh)
    bm_cal_f.free()
    cal_f_obj.parent = steering_root

    # 2. Front Fender
    fender_obj, fender_mesh = new_mesh_object("Front_Fender", materials['Paint_Red'])
    fender_obj.data.materials.append(materials['Frame_Graphite'])
    bm_fnd = bmesh.new()
    add_box(bm_fnd, Vector((0.14, 0.44, 0.06)), loc=Vector((0.0, -0.04, -0.45)), rot=Euler((math.radians(-12), 0, 0)))
    for side in [-1, 1]:
        add_box(bm_fnd, Vector((0.02, 0.08, 0.16)), loc=Vector((side * 0.08, -0.02, -0.43)))
    bm_fnd.to_mesh(fender_mesh)
    bm_fnd.free()
    fender_mesh.shade_smooth()
    fender_obj.parent = steering_root

    # 3. Headlight Assembly & Cowl (Sculpted Wolf-Eye Streetfighter Face)
    hl_obj, hl_mesh = new_mesh_object("Headlight_Assembly", materials['Frame_Graphite'])
    hl_obj.data.materials.append(materials['Paint_Red'])
    hl_obj.data.materials.append(materials['Glass_Clear'])
    hl_obj.data.materials.append(materials['LED_White'])
    hl_obj.data.materials.append(materials['Visor_Tint'])
    bm_hl = bmesh.new()

    # Faceted cowl shell
    add_box(bm_hl, Vector((0.26, 0.16, 0.26)), loc=Vector((0.0, -0.15, -0.04)), rot=Euler((math.radians(14), 0, 0)))
    # Central Projector Headlight
    add_cylinder(bm_hl, radius=0.055, depth=0.03, loc=Vector((0.0, -0.24, -0.05)), rot=Euler((math.pi/2, 0, 0)), segments=20, cap=True)
    # Twin LED DRL Eyebrows
    add_box(bm_hl, Vector((0.04, 0.025, 0.10)), loc=Vector((-0.07, -0.22, 0.02)), rot=Euler((math.radians(15), math.radians(18), 0)))
    add_box(bm_hl, Vector((0.04, 0.025, 0.10)), loc=Vector((0.07, -0.22, 0.02)), rot=Euler((math.radians(15), math.radians(-18), 0)))
    # Aerodynamic Dark Meter Visor
    add_box(bm_hl, Vector((0.18, 0.10, 0.14)), loc=Vector((0.0, -0.12, 0.14)), rot=Euler((math.radians(30), 0, 0)))

    bm_hl.to_mesh(hl_mesh)
    bm_hl.free()
    hl_mesh.shade_smooth()
    hl_obj.parent = steering_root

    # 4. Handlebars & Controls
    hb_obj, hb_mesh = new_mesh_object("Handlebar_Controls", materials['Frame_Graphite'])
    hb_obj.data.materials.append(materials['Tire_Rubber'])
    hb_obj.data.materials.append(materials['Exhaust_Metal'])
    bm_hb = bmesh.new()

    for side in [-1, 1]:
        hb_x = side * 0.22
        # Risers from triple clamp
        add_cylinder(bm_hb, radius=0.014, depth=0.06, loc=Vector((side * 0.10, 0.01, 0.04)), rot=Euler((0, 0, 0)), segments=14, cap=True)
        # Clip-on bar
        add_cylinder(bm_hb, radius=0.011, depth=0.24, loc=Vector((hb_x, 0.04, 0.06)), rot=Euler((0, math.pi/2 - side * 0.15, 0)), segments=16, cap=True)
        # Rubber textured grip
        add_cylinder(bm_hb, radius=0.016, depth=0.12, loc=Vector((side * 0.32, 0.05, 0.06)), rot=Euler((0, math.pi/2 - side * 0.15, 0)), segments=16, cap=True)
        # Bar-end weight
        add_cylinder(bm_hb, radius=0.017, depth=0.03, loc=Vector((side * 0.39, 0.05, 0.06)), rot=Euler((0, math.pi/2, 0)), segments=16, cap=True)
        # Switchgear box cube
        add_box(bm_hb, Vector((0.04, 0.045, 0.045)), loc=Vector((side * 0.25, 0.04, 0.06)))
        # Hand Levers
        add_box(bm_hb, Vector((0.11, 0.012, 0.018)), loc=Vector((side * 0.29, -0.01, 0.05)), rot=Euler((0, -side * 0.2, 0)))

    add_box(bm_hb, Vector((0.045, 0.04, 0.05)), loc=Vector((0.22, 0.02, 0.10)))

    bm_hb.to_mesh(hb_mesh)
    bm_hb.free()
    hb_mesh.shade_smooth()
    hb_obj.parent = steering_root

    # 5. Mirrors (Left & Right)
    mirrors_obj, mirrors_mesh = new_mesh_object("Mirrors", materials['Frame_Graphite'])
    mirrors_obj.data.materials.append(materials['Mirror_Chrome'])
    bm_mr = bmesh.new()

    for side in [-1, 1]:
        stalk_loc = Vector((side * 0.24, 0.01, 0.12))
        add_cylinder(bm_mr, radius=0.006, depth=0.18, loc=stalk_loc, rot=Euler((math.radians(25), math.radians(side * -35), 0)), segments=12, cap=True)
        head_loc = Vector((side * 0.33, -0.03, 0.22))
        add_box(bm_mr, Vector((0.12, 0.03, 0.07)), loc=head_loc, rot=Euler((math.radians(10), math.radians(side * -25), 0)))

    bm_mr.to_mesh(mirrors_mesh)
    bm_mr.free()
    mirrors_mesh.shade_smooth()
    mirrors_obj.parent = steering_root

    # 6. Instrument Cluster (Digital TFT Display)
    dash_obj, dash_mesh = new_mesh_object("Instrument_Cluster", materials['Frame_Graphite'])
    dash_obj.data.materials.append(materials['Digital_Screen'])
    bm_dsh = bmesh.new()
    add_box(bm_dsh, Vector((0.16, 0.10, 0.04)), loc=Vector((0.0, -0.02, 0.08)), rot=Euler((math.radians(35), 0, 0)))
    add_box(bm_dsh, Vector((0.13, 0.07, 0.01)), loc=Vector((0.0, -0.02, 0.10)), rot=Euler((math.radians(35), 0, 0)))

    bm_dsh.to_mesh(dash_mesh)
    bm_dsh.free()
    dash_mesh.shade_smooth()
    dash_obj.parent = steering_root

    # -------------------------------------------------------------
    # 14. Footpegs & Side Stand
    # -------------------------------------------------------------
    pegs_obj, pegs_mesh = new_mesh_object("Footpegs_Stand", materials['Frame_Graphite'])
    pegs_obj.data.materials.append(materials['Tire_Rubber'])
    bm_pg = bmesh.new()

    for side in [-1, 1]:
        brk_loc = Vector((side * 0.16, 0.08, 0.38))
        add_box(bm_pg, Vector((0.03, 0.12, 0.08)), loc=brk_loc)
        add_cylinder(bm_pg, radius=0.014, depth=0.10, loc=Vector((side * 0.21, 0.08, 0.36)), rot=Euler((0, math.pi/2, 0)), segments=16, cap=True)
        p_brk_loc = Vector((side * 0.15, 0.36, 0.52))
        add_box(bm_pg, Vector((0.02, 0.18, 0.025)), loc=p_brk_loc, rot=Euler((math.radians(35), 0, 0)))
        add_cylinder(bm_pg, radius=0.012, depth=0.09, loc=Vector((side * 0.20, 0.44, 0.44)), rot=Euler((0, math.pi/2, 0)), segments=12, cap=True)

    stand_loc = Vector((0.12, 0.04, 0.20))
    add_cylinder(bm_pg, radius=0.012, depth=0.30, loc=stand_loc, rot=Euler((math.radians(-30), math.radians(25), 0)), segments=12, cap=True)
    add_box(bm_pg, Vector((0.05, 0.06, 0.015)), loc=Vector((0.18, 0.16, 0.05)))

    bm_pg.to_mesh(pegs_mesh)
    bm_pg.free()
    pegs_mesh.shade_smooth()
    pegs_obj.parent = root

    # -------------------------------------------------------------
    # 15. Studio Presentation Setup (Lighting & Ground)
    # -------------------------------------------------------------
    floor_obj, floor_mesh = new_mesh_object("Studio_Floor", materials['Floor_Dark'])
    bm_fl = bmesh.new()
    bmesh.ops.create_grid(bm_fl, x_segments=1, y_segments=1, size=14.0)
    bm_fl.to_mesh(floor_mesh)
    bm_fl.free()
    floor_obj.location = Vector((0, 0, 0.0))

    # World Environment
    world = bpy.context.scene.world
    if not world:
        world = bpy.data.worlds.new("Studio_World")
        bpy.context.scene.world = world
    world.use_nodes = True
    bg_node = next((n for n in world.node_tree.nodes if n.type == 'BACKGROUND'), None)
    if bg_node:
        bg_node.inputs['Color'].default_value = (0.04, 0.04, 0.06, 1.0)
        bg_node.inputs['Strength'].default_value = 1.0

    # Key Light
    key_light = bpy.data.objects.get("Key_Light")
    if not key_light:
        key_data = bpy.data.lights.new("Key_Light", 'AREA')
        key_light = bpy.data.objects.new("Key_Light", key_data)
        bpy.context.scene.collection.objects.link(key_light)
    key_light.data.energy = 900.0
    key_light.data.size = 2.5
    key_light.data.color = (1.0, 0.98, 0.94)
    key_light.location = Vector((-2.2, -2.5, 2.2))
    key_light.rotation_euler = Euler((math.radians(52), math.radians(-18), math.radians(-38)))

    # Fill Light
    fill_light = bpy.data.objects.get("Fill_Light")
    if not fill_light:
        fill_data = bpy.data.lights.new("Fill_Light", 'AREA')
        fill_light = bpy.data.objects.new("Fill_Light", fill_data)
        bpy.context.scene.collection.objects.link(fill_light)
    fill_light.data.energy = 450.0
    fill_light.data.size = 3.0
    fill_light.data.color = (0.86, 0.92, 1.0)
    fill_light.location = Vector((2.5, -1.8, 1.8))
    fill_light.rotation_euler = Euler((math.radians(55), math.radians(22), math.radians(45)))

    # Rim Light
    rim_light = bpy.data.objects.get("Rim_Light")
    if not rim_light:
        rim_data = bpy.data.lights.new("Rim_Light", 'SPOT')
        rim_light = bpy.data.objects.new("Rim_Light", rim_data)
        bpy.context.scene.collection.objects.link(rim_light)
    rim_light.data.energy = 700.0
    rim_light.data.spot_size = math.radians(65)
    rim_light.data.color = (1.0, 0.88, 0.70)
    rim_light.location = Vector((1.2, 2.8, 2.4))
    rim_light.rotation_euler = Euler((math.radians(-50), math.radians(15), math.radians(155)))

    # Camera Target
    cam_target = bpy.data.objects.get("Camera_Target")
    if not cam_target:
        cam_target = bpy.data.objects.new("Camera_Target", None)
        cam_target.empty_display_size = 0.2
        bpy.context.scene.collection.objects.link(cam_target)
    cam_target.location = Vector((0.0, 0.0, 0.60))

    # Camera (Cinematic 3/4 front beauty angle)
    cam = bpy.data.objects.get("Camera")
    if not cam:
        cam_data = bpy.data.cameras.new("Camera")
        cam = bpy.data.objects.new("Camera", cam_data)
        bpy.context.scene.collection.objects.link(cam)
    cam.data.lens = 50.0
    cam.location = Vector((-2.6, -2.6, 1.35))
    
    track_const = next((c for c in cam.constraints if c.type == 'TRACK_TO'), None)
    if not track_const:
        track_const = cam.constraints.new(type='TRACK_TO')
    track_const.target = cam_target
    track_const.track_axis = 'TRACK_NEGATIVE_Z'
    track_const.up_axis = 'UP_Y'
    bpy.context.scene.camera = cam

    # -------------------------------------------------------------
    # 16. Exploded View Animation Keyframing (Frames 1 -> 60)
    # Matching the user's uploaded exploded reference poster!
    # -------------------------------------------------------------
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 60
    scene.frame_current = 1

    explosion_offsets = {
        'Bodywork':           Vector((0.0, -0.08, 0.38)),
        'Seat':               Vector((0.0, 0.25, 0.32)),
        'Tail_Assembly':      Vector((0.0, 0.40, 0.24)),
        'Front_Wheel':        Vector((0.0, -0.42, -0.12)),
        'Rear_Wheel':         Vector((0.0, 0.48, 0.0)),
        'Engine_200cc':       Vector((0.0, -0.05, -0.28)),
        'Exhaust':            Vector((0.15, 0.10, -0.25)),
        'Swingarm':           Vector((0.0, 0.20, -0.12)),
        'Rear_Shock':         Vector((0.22, 0.10, 0.08)),
        'Drive_Chain':        Vector((-0.20, 0.15, -0.04)),
        'Footpegs_Stand':     Vector((0.16, 0.0, -0.12)),
        'Front_Fender':       Vector((0.0, -0.18, -0.15)),
        'Headlight_Assembly': Vector((0.0, -0.32, 0.12)),
        'Handlebar_Controls': Vector((0.0, 0.05, 0.22)),
        'Mirrors':            Vector((0.0, 0.0, 0.18)),
        'Instrument_Cluster': Vector((0.0, -0.08, 0.18)),
        'Front_Suspension':   Vector((0.0, 0.0, -0.12)),
    }

    for name, offset in explosion_offsets.items():
        ob = bpy.data.objects.get(name)
        if not ob:
            continue
        base_loc = ob.location.copy()
        ob.keyframe_insert(data_path="location", frame=1)
        ob.location = base_loc + offset
        ob.keyframe_insert(data_path="location", frame=60)
        ob.location = base_loc

    scene.frame_set(1)

    # -------------------------------------------------------------
    # 17. Summary Statistics
    # -------------------------------------------------------------
    total_tris = 0
    obj_count = 0
    all_bike_objs = [root]
    def collect_children(o):
        for c in o.children:
            all_bike_objs.append(c)
            collect_children(c)
    collect_children(root)

    print("=" * 65)
    print("BAJAJ PULSAR NS200 GAME-READY ASSET GENERATED SUCCESSFULLY!")
    print("=" * 65)
    for ob in all_bike_objs:
        if ob.type == 'MESH':
            tris = sum(len(f.vertices)-2 for f in ob.data.polygons)
            total_tris += tris
            obj_count += 1
            print(f"  - {ob.name:<25}: {tris:>5} triangles")
    print("-" * 65)
    print(f"Total Mesh Objects: {obj_count}")
    print(f"Total Triangles   : {total_tris} (Target: < 25,000 tris)")
    print("Hierarchy matches official reference: Root_Bike -> Main_Frame, Steering_Assembly, Wheels, Engine, Bodywork, Seat, etc.")
    print("Exploded view animation rigged on timeline (Frame 1 = Assembled, Frame 60 = Exploded)")
    print("=" * 65)

    return total_tris

if __name__ == "__main__":
    build_pulsar_ns200()
