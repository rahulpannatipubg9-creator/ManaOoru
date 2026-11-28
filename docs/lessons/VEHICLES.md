# Vehicles: lessons

Code: `scripts/vehicle/` (`vehicle_entry.gd` for getting in and out and the seat), `scripts/main.gd`
(who controls what), vehicle scenes in `scenes/vehicles/`. Physics background: `docs/PHYSICS_OVERHAUL.md`.

## Adding a new vehicle

1. Measure the driver's **hip point on the seat cushion** and the **heel point at the pedals** in the car's own
   space (raycast the body mesh) and add them to `SEATS` in `vehicle_entry.gd`, or give the car `seat_hip` /
   `pedal_point`. Note which side the wheel is on (the Thar is right-hand drive, x −0.36; the Porsche is
   left-hand drive, x +0.32).
2. If the car has a modelled wheel, give it `left_hand_grip` / `right_hand_grip`; otherwise the hands go to a
   default wheel 0.40 m above and 0.42 m ahead of the hips.
3. Get in and render the driver from both sides and the front (see [TESTING_AND_TOOLS.md](TESTING_AND_TOOLS.md)):
   nothing may poke through the roof, doors or floor.
4. Run `vehicle_entry_regression` and `movement_regression`.

## Entries

### Bicycle front wheel parented with a stale parent transform (2026-11-29)
- **Symptom:** The first `indian_roadster_bicycle` build had its front wheel floating 0.35 m ahead of the fork and 0.8 m up.
- **Cause:** The Blender script parented `Front_Wheel` to `Steering_Assembly` and set `location = axle - parent.matrix_world.translation` in the same script. `matrix_world` is not refreshed until `view_layer.update()`, so it read (0, 0, 0) and the offset was applied twice. This repeats the GT 650 `fw.parent = steer_root` mistake below.
- **Rule:** After parenting in a script, call `bpy.context.view_layer.update()`, reset `matrix_parent_inverse`, and set `child.location = parent.matrix_world.inverted() @ world_axle`. Then print every part's world origin before you bake or export.
- **Check:** Spin each wheel 180° and steer 30° in Godot (scratch check on the imported GLB). The wheel's centre must not move, and its bottom must stay at y = 0.

### Desktop vehicle loading caused memory pressure and driving hitches (2026-11-14)

- **Cause:** Startup instantiated parked cars in distant districts, keeping their meshes and textures in memory. Ambient traffic could also load a model synchronously when a vehicle spawned or changed type.
- **Rule:** On the Mac, request distant parked cars as the player approaches and unload untouched cars after leaving the district. Start with the immediate parking area, request more cars before they enter their draw range, and cap ambient traffic at eight on the Mac. Keep driven or moved vehicles registered. Load ambient models in the background and reuse pooled traffic of the same type. Compare render frame times and memory on the same route.

### Continental GT 650 straight-line and camera stability (2026-11-13)

- **Cause:** The chase view started off-axis on entry, then followed lateral velocity and added roll and shake. The bike could keep yawing briefly after a steering tap or bump.
- **Rule:** Align the GT 650 chase camera on entry, follow chassis heading with a level horizon, and damp uncommanded yaw only while grounded and steering is released. Check steering taps in both directions and a yaw disturbance on a straight run.

### Continental GT 650 banking and pushback (2026-11-13)

- **Cause:** The bike inherited suspension probes that banked with the chassis, moving their contact points sideways during turns. The car drivetrain also used the same negative throttle for braking and selecting reverse.
- **Rule:** Keep the motorcycle's suspension axis independent of roll while preserving pitch. Test signed heading and bank for both directions and recovery after releasing steering. A held brake must stay a brake after stopping. A fresh backward input from rest can provide walking-speed pushback without selecting reverse gear.

### Continental GT 650 launch and steering (2026-11-13)

- **Cause:** Full keyboard throttle and car-style steering lock made the light motorcycle surge and scrub speed in turns.
- **Rule:** Ramp the throttle on launch and limit drive force for the GT 650. Scale its steering lock against expected cornering acceleration so slow turns stay tight and faster turns stay stable. Check with sustained throttle, full steering, and braking in the playable district.

### Continental GT 650 needed a rideable scene (2026-11-13)

- **Cause:** The district placement loaded the GLB as a static prop, so the bike never entered the vehicle roster.
- **Rule:** Use a drivable scene for playable motorcycles. Bind the wheel and steering nodes using their Godot import names, retain the assembled chassis, and disable the donor's exploded-view clips in gameplay. Verify mounting, accelerating, steering, braking, and dismounting from the actual district spawn.

### In-House Royal Enfield Continental GT 650 Cafe Racer Game-Ready Asset & Exploded View Rigging (2026-11-10)
- **Symptom:** User requested game-ready 3D model and interactive exploded-view rig for the Royal Enfield Continental GT 650 (BS-IV / 2018–2020) based on official technical exploded-view blueprint reference pack (`media_1794259663372_c5641081.jpg`).
- **Cause:** Initial generation had two subtle rigging gotchas: (1) Setting `fw.parent = steer_root` without resetting local coordinates caused compound transform offsets, projecting the front wheel 1.2 m forward and 1.5 m in the air; (2) In Blender coordinate conventions where $-Y$ is forward and $+Z$ is up, positive Euler X rotation causes the fork to rake backward towards the engine. The steering axis requires a negative rake angle ($-26.5^\circ$) to pitch the fork stanchions forward directly into the front axle `(0.0, -0.699, 0.330)`.
- **Rule:** Author authentic café racer motorcycles with strict adherence to factory orthographics and technical exploded diagrams:
  1. **Proportions**: Length 2,122 mm ($2.122$ m), width 780 mm, height 1,065 mm, wheelbase 1,398 mm ($1.398$ m), seat height 804 mm, ground clearance 174 mm.
  2. **Chassis & Engine**: Twin-cradle tubular steel chassis with dual downtubes, swingarm cross-brace, subframe rear loop, and 648cc parallel-twin engine with 12° forward cant, 8 stacked horizontal cooling fins per cylinder, polished aluminum alternator and clutch covers, spark plugs with HT leads, and front-mounted oil cooler with braided lines.
  3. **Wheels & Brakes**: 18-inch cross-laced wire spoked wheels (36 spokes) with hollow road tires; front 320mm floating disc rotor with 12 ventilation relief holes + black ByBre caliper; rear 240mm disc rotor with caliper; rear 42T drive sprocket and chain guard. Front and rear wheels parented to `Root_GT650` at exact axle coordinates.
  4. **Body & Ergonomics**: Elongated 12.5 L café racer fuel tank with sculpted knee recesses and Monza flip-up chrome cap; Rocker Red finish with central cream-white racing stripe; ribbed tuck-and-roll black leather seat with aerodynamic Rocker Red rear cowl hump and white racing stripe; clip-on handlebars below the top triple clamp with round bar-end mirrors, 7-inch round chrome headlight, and twin round chrome speedometer/tachometer gauges.
  5. **Exhaust**: Symmetrical twin sweeping chrome headers into upswept megaphone mufflers with reverse-cone tips and slotted chrome heat shields, terminating beside the rear wheel.
  6. **Rear Suspension**: Dual gas-charged rear shocks with gold progressive coil springs and gold piggyback reservoir canisters.
  7. **Interactive Exploded Rig**: Timeline frames 1–60 rigged with linear technical exploded-view keyframes along sub-assembly axes, with Frame 1 as the default assembled resting state. Maintain mobile budget $\le 12,000$ triangles, $\le 350$ KB GLB.
- **Check:** `assets/models/vehicles/royal_enfield_continental_gt650/continental_gt650.glb` weighs 329.9 KB with 11,716 triangles across 13 modular mesh nodes. Passes `tests/movement_regression.gd`.

### In-House 144 FPS Hero Glamour FI (2017) Game-Ready Asset & Exploded View Rigging (2026-11-10)
- **Symptom:** User requested full blueprint-accurate detailing redesign for the 2017 Hero Glamour FI (125 cc) game asset based on factory reference pack blueprints (`media_1794256599953_1ca4ba56.jpg`), requiring strict dimensional fidelity, micro-mechanical components, authentic PBR materials, and interactive exploded-view animation.
- **Cause:** Prototype assets lacked factory blueprint proportions (wheelbase was approximate, front mudguard arc was misaligned in fork space, and front cowl was blocky). High-fidelity vehicles require exact factory dimensions: wheelbase 1,290 mm ($1.290$ m), length 2,045 mm, width 760 mm, height 1,075 mm, ground clearance 159 mm, and seat height 790 mm.
- **Rule:** Author game-ready motorcycles with clean hierarchical separation under `Root_Glamour_FI` (16 modular nodes):
  1. **Frame & Chassis**: Diamond tubular steel frame with backbone, downtube, and dual lower cradle rails, gusset plates, disc horn, and swingarm pivot bushings.
  2. **18" 5-Spoke Split Star Alloys**: Radial split star geometry with hollow-tread tires, front 240mm ventilated disc rotor with perimeter cooling drill holes + gold twin-piston caliper + hydraulic banjo line, and rear 130mm drum brake hub with torque arm and 42T sprocket.
  3. **124.7 cc Vertical FI Engine**: Crankcase with embossed Hero alternator cover, starter motor, right clutch cover with oil sight glass, 8 silver-edged cooling fins on upright cylinder, cylinder head with forward-angled spark plug & HT lead, Keihin electronic fuel injection throttle body with rubber intake manifold, chrome kickstarter, and dual-ended toe-heel shifter.
  4. **Exhaust System**: Polished header pipe with O2 lambda sensor, upswept matte black muffler canister, and two-tone satin silver heat shield with aerodynamic cooling slots and Allen bolts.
  5. **Bodywork & Tank**: 12.5 L muscular sculpted fuel tank in Candy Techno Blue Metallic with silver lightning graphics, 3D front air shrouds with black intake scoops, flush aircraft alloy filler cap with 6 perimeter Allen bolts, and sporty gloss black side panels.
  6. **Steering & Aerodynamic Cowl**: Telescopic forks with chrome stanchions and aluminum sliders, parametric front mudguard smoothly wrapping over the tire crown ($\alpha \in [-68^\circ, +52^\circ]$), sculpted wedge front cowl with trapezoidal multi-reflector headlamp, smoked mini-visor with chrome screws, flexible rubber stalk turn indicators, handlebars with switchgear and master cylinder, and digital-analog instrument console.
  7. **Dual Stepped Seat & Rear Assembly**: Stepped saddle with red sport piping, 2-piece split aero pillion grab rail in Techno Blue metallic, upswept tail cowl with dual LED taillight, mudguard extender, and 5-step adjustable rear hydraulic shocks with red progressive coils.
  8. **Animation**: Timeline frames 1–60 rigged with linear exploded-view keyframes along mechanical axes matching the reference pack diagram.
  Budget: $\le 12,000$ triangles, $\le 350$ KB GLB.
- **Check:** `assets/models/vehicles/hero_glamour_fi_2017/hero_glamour_fi_2017.glb` weighs 336.7 KB with 11,688 triangles across 16 modular nodes; passes `tests/movement_regression.gd`.

### In-House 144 FPS Hero Honda CD100 (1998) Game-Ready Asset & Exploded View Rigging (2026-11-10)
- **Symptom:** Needed an authentic, lightweight 1998 Hero Honda CD100 commuter motorcycle matching technical exploded-view reference specifications with distinct modular assemblies, 18-inch cross-laced chrome spoked wheels, horizontal sloper 4-stroke engine, and mobile-ready polygon budgets.
- **Cause:** Commuter motorcycles require specialized structural detailing: single-cradle tubular steel chassis, horizontal forward-slanted ($14^\circ$) 97.2cc cylinder head with Keihin carburetor and kickstarter, rolled-edge chrome wheel hoops with ribbed aluminum drum brake hubs, fully enclosed black sheet-metal chain case, stamped crowned mudguards with tubular stays, and a chrome luggage rack extending behind the flat vinyl dual bench seat.
- **Rule:** Author game-ready commuter motorcycles with clean hierarchical separation under `Root_CD100` (`CD_Frame_Chassis`, `CD_Engine_97cc`, `CD_Fuel_Tank`, `CD_Seat_Carrier`, `CD_Front_Wheel`, `CD_Rear_Wheel`, `CD_Front_Forks`, `CD_Handlebar_Controls`, `CD_Headlamp_Assembly`, `CD_Instrument_Cluster`, `CD_Fenders_Tail`, `CD_Chain_Case`, `CD_Rear_Shocks`, `CD_Swingarm`, `CD_Footpegs_Stands`, `CD_Side_Covers`, `CD_Exhaust_System`). Use point-to-point mathematical tube generation (`to_track_quat('Z', 'X')`) to prevent Euler tilt distortion, stamped U-profile crowned arcs for mudguards with proper outward normal orientation, and explicit face material indexing on bmesh primitives. Maintain budget $\le 10,000$ triangles, $\le 300$ KB GLB. Keyframe timeline frames 1–60 with linear technical exploded-view displacements along mechanical axes.
- **Check:** `assets/models/vehicles/hero_honda_cd100/hero_honda_cd100.glb` weighs 276.8 KB with 9,898 triangles across 17 modular mesh nodes; passes `tests/movement_regression.gd`.

### In-House 144 FPS Bajaj Pulsar NS200 Game-Ready Asset & Exploded View Rigging (2026-11-10)
- **Symptom:** Needed an authentic, lightweight Indian streetfighter motorcycle (Bajaj Pulsar NS200) matching technical game-asset exploded view reference specifications with separate movable parts, clean pivots, and strict mobile polygon budgets.
- **Cause:** Previous downloaded third-party bikes were either monolithic high-poly scans (>150k tris), lacked USD gold fork stanchions and rear Nitrox monoshock articulation, or had misaligned wheel spokes and inverted rake angles.
- **Rule:** Author game-ready motorcycles with clean hierarchical grouping under `Root_Bike` (`Main_Frame`, `Steering_Assembly`, `Front_Wheel`, `Rear_Wheel`, `Swingarm`, `Rear_Shock`, `Engine_200cc`, `Exhaust`, `Bodywork`, `Seat`, `Tail_Assembly`). Ensure hollow tires with rounded crown road tread, 10-spoke split star alloys with radial orientation via `to_track_quat('Z', 'X')`, USD 37mm gold inverted forks with negative rake angle ($-17.1^\circ$) targeting front axle `(0, -0.68, 0.30)`, 3D helical Nitrox monoshock, and underbelly exhaust routing. Budget: $\le 8,500$ triangles, $\le 200$ KB GLB. Rig timeline frames 1–60 with interactive exploded view animation for technical asset inspections.
- **Check:** `assets/models/vehicles/bajaj_pulsar_ns200/pulsar_ns200.glb` weighs 193 KB with 8,028 triangles across 20 mesh nodes; passes `tests/movement_regression.gd`.

### Porsche-only Android roster (2026-11-09)
- **Rule:** Keep the Porsche in the shared game scene and load the other starter vehicles on desktop. Verify the Android world, standalone Chowrastha, and bridge showcase each expose the Porsche and do not request desktop-only assets.

### Vehicles excluded from Android also need runtime guards (2026-11-09)
- **Cause:** Shared scenes and scripts loaded the tuk-tuk and bus at startup, even if Android excluded the model files.
- **Rule:** Load platform-specific vehicles from their guarded spawn paths. Filter Android traffic profiles, placements, and bus menu actions before they can request an excluded model. Smoke-test the standalone Chowrastha scene with mobile features enabled. Its shared HUD queries the optional city systems even in free roam.

### Android shipped duplicate vehicle textures and inactive models (2026-11-09)
- **Cause:** Rigged and static vehicle imports often produced identical texture files. The all-resources export also included models whose placements could never load on Android.
- **Rule:** Exclude inactive Android models by name. Load drivable scenes directly so their placements work when the unused donor GLB is excluded. Android presets also exclude distant placements that the mobile loader skips. Run `tools/deduplicate_android_vehicle_textures.py` after APK export, then align and sign the resulting APK. The tool redirects import paths only when the packed texture bytes match.

### Validate the pull-away path from a parking spot (2026-11-09)

- **Symptom:** The KTM spawned upright and could be mounted, but its front wheel was against a concrete barrier.
- **Rule:** Check the vehicle's forward clearance against live world colliders, including roadside props. Verify it can pull away under throttle in the full district.

### In-house 144 FPS Curved Passenger Auto Rickshaw (`telangana_auto_rickshaw`) (2026-11-04)
- **Symptom:** The legacy imported auto-rickshaw GLB (`gdk_tuk_tuk.glb`) weighed 12 MB with generic styling, while simple initial box blockouts lacked the authentic curved automotive stamped sheet metal, tailored canvas canopy, and front bull-bar seen on Telangana auto-rickshaws.
- **Cause:** Disconnect between rapid box prototyping and production-grade vehicle curvature, plus uncompressed legacy mesh data.
- **Rule:** Author game-ready vehicles using curved subdivision topology with low-poly budgets (<3,500 tris, <200 KB GLB), separated wheel/steering nodes (`Rin`, `Rin_001`, `DriverHandlebar`), tailored canvas top with rolled rain curtains, double-tier tubular bull-bar, and authentic passenger U-door cutouts with fare meter.
- **Check:** `assets/models/vehicles/telangana_auto_rickshaw/telangana_auto_rickshaw.glb` weighs 145.65 KB with 2,732 triangles, 41 custom assets spawned, and passes `tests/movement_regression.gd`.

### Auto Rickshaw Wheel Pivot Centering, Mesh Decoupling & Orbital Flip Prevention (2026-11-04)
- **Symptom:** When rolling forward or animating a U-turn, the wheels did not rotate in a fixed position on their axles. Instead, they swung in a 1.22-meter radius orbital arc over and through the vehicle body, plunging -1.51m underground and swapping/interchanging front and back positions on every half turn ($180^\circ$). Furthermore, the front headlight, mudguard, and suspension springs somersaulted upside-down in continuous cartwheels.
- **Cause:**
  1. `Rin` and `Rin_001` had their object origins left at vehicle origin `(0.0, 0.0, 0.0)`, while their mesh vertices were modeled at front axle `Y = +1.204, Z = 0.245` and rear axle `Y = -0.98, Z = 0.245`. When rotation was applied around the $X$-axis, the vertices orbited around `(0, 0, 0)`: at $180^\circ$, $+1.204$ flipped to $-1.204$ and $-0.98$ flipped to $+0.98$, swapping the front and rear wheels.
  2. `Rin` contained 12 mesh islands, bundling the front mudguard, headlight casing, reflector lens, suspension strut, and coil springs into the rolling wheel object.
  3. `Rin_001` bundled the static rear axle tube and differential gearbox casing into the rolling rear wheels.
- **Rule:**
  1. All rotating wheel meshes must have their local vertices strictly centered at `(0, 0, 0)` with the object origin placed at the exact axle coordinates (`(0.0, 1.204, 0.245)` for front, `(0.0, -0.98, 0.245)` for rear).
  2. Wheel nodes must contain **only** rotating components (tyre, rim, hub drum). Non-rotating or steering-only components (headlight, fender, suspension strut, static axle tube) must be part of `Body` or a dedicated steering fork that yaws around $Z$ without rolling around $X$.
- **Check:** In Blender and Godot, verify that across all animation frames and physics spins, wheel center coordinates remain fixed (`Wheelbase = 2.184m`, `Rin Z = 0.245m`, `Rin_001 Z = 0.245m`) and headlight height remains upright at `Z = 0.301m` with zero orbital displacement. Passes `tests/movement_regression.gd`.


### Android export omitted vehicle textures required at startup (2026-11-09)
- **Symptom:** The exported game failed to preload the TGSRTC bus and Avenger even though the source project booted.
- **Cause:** The image wildcards in `export_presets.cfg` excluded external textures used by imported GLB scenes.
- **Rule:** Check imported scene dependencies before excluding model images. Smoke-test an exported game pack as well as the source project.

### Benglooru Driving Feel, Camera Dynamics, Tire Visual Feedback & APK Diet (2026-11-04)
- **Symptom:** Driving felt sluggish, floaty, and detached compared to Benglooru (`benglooru.com`). Severe understeer at speed, bounciness, horizon-locked sterile camera, zero tire smoke or traction feedback, and APK size was over 1 GB with heavy VRAM pressure on mobile.
- **Cause:** 
  1. `camera_controller.gd` deliberately eliminated all chassis roll and bump vibrations (`_apply_orbit_rotation`), disconnecting the player from road speed and asphalt texture.
  2. `rigid_vehicle.gd` locked out 75% of steering lock at speed (`high_speed_steer_share = 0.25`), steer rate was slow (`2.5 rad/s`), and suspension was underdamped (`damping_ratio = 0.45`), causing cars to bounce and float like boats on waves.
  3. `vehicle_effects.gd` had no tire smoke or traction feedback during normal driving (only damage fire below 35% HP).
  4. Hundreds of unreferenced loose duplicate vehicle textures, raw 4K debris textures, and prototype character folders (`player_character*`, `player_v2*`, `references/`) were packed into the export, bloating APK to 1.04 GB.
- **Rule:** 
  1. In `camera_controller.gd`, add dynamic high-frequency road rumble micro-vibration above 45 km/h, cornering roll tilt leaning the camera into turns based on yaw rate, and acceleration FOV widening with spring-arm extension.
  2. In `rigid_vehicle.gd`, maintain responsive high-speed steering authority (`high_speed_steer_share = 0.42`), sharp turn-in (`steer_rate = 3.8 rad/s`), immediate wheel return (`steer_return_rate = 6.0 rad/s`), planted suspension damping (`damping_ratio = 0.68`), and crisp tire bite (`tyre_cornering_stiffness = 18.0`). Apply matching responsive tiers across bus, tuk-tuk, and motorcycles.
  3. In `vehicle_effects.gd`, emit dynamic unshaded billboarded tire smoke puffs whenever `tyre_slip > 0.16`.
  4. Exclude verified unused vehicle textures and legacy prototype character assets, reducing APK down to ~477 MB. Enable FSR/Bilinear 3D viewport scaling (`scaling_3d_scale = 0.65`) for 120 FPS / 144 FPS stability.
- **Check:** `tests/test_vehicle_button_controls.gd`, `tests/hud_states_regression.gd`, `tests/movement_regression.gd`, and headless Godot export verification.

### PUBG/BGMI Vehicle Button Driving Controls & Mobile Texture Pipeline (2026-11-04)
- **Symptom:** Driving ground vehicles on mobile touchscreens relied on the on-foot floating joystick, which lacked discrete tactile steering and forward/reverse response. Players requested the familiar two-cluster "Button Controls" setup (vertical Forward/Back and horizontal Steer Left/Right) with a swap toggle. Furthermore, the APK had grown to 1.3 GB, exceeding mobile bandwidth targets, and default refresh was capped at 60 FPS despite 120Hz/144Hz displays.
- **Cause:** 
  1. `hud.gd` routed vehicle driving through `FloatingJoystick` instead of dedicated directional buttons.
  2. Asset directories contained loose extracted uncompressed PNG/JPG files leftover from asset acquisition, which Godot imported losslessly into `.godot/imported/` despite the active `.glb` models already embedding their textures or having duplicate 63MB non-mobile models like `gdk_panipuri_cart.glb` and duplicate rig GLBs.
  3. `graphics_settings.gd` clamped mobile FPS options to 60 FPS.
- **Rule:** 
  1. Ground vehicles switch `TouchControls` to discrete `DriveForward`, `DriveBack`, `DriveLeft`, and `DriveRight` buttons, hiding `JoystickBase`. Multi-touch and swipe transitions between Forward/Back and Left/Right must be supported via touch/drag zone bounding boxes, while respecting the "Swap left and right controls" preference and custom layout overrides.
  2. For mobile exports, purge unreferenced GLBs and exclude duplicate loose textures, maintaining external textures only when declared as direct scene dependencies (`ResourceLoader.get_dependencies`).
  3. Detect display refresh rate using `DisplayServer.screen_get_refresh_rate()` and provide 120 FPS / 144 FPS tiers.
- **Check:** `tests/test_vehicle_button_controls.gd`, `tests/hud_states_regression.gd`, `tests/hud_custom_layout_regression.gd`, `tests/movement_regression.gd`, and live validation on Xiaomi Pad 7.

### Traffic Vehicle Ground Pinning, Auto Rickshaw Bounds, Motorcycle Wheels & Flyover Corridor (2026-11-03)
- **Symptom:** Auto-rickshaws were seen hovering 1.5m in mid-air over crossroads, floating alongside the flyover ramp, and colliding with procedural vehicles. Royal Enfield and Avenger motorcycles appeared empty without riders, and their wheels were rolling backwards and wobbling eccentrically. Giant clipping slabs trapped vehicles near the bridge.
- **Cause:** 
  1. In `traffic_vehicle.gd`, `CharacterBody3D.move_and_slide()` with 3D velocity pushed bodies upward when colliding with other traffic boxes or curbs; once elevated, downward velocity collided with underlying bodies, leaving vehicles suspended in mid-air.
  2. Auto rickshaw collision width was set to 1.8m (like a large car) instead of 1.3m, causing frequent overlaps with adjacent lanes.
  3. Motorcycle wheels had a -0.021m eccentric offset in `_mount_bullet_wheels`, and were rotated with `-step / radius` (backwards). Bajaj Avenger Cruise had no rider instantiated.
  4. In `ramagundam_flyover_builder.gd`, `deck_height_at()` had a 9.5m distance cutoff. Lateral lane offsets (10m–14m) caused lanes to return `-INF`, plunging lanes 6m down to ground terrain and catapulting vehicles into the air. OSM way 817699105 duplicated ground road directly under the rising flyover ramp.
- **Rule:** Traffic vehicles are lane-followers: zero out vertical velocity and clamp `global_position.y = target.y` every physics tick. Size auto-rickshaw collision bounds to 1.3m width x 1.4m height. Wheel meshes must be centered (`Vector3.ZERO`) on their rotation pivots and rolled forward (`+step / radius`). All motorcycles must call `_build_bike_rider()`. Flyover `deck_height_at()` must maintain a wide search tolerance (24.5m) to safely cover all multi-lane lateral offsets.
- **Check:** `tests/movement_regression.gd`, `tests/scratch_check_active_traffic.gd`, `tests/scratch_check_flyover_lanes.gd`.
- **Symptom:** Auto-rickshaws and ambient cars were floating in mid-air. Near the flyover, cars floated 6.5m alongside the ramp. Everywhere else on the map, auto-rickshaws hovered 1.4m above the ground with orange occupant boxes hanging underneath. Ambient Royal Enfield Bullet motorcycles were driving empty without a rider, and their wheels were tumbling and wobbling erratically like spinning plates.
- **Cause:** Two separate height defects: (1) In `traffic_lane_builder.gd`, `world.flyover_height_at(point, height)` was applied indiscriminately to all roads within 9.5m of the flyover path without checking if the road was a bridge (`road.get("structure") == "bridge"`). (2) In `traffic_vehicle.gd`, `tuk_tuk.position.y = 1.40` was hardcoded under the false assumption that `gdk_tuk_tuk.glb` was centered vertically around 0, when in reality its tyre contact patch is already at ground level (`Y = -0.04m`), lifting the vehicle 1.4m into the air and dropping driver/passenger nodes to `y = -0.42` below the chassis. (3) In `traffic_vehicle.gd`, `_build_bike_rider()` was never called during motorcycle visual instantiation, and `FrontWheelMesh`/`RearWheelMesh` (which have their cylinder axis on local Y) were added with flat orientation and rotated along X (`wheel.rotate_x`) instead of being mounted to wheel pivots with `rot.z = PI * 0.5` and rotated along local UP (`wheel.rotate_object_local(Vector3.UP, -step / radius)`).
- **Rule:** Never apply bridge/overpass deck height to road lanes unless the road is explicitly tagged with `road.get("structure") == "bridge"`. Never hardcode vertical offsets on imported GLB vehicles without measuring the actual tyre contact patch (`mesh.get_aabb()`); `gdk_tuk_tuk.glb` tyres rest on Y=0 so `tuk_tuk.position.y` must remain `0.04m`, with occupants seated inside (`y = 0.58m`). All vehicle wheel meshes whose cylinder axis is oriented on Y must be parented to pivots rotated by `PI * 0.5` around Z, and rolled along `Vector3.UP` in object-local space. All ambient two-wheelers must instantiate their designated rider (`_build_bike_rider()`). Ambient traffic vehicles monitor `_stuck_timer`: if stopped for > 8s when not at a red signal, they recycle via `set_active(false)` to prevent queue gridlock.
- **Check:** `tests/test_traffic_lane_heights.gd`, `tests/test_ganga_nagar_bridge_and_clearance.gd`, `tests/test_ramagundam_flyover.gd`, `tests/bullet_motorcycle_regression.gd`, and `tests/movement_regression.gd`.

### A helicopter parked in mid-air stayed in the sky (2026-10-30)
- **Symptom:** dying in flight, or a match starting in flight, left the helicopter frozen in the air, out of reach.
- **Cause:** `helicopter.gd set_driving_enabled(false)` always freezes the body where it is.
- **Rule:** parking a craft with no ground under its skids sends it to `_safe_landing`.
- **Check:** `save_and_feedback_regression`.

### A wrecked helicopter kept a stale exit prompt (2026-10-30)
- **Symptom:** after a wreck the prompt stayed on "LAND TO EXIT" even on the ground, and a wreck falling out of the world was never recovered.
- **Cause:** `helicopter.gd _physics_process` returned on `condition <= 0.0` before the fall check and before updating `_grounded`.
- **Rule:** an early return in a vehicle's physics step must not skip the state the HUD reads.
- **Check:** `save_and_feedback_regression`.

### High-speed lookahead streaming and collision tunneling prevention at 120+ km/h (2026-11-02)
- **Symptom:** At high velocities (120–135 km/h), vehicle lead vector capped at 100 m trailed chunk extrusion, single-sided concave terrain/road meshes lacked backface collision response risking physics tunneling on high-velocity frame steps, suspension wheel raycasts ignored backfaces, and default `fall_limit = -10.0 m` triggered false teleports in deep sectors like the Godavari River Bridge (deck Y = -25.1 m to -26.3 m) or Coal Mine (-30 m).
- **Cause:** Lookahead lead wasn't scaled for high velocities (>33 m/s), `world.trees.focus` was unassigned in `main.gd`, `ConcavePolygonShape3D.backface_collision` defaults to `false` in Godot 4.7, suspension wheel ray queries had `hit_back_faces = false`, and `fall_limit` was hardcoded without checking the DEM elevation envelope (-30 m to +60 m).
- **Rule:** Velocity-aware streaming must scale lookahead up to 250 m at 130 km/h and assign focus to both `world.buildings` and `world.trees`. Always set `backface_collision = true` on road, bridge, and terrain concave polygon shapes. Set `hit_back_faces = true` on suspension wheel raycast queries so wheels retain upward spring force even during deep step penetrations. Set vehicle default `fall_limit = -80.0 m` to encompass all district DEM topography safely.
- **Check:** `tests/movement_regression.gd`, `tools/performance/pad7_chowrasta_high_speed_probe.gd` on physical Xiaomi Pad 7 (`tunneling_events: 0`, `fall_events: 0`, `collision_integrity_pct: 100.0%`, `pending_trees: 0`, `pending_buildings: 0.07 mean`).

### Input isolation must exclude ambient impacts and fixture overlap (2026-11-02)
- **Symptom:** Parked-car input checks reported centimetres of motion while walking near the spawn Tuk Tuk.
- **Cause:** The test retained its isolated ground pad beneath the city, sampled before streamed collision settled, and walked through the parked roster. Live ambient actors could also physically move unselected cars during entry/driving assertions.
- **Rule:** Remove isolated fixtures before city loading, await bounded startup settlement, and choose a swept clear path for input-isolation checks. Stop ambient callbacks while preserving world collision and every enterable vehicle subtree. Clear touch input before checking keyboard W. Keep live traffic and physical collisions in separate suites; do not freeze cars to satisfy ownership assertions.
- **Check:** `movement_regression.gd` keeps its 1 cm tolerance. `character_physics_regression.gd`, traffic, and vehicle-entry suites cover the physical interactions separately. An experimental parking guard was removed after the walking-person shove check regressed; the final fix leaves vehicle physics unchanged.

### Ambient traffic needs directed lanes and approach-specific stop lines (2026-11-01)
- **Symptom:** Ambient vehicles reversed into oncoming travel at road ends, had no general following gap, and assigned signal groups by vehicle index.
- **Cause:** `traffic_vehicle.gd` ping-ponged a single offset point array; `traffic_builder.gd` spawned fixed townwide traffic and used `index % 2` for signals.
- **Rule:** Use directed left-hand Path3D sections linked by shared map node IDs, excluding terminal spurs from spawning. Bound the reusable fleet to 25, spawn 40–90 m away, and release beyond 110 m. Brake using bumper distances and approach stop offsets; propagate stop lines through short map sections. Commit vehicles past the line so phase changes do not stop them inside the junction. Pool selection must reapply district profiles on reuse.
- **Check:** `traffic_regression.gd`, `traffic_signal_regression.gd`, `traffic_manager_regression.gd` (including `-- --city`), and `scooter_regression.gd`. On retest (2026-11-01), the current checkout passes the required movement regression including entry and recovery; no player/entry behaviour was changed by the traffic cleanup.


### Ambient bus route expansion broke rigid single-bus assertion in scene regression (2026-10-31)
- **Symptom:** `scene_regression` failed with `Assertion failed: Mapped TGSRTC service bus missing`.
- **Cause:** When TGSRTC service was expanded from a single route to two active loops (Route 1 Mining Loop + Route 2 Market Loop) in `traffic_builder.gd`, `scene_regression.gd` was still asserting `world.traffic.bus_vehicle_count == 1`.
- **Rule:** Assert capacity bounds (`bus_vehicle_count >= 1`) for extensible municipal transit services rather than exact single-unit equality.
- **Check:** `tests/scene_regression.gd`.

### Helicopter animated rotor node attached to visual model rather than body root (2026-10-31)
- **Symptom:** `helicopter_regression` failed with `Assertion failed: Animated main rotor missing`.
- **Cause:** In `scripts/vehicle/helicopter.gd`, `_create_visible_rotor()` attaches `AnimatedMainRotor` to `_model` (`Model/AnimatedMainRotor`) so the spinning blades tilt and bank naturally with the fuselage mesh, but test checks searched for a direct child of the root vehicle node.
- **Rule:** When probing procedural attachments on multi-part vehicle hierarchies, use recursive tree search (`find_child("AnimatedMainRotor", true, false)`) to locate nodes mounted on visual sub-rigs.
- **Check:** `tests/helicopter_regression.gd`.

### Vehicle damage smoke particles rendered as solid billiard-ball spheres (2026-10-31)
- **Symptom:** When a vehicle's health dropped, smoke emitted from the engine bay as solid, dark gray 3D billiard balls/spheres rising in the air.
- **Cause:** `vehicle_effects.gd` used a `SphereMesh` with standard lighting instead of billboarded particle quads with unshaded transparency.
- **Rule:** Volumetric smoke in real-time Godot 4.7 must use `QuadMesh` with `BILLBOARD_PARTICLES`, `SHADING_MODE_UNSHADED`, soft particle fading, and alpha fade over lifetime rather than solid 3D primitive geometry.
- **Check:** `scenes/main.tscn`, inspect vehicle damage smoke emitter.

### FPP windshield wireframe blockage, driver road sightline pitch, and missing paint_materials key (2026-10-31)
- **Symptom:** In first-person cockpit view ('V' key) in the `toyota_supra_gr`, a solid mint-green wireframe wall blocked the forward view of the road, the camera looked straight level into the dashboard/horizon rather than angled down at the road surface, and `imported_vehicle.gd` crashed on missing `paint_materials` keys in `vehicle_finishes.json`.
- **Cause:** Raw 3ds Max / FBX imports assign multiple wire materials to front windshields (e.g. `wire_027177088` on surface 14 of the Supra); omitted materials defaulted to opaque body finish. FPP camera had zero pitch angle ($0.0$ rad), losing road sightlines. Also `finish.paint_materials` threw an exception when the dictionary key was absent.
- **Rule:** Use `finish.get("paint_materials", [])` safely. Register all windshield wire materials in `data/vehicles/vehicle_finishes.json`. Set default vehicle FPP camera pitch in `camera_controller.gd` to $-0.06$ rad (~$3.5^\circ$ downward tilt) so the driver's eye naturally sees the hood and road ahead.
- **Check:** `tests/test_car_glass_fpp.gd`, `tests/movement_regression.gd`.

### Auto rickshaws and bikes appeared empty in ambient traffic (2026-10-31)
- **Symptom:** Roaming ambient auto rickshaws (Tuk-Tuk) and motorcycles in Godavarikhani had no visible drivers or passengers.
- **Cause:** `TrafficVehicle` instantiated the model mesh without adding driver and passenger figures.
- **Rule:** Ambient auto rickshaws must instantiate a front khaki-uniform driver and seated rear passengers; add `triple_ride` bike vehicle kind for authentic three-up teenager street traffic.
- **Check:** `tests/test_godavarikhani_living_district.gd`, `tests/traffic_regression.gd`.

### Opaque pink/white windshields and driver roof clipping in imported cars (2026-10-31)
- **Symptom:** In first-person perspective (FPP, 'V' key), `ford_mustang_mach_40` had a solid opaque pink windshield, `toyota_supra_gr` had an opaque white windshield, and the character's helmet poked out through the roof.
- **Cause:** Raw FBX/3ds Max imports assigned viewport wireframe materials (`wire_236160154`, `wire_255255255`) with `transparency = 0`. In `imported_vehicle.gd`, unmapped wireframe materials defaulted to opaque body finish. Additionally, `seat_hip.y` was set to $0.35$–$0.39$m; since the driver's torso and helmet extend $0.85$m above hips, the driver exceeded the $1.20$m interior cabin clearance.
- **Rule:** Register glass material names in `data/vehicles/vehicle_finishes.json` under `glass_materials`. `imported_vehicle.gd` assigns transparent tinted glass (`Color(0.20, 0.28, 0.35, 0.18)` with `TRANSPARENCY_ALPHA` and `CULL_BACK`), and dynamically sets alpha to `0.0` in FPP mode so cockpit view has 100% crystal-clear visibility. Keep sports car `seat_hip.y` at $0.18$–$0.22$m and adjust `first_person_offset`.
- **Check:** `tests/test_car_glass_fpp.gd`.

### Traffic motorcycle display slab baseplate and mannequin rider (2026-10-31)
- **Symptom:** Ambient traffic Royal Enfield Bullet motorcycle had a rectangular stone display slab attached to its base and a blocky mannequin dummy rider sitting rigidly on it.
- **Cause:** `BULLET_SCENE` in `traffic_vehicle.gd` pointed to raw imported download containing decorative showroom display plinth and dummy geometry, and `_build_bike_rider()` generated box mannequin riders.
- **Rule:** Use clean rigged `res://assets/models/vehicles/royal_enfield_bullet/bullet_motorcycle.scn`. Rotate wheels dynamically via `wheel.rotate_x(-step / wheel_radius)` so only the wheels spin while driving. Eliminate unnecessary camera recoil shake during vehicle travel.
- **Check:** `tests/bullet_motorcycle_regression.gd`.

### Motorcycle roll chatter and off-center visual wheels (2026-10-31)
- **Symptom:** The Royal Enfield Bullet motorcycle shivered and chattered continuously at rest and low speeds, and the front wheel appeared visibly offset to the left of the fork.
- **Cause:** `motorcycle.gd` ran an explicit PD roll torque controller with natural frequency $f = 30.0$ Hz. On 60 Hz physics, $(30)^2 = 900$ stiffness multiplier reversed roll error against the 5 cm spaced suspension probes ($x = \pm 0.025$). Additionally, reparenting `FrontWheelMesh` to `FrontLeftWheel` ($x = -0.025$) left its local position at $(0, 0, 0)$, placing the visual wheel 2.5 cm to the left of the bike centerline.
- **Rule:** Keep roll balance assist frequency critically damped at $11.0$ Hz. Offset reparented wheel meshes by $+0.025$ along $X$ so visuals sit precisely on the centerline ($x = 0.0$).
- **Check:** `tests/bullet_motorcycle_regression.gd`.

### Vehicle pedestrian impact penetration at low speeds (2026-10-31)
- **Symptom:** In `character_physics_regression.gd`, at 12 km/h vehicle impact speed, the character landed inside the vehicle bounding box.
- **Cause:** `rigid_vehicle.gd` computed forward throw as $v_{throw} = v_{car} \times \text{lerp}(0.6, 1.1, \text{severity})$. At low severity ($0.11$), throw velocity was only $0.65 v_{car}$, causing the coasting 1.8-ton car to overtake and engulf the airborne character. Furthermore, collisions below severity 0.3 omitted collision exceptions without braking the car.
- **Rule:** Forward throw impulse must exceed closing vehicle speed ($v_{throw} \ge 1.15 v_{car}$, minimum 4.2 m/s), and the impacting vehicle must exchange momentum and add temporary collision exception so it never rolls over the thrown pedestrian.
- **Check:** `tests/character_physics_regression.gd`.

### Imported road models must become real vehicle scenes (2026-10-31)
- **Symptom:** Imported cars looked parked but could not be entered; source alpha modes hid body panels, old transforms shrank individual parts, multi-car variant packs created oversized colliders, and generic seat fits clipped drivers through roofs.
- **Cause:** `custom_asset_placements.gd` only loaded decorative GLBs and static collision, ignoring `drivable_scene`. Source mesh coordinates were sometimes already normalized while stale parent transforms remained.
- **Rule:** Measure wheel stations and source orientation for each model; preserve actual tyre/rim geometry, build the shared RigidVehicle layout with individual tuning, load the vehicle scene without static collision, retain district spawns without consuming original roadside slots, and validate driver poses in rendered views. Never call gearbox-dependent parking code before `_ready` without a guard. Never claim that estimated handling values are factory measurements or that source geometry QA has passed when it has not.
- **Check:** `tests/imported_vehicle_regression.gd`, `tests/imported_world_vehicle_regression.gd`, `tests/movement_regression.gd`, `tests/vehicle_entry_regression.gd`, and `tools/capture_imported_vehicle_seats.gd`. See `docs/IMPORTED_VEHICLE_RIGS.md` for limitations and results.

### Driver hanging out of the Porsche window (2026-10-29)
- **Symptom:** body half outside the car, an arm out of the window, legs through the floor.
- **Cause:** the character's fixed-angle driving pose, not the seat numbers: the seat put the hips exactly on
  the cushion. Details in [CHARACTERS.md](CHARACTERS.md).
- **Rule:** when a driver looks wrong, first probe where the hips, hands and feet are in the car's space
  against `seat_points()`; that tells you whether the seat or the pose is at fault.
- **Check:** `vehicle_entry_regression` plus side and front renders in every car type.

### Cars behave like walls when they hit each other (before 2026-10-29)
- **Cause:** kinematic `CharacterBody3D` cars and `move_and_slide()` exchange no momentum; parked cars had
  physics switched off, and entering a car lifted it to at least 1.2 m (teleporting cars on low ground).
- **Rule:** never write a car's height or rotation directly to "fix" it; use the rigid car and its suspension.
  See `docs/PHYSICS_OVERHAUL.md`.

### All parked cars moved with the player's input (early prototype)
- **Cause:** every car read the same input.
- **Rule:** exactly one thing has input authority at a time; `main.gd` assigns it and parked cars keep their
  stored transforms.

### Parked vehicle suspension draining mobile CPU (2026-10-30)
- **Symptom:** Running 4 suspension raycasts and Pacejka tyre friction calculations per car on every parked Thar, Tuk Tuk, and Porsche drained CPU on mobile.
- **Rule:** Parked vehicles sleep on their simple box collider with zero raycasts running. Full suspension, drivetrain and tyre calculations wake up only when `driving_enabled` is handed to the car by `main.gd`. Tire raycasts strictly query Layer 1 (Roads/Terrain), ignoring buildings, pedestrians and props. Engine audio is strictly voice-capped: only the active driven vehicle plays engine audio, while parked cars are completely muted.
- **Check:** `movement_regression.gd`, verify parked cars sleep at rest, zero audio playback when parked, and wake up smoothly on entry.

### High-speed driving (130+ km/h) outrunning world streaming (2026-10-30)
- **Symptom:** Driving at 130 km/h (36 m/s) in the Porsche 911 or Thar 4x4 caused stutter and dropped frames as new sectors and building chunks were entered.
- **Rule:** Streaming focus (`player_focus`) projects ahead along vehicle linear velocity ($t_{\text{lead}} \le 2.5\text{s}$, up to 100m) so chunks ahead begin generation before the car arrives. Chunk creation is throttled to $\le 1200\mu\text{s}$ per frame with an LRU cache of 50 chunks for zero-latency turnarounds.
- **Check:** `tests/movement_regression.gd`, verify high-speed vehicle translation and lookahead.

### Batch vehicle placement collision clearance & spawn isolation (2026-10-31)
- **Symptom:** In `tests/movement_regression.gd`, `Tuk Tuk` was knocked away from interaction range or launched into the void on startup.
- **Cause:** Two causes: (1) Un-transformed FBX mesh AABBs generated multi-kilometer box colliders, enveloping player spawn; (2) Placing decorative custom vehicles directly inside the 30 m `SPAWN_CENTER` radius collided with `roadside_spots()` vehicle search during settlement.
- **Rule:** Keep custom vehicle placements at least 50 m away from `(0, 0)` Chowrastha spawn point. Distribute authentic collections across actual regional hubs (Hotel Sai Leela, Vidyanagar Road 2, Coal Mine OCP 5 Incline, Godavari Bridge, TGSRTC Bus Station). Use verified metric dimensions for static box colliders with ground origin $Y=0$.
- **Check:** `tests/movement_regression.gd` and `tests/test_custom_asset_placements.gd`.

### Distant decorative placements have no streamed ground (2026-10-31)
- **Symptom:** Newly drivable imported cars drifted or fell while the player walked elsewhere; Range Rover fell through an unloaded sector.
- **Cause:** Decorative positions were activated as rigid bodies before distant terrain existed; some also overlapped buildings or lacked support under every wheel.
- **Rule:** Hold distant unoccupied imported vehicles until streamed collision is present; before activation validate chassis clearance and ground support at every wheel, with a bounded nearby parking search. Nearby activated vehicles still use the shared live rigid-body simulation.
- **Check:** movement_regression.gd; the original failure identified Aventador drift of 0.6636m, and the streaming safeguard passed the existing parked-input isolation checks.

### Bullet must be a motorcycle, and entry must move visible geometry (2026-10-31)
- **Symptom:** Bullet did not move, its rider/frame/wheels were misaligned, car paint was missing, and entry played sounds without opening a visible door or bending through the doorway.
- **Cause:** Bullet inherited hidden Thar geometry and the loader froze it without a release path; suspension rest length mismatched the wheel radius. The source bike was a diagonal scan with a display base, not a clean articulated motorcycle. Imported paint slots were not mapped, and vehicle_entry.gd only interpolated the root.
- **Rule:** Use a separate motorcycle controller and clean two-wheel visual assemblies, measured grips/footrests, rear drive, gearing, assisted balance, stand parking and release on entry. Keep the original scan preserved. Animate door geometry and character bend with entry phases, hold doors open while crossing, and close only after sitting or stepping clear. Bikes use leg-over mount/dismount and no car-door sound. Fit paints to explicit exterior slots; do not color the tires or interior globally. Clip fitted door boundaries exactly, interpolating UVs/normals, rather than moving whole triangles by their centres.
- **Check:** bullet_motorcycle_regression.gd, visible_vehicle_entry_regression.gd, vehicle_entry_regression.gd, movement_regression.gd, and rendered sequences from tools/capture_vehicle_entry_animation.gd. Source meshes with welded panels use fitted door regions and need per-model visual review.

### Grip targets must follow the character's left/right convention (2026-10-31)
- **Symptom:** The bike rider crossed arms and missed both grips by roughly 29cm despite inverse kinematics being enabled.
- **Cause:** Scene targets called negative-X "left" although Rahul's CC rig has left shoulder on positive X. The bars were also farther forward than the seated arm reach.
- **Rule:** Measure the visible shoulder/wrist bones; left grips are positive X relative to the vehicle centreline, right grips negative X. Validate both wrist contacts after pose settling. Never change the body scale or arm lengths to hide an unreachable grip. Passenger simulation following must also update during physics steps; render-time interpolation alone can trail at low frame rates.
- **Check:** visible_vehicle_entry_regression requires both wrists within 5cm; final measured gaps 1.2cm/2.8cm. movement_regression passed after the seat-follow correction.
