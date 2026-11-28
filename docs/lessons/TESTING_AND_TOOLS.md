# Tests, captures and tools: lessons

## Running tests

- `godot --headless --path . --script tests/<name>.gd`. A test whose assertion fails inside `_init` does **not
  quit**: it hangs until killed. Run tests with a time limit (macOS has no `timeout`; use
  `perl -e 'alarm 600; exec @ARGV' godot …`).
- Run the tests for the area **before** changing it too, so an old failure isn't blamed on new work.
- Report only tests actually run (AGENTS.md).

## Seeing the game

- Headless runs render nothing. For pictures, run windowed under `caffeinate -d -i` (Godot windows stall from
  macOS App Nap; `defaults write org.godotengine.godot NSAppSleepDisabled -bool YES` is set).
- Film close-ups through a `SubViewport` sharing the world (`world_3d = root.get_viewport().world_3d`) with its
  own camera, so the game camera stays current (the rifle and HUD follow the game camera).
- The game blocks input while unfocused; captures set `GameplayControls.blocked = false` when they need input.

`tools/run_tests.sh [timeout] [filter]` runs every `tests/*_regression.gd` and prints a table. Set `GODOT` to the
binary, or `GODOT_RUNNER` to a wrapper such as `run_godot.sh`. Scripts that only take pictures or inspect a model live
in `tools/captures/`.

## Entries

### Bike wheel checks measured the wrong mesh and a spinning box (2026-11-29)
- **Symptom:** The first `retro_roadster_regression.gd` reported both wheels 0.107 m under the ground and then a 0.122 m tyre radius, but the bike was fine.
- **Cause:** (1) A wheel's *world* AABB grows as it spins, so its bottom drops below the tyre. (2) `find_children("*", "MeshInstance3D")` on `FrontLeftWheel` returns the base scene's hidden `Tyre` mesh first, not the reparented bike wheel.
- **Rule:** Find a motorcycle wheel mesh by its GLB name (`find_child("Wheel_Front")`). Measure contact as axle height minus the local-AABB radius, not the world AABB bottom.
- **Check:** `tests/retro_roadster_regression.gd` prints `ground_gap` 0.007 (front) and -0.014 (rear).

### Headless model checks hung forever on a script error (2026-11-29)
- **Symptom:** A `godot --headless --script` check of a GLB never exited (20+ minutes), and nothing appeared in the filtered output.
- **Cause:** The script added the model in `_init()`, where nodes are not yet inside the tree, so `global_transform` errored. A SceneTree script that errors before `quit()` keeps running forever.
- **Rule:** Add models and measure them in the first `_process()` call (or after `await process_frame`). Always wrap one-off checks in `timeout 90`, and don't filter away `ERROR`/`SCRIPT ERROR` lines.
- **Check:** The same check now prints wheel spin, steering and AABB results and exits in seconds.

### Xiaomi Pad 7 3.2K display GLES3 lag & SSAO fillrate stall (2026-11-02)
- **Symptom:** game was super laggy (~15-20 FPS) on physical Xiaomi Pad 7 (3200x2136 screen).
- **Cause:** SSAO, Bloom/Glow, Color Adjustments, and cubemap ReflectionProbe were enabled unconditionally in `main.gd`; at 6.8 million pixels on mobile OpenGL ES 3.0 Compatibility renderer, this stalls the GPU fillrate. In addition, `_park_all_vehicles()` and `_activate_only()` ran redundantly in `_process()` every single frame, and traffic was unconstrained at 25 vehicles.
- **Rule:** Guard expensive screen-space passes (SSAO, Bloom, Color Adjustments, cubemap ReflectionProbes) behind `if not is_mobile:`. Vehicle state transitions must only run when `control_state != _applied_control_state`. Clamp mobile traffic vehicles to 12, enforce directional shadow size of 1024 on mobile, and apply 0.55 viewport scaling for 3K+ displays while keeping the 2D HUD at crisp native resolution.
- **Check:** `tests/movement_regression.gd`, `tests/device_performance_manager_regression.gd`, `tests/performance_integration_regression.gd`.

### Line endings: `.gitattributes` added, repo not renormalised (2026-10-30)
- **Symptom:** a Windows checkout with `core.autocrlf=true` turns about 890 text files to CRLF; Mac and Windows fight.
- **Cause:** nothing in the repo set a line-ending rule.
- **Rule:** `* text=auto eol=lf`, plus `binary` for images, audio, models and fonts. Every new checkout gets LF. Do not
  mix `git add --renormalize .` into a feature branch.
- **To do:** after the UI branches merge, run `git add --renormalize .` alone in one commit. Only
  `assets/models/indian_water_tank/source/tank.mtl` and `tank.obj` should change: they are the only text files stored
  with CRLF. Existing clones convert a file when it is next touched; a fresh clone is cleanest.
- **Check:** `git ls-files --eol | grep i/crlf` prints nothing.

### Every shot allocated a mesh and a material (2026-10-30)
- **Symptom:** sustained fire built new resources for each tracer and flash (BUGS 25).
- **Cause:** a tracer's length was baked into its `CylinderMesh`.
- **Rule:** `_tracer` shares a 1 m mesh and scales `axes.y`, the column of the basis. `Basis.scaled()` would scale
  along the world axis instead, so an angled shot would shear.
- **Check:** `save_and_feedback_regression` measures the length, centre and direction of a pooled tracer.

### A nested signal reaches later listeners out of order (2026-10-30)
- **Symptom:** after armour absorbed a hit, a listener connected after `city_gameplay` would see the true health and
  then the lower value (BUGS 18).
- **Cause:** emitting `health_changed` inside its own handler delivers the new value first; the outer emit then goes
  on to the remaining listeners with the old one.
- **Rule:** when a handler corrects a signal's value, re-emit with `call_deferred`, reading the value when the call
  runs. A value captured at the hit would overwrite a second hit in the same frame.
- **Check:** `save_and_feedback_regression`, which listens after `city_gameplay` does.

### Saves: keep what you cannot read (2026-10-30)
- **Symptom:** a corrupt save, or one from a newer build, started a new game and the next autosave destroyed it
  (BUGS 19). Android lost up to 30 s because it rarely sends a close request (BUGS 17).
- **Cause:** `load_progress` treated "unreadable" as "no save". `main._notification` only knew the desktop close.
- **Rule:** `save_progress` copies the old save to `.bak`. An unreadable save moves to `.rejected`, and the `.bak` is
  restored to `save_path`, because `city_gameplay` reads that file itself. When `SAVE_VERSION` rises, add the
  migration to `_read_save` and make `city_gameplay` read through it too.
- **Check:** `save_and_feedback_regression`.
### Feel checks that counted frames failed on a busy machine (2026-10-30)
- **Symptom:** `feel_regression` passed or failed on ADS, landing and reload depending on what else was running.
- **Cause:** waiting a number of `process_frame`s assumed 60 fps. Headless draws faster when idle and slower under load.
- **Rule:** wait `physics_frame`s for a fixed time, or measure real seconds and metres per second.
- **Check:** `feel_regression` while another worker runs Godot.
### A test printed PASS over a script error (2026-10-30)
- **Symptom:** `pause_menu_regression` and `environment_modes_regression` printed PASS and exited 0, and the same
  output held `Invalid access to property or key 'city_life'`.
- **Cause:** `main._handle_menu_input` calls `pause_menu.owns_keys()` before the menu's first `_process` had set
  `_game` (`scripts/ui/pause_menu.gd`). The menu's touch-bridge wiring also waited for the first `open_menu()`, so
  Settings opened directly over a live match got no touch.
- **Rule:** anything another node may call checks its own setup first, and setup must not wait for one particular
  screen to open. Read test output for `SCRIPT ERROR`: an exit code or a PASS line does not rule it out.
- **Check:** `tests/pause_menu_regression.gd` asserts the bridge is wired before the first open; its output must hold
  no `SCRIPT ERROR`.
### Pushing to a HUD another worker was writing (2026-10-30)
- **Symptom:** none yet when found: `city_gameplay.gd` `_send_hud` would have failed on every ammo or mission change,
  and the guarded calls hid it from the compiler. `main.gd` also blanked the prompt pill for 2 s on V or a stray E.
- **Cause:** `_send_hud` called `set_ammo` with a bool and `set_objective` with a float by `callv`, written against a
  brief, while `hud.gd` takes Strings and already reads this state itself in `_read_game_state`. An empty
  `_show_control_hint("")` still started the hint timer.
- **Rule:** read the other branch's signatures before calling across workers. `has_method` proves a name, not its
  arguments, and `callv` defers the failure to play. One owner per readout: the HUD pulls, gameplay does not push.
- **Check:** `tests/on_screen_text_regression.gd` (`_test_no_hud_push`, `_test_control_hints`).
### Camera controller physics interpolation vs. orbit rotation jitter (2026-10-30)
- **Symptom:** In third-person and first-person on-foot camera modes, rapid mouse/touch look produced visible jitter or micro-stuttering against 60 FPS physics bodies.
- **Cause:** When physics interpolation (`physics/common/physics_interpolation=true`) is active in Godot 4, manual spatial modifications applied inside `_physics_process(delta)` fight with the interpolation engine between physics frames.
- **Rule:** For smooth on-foot and vehicular camera movement in Godot 4 with physics interpolation enabled:
  1. Let `SpringArm3D` and `CameraPivot` follow the player CharacterBody3D automatically via the scene tree hierarchy.
  2. Set `top_level = false` on `CameraPivot` so its orientation updates instantly on the render frame while still inheriting the parent body's interpolated spatial position.
  3. Call `_apply_orbit_rotation()` immediately upon mouse/touch look events and at the end of `_process(delta)` so render frames reflect real-time input without waiting for physics ticks.
- **Check:** `tests/movement_regression.gd`, `tests/camera_regression.gd`, `tests/chase_camera_regression.gd`.

### High-resolution mobile tablets (Xiaomi Pad 7 / 3.2K display) suffered severe lag under Tier 4 desktop settings (2026-10-30)
- **Symptom:** "game is fulll lag" on Xiaomi Pad 7; measured frame rates dropped to 30-35 FPS with heavy frame drops and thermal throttling.
- **Cause:** `DevicePerformanceManager.classify_device` assigned any high-resolution or 6GB+ tablet to Tier 4 (`TIER_4_PRO_TABLET_DESKTOP`). The Tier 4 profile unlocked 120 FPS, 4 shadow splits (`SHADOW_PARALLEL_4_SPLITS`), 100m shadow distance, 900m view distance, 400m simulation distance, 55 actors, and 0.75 resolution scale. On a 3200x2136 screen, 0.75 scale is 2400x1602 (3.84 million pixels per frame). Compounded by 4 cascaded shadow passes across 250+ building chunks in Godot Compatibility (GLES3) forward rendering, the mobile CPU and Adreno 732 GPU were completely choked.
- **Rule:** Mobile tablets (`not is_desktop`) must never be assigned desktop PC settings. For mobile tablets in Tier 4: cap target FPS at 60 to prevent thermal throttling, use 0.55x 3D scale on 3K+ displays (~1760x1175 ~ 1080p equivalent) while keeping the 2D HUD at native resolution, use 1-cascade orthogonal shadow (`SHADOW_ORTHOGONAL`) with 35m range, 550m view distance, 220m simulation distance, and 28 actors. Frame time drops from 57ms down to 6ms-8ms (locked 60 FPS).
- **Check:** `tests/device_performance_manager_regression.gd`, `tests/movement_regression.gd`, and live `dumpsys gfxinfo com.manaooru.prototype` on Xiaomi Pad 7 showing 6ms 50th percentile / 8ms 90th percentile.

### Godot iOS export preset and iPhone multi-orientation support (2026-10-30)
- **Symptom:** Mana Ooru lacked an iOS export pipeline; attempting to build for iPhone failed with missing export preset and Xcode configuration errors, while mouse capture on mobile disrupted touchscreen input.
- **Cause:** `export_presets.cfg` only defined `preset.0` (Android). In addition, `main.gd` exclusively checked `OS.has_feature("android")` for bypassing mouse capture, leaving iOS falling through to desktop captured mouse mode. Furthermore, `window/handheld/orientation` was fixed at 0 (Landscape Left only), which prevented 180° rotation on iPhones with charging cables plugged in.
- **Rule:** When configuring iOS export in Godot:
  1. Add an iOS export preset with `application/targeted_device_family=2` (iPhone & iPad universal, mapping to `TARGETED_DEVICE_FAMILY = "1,2"` in Xcode).
  2. Set `application/export_project_only=true` so the headless export writes a complete Xcode project (`ManaOoru.xcodeproj`) and data pack (`ManaOoru.pck`) that can be opened or built via Xcode or CI/CD without hardcoded developer team credentials.
  3. Ensure `window/handheld/orientation=4` (Sensor Landscape) in `project.godot` so `UISupportedInterfaceOrientations` includes both `UIInterfaceOrientationLandscapeLeft` and `UIInterfaceOrientationLandscapeRight`.
  4. Always check `OS.has_feature("android") or OS.has_feature("ios") or OS.has_feature("mobile")` when configuring mouse mode, HUD touch overlays, and platform performance tiers.
- **Check:** `tools/build_ios.sh` and headless export `godot --headless --export-debug "iOS" builds/ios/ManaOoru.ipa` followed by `grep TARGETED_DEVICE_FAMILY builds/ios/ManaOoru.xcodeproj/project.pbxproj`.

### A test can print PASS after a script error (2026-10-30)
- **Symptom:** `hud_states_regression` and `hud_layout_profiles_regression` printed PASS and exited 0 while most of a
  test function never ran.
- **Cause:** a SCRIPT ERROR aborts only the current GDScript function; the caller carries on to its PASS line. Here it
  was assigning an untyped array to an `Array[int]` stub (`_play.owned = [0, 1]`) and a removed `PeekLeft` slot.
- **Rule:** read test output for SCRIPT ERROR, never only the last line. Fill typed arrays with `.assign()`.
- **Check:** `grep -E "SCRIPT ERROR|^FAIL|^PASS"` on the output of each run.

### Compass letters drawn as blocks (2026-10-30)
- **Symptom:** in `capture_hud` the desktop compass showed pale blocks instead of NW and NE.
- **Likely cause:** `hud_compass.gd` `_draw` only ran when the heading moved, and recorded `draw_string` glyphs seem to
  go stale when the font atlas grows. Not proven by isolating the atlas; the capture is the evidence.
- **Rule:** custom `_draw` text must redraw from time to time; prefer a Label where one will do.
- **Check:** `hud_states_regression` (periodic redraw) and `tests/capture_hud.gd`, desktop shots.
### Hardware-aware device tier classification & settings persistence (2026-10-30)
- **Symptom:** Different mobile devices and tablets either stuttered or overheated when running uniform graphics presets without hardware inspection.
- **Cause:** GPU, CPU cores, RAM, and screen refresh rate were not inspected at boot to choose appropriate viewport scaling, shadow cascades, and frame rates.
- **Rule:** Use `DevicePerformanceManager` at boot to classify into Tier 1 (Budget Mobile 30 FPS, 0.65x scale, no shadows), Tier 2 (Mid-Range 60 FPS, 0.80x scale, 1-cascade 35m shadow), Tier 3 (Flagship Killer 90 FPS, 0.85x scale), and Tier 4 (Pro Tablet/Desktop, 0.75x scale on 3K+ tablets to prevent throttling, 1.0x native on PC/Mac, with tablet ergonomics insetting HUD on 4:3 and 16:10 screens). Persist device profiles to `user://settings.cfg`.
- **Check:** `tests/device_performance_manager_regression.gd`, `tests/scene_regression.gd`, and `tests/performance_integration_regression.gd`.

### A real click reached a capture window (2026-10-30)
- **Symptom:** `credits_mid.png` from `tests/capture_front_door.gd --screens` showed the loading screen, and Godot
  segfaulted on exit.
- **Cause:** most likely a real mouse click on the window. A traced rerun logged real clicks and wheel events
  reaching `title_screen.gd`, though that rerun did not start loading. The segfault was not reproduced; it fits
  `quit()` during the threaded load.
- **Rule:** when a windowed capture shows an impossible state, log its input before blaming the UI. Don't use the
  mouse over capture windows.
- **Check:** view the PNGs; `credits_mid.png` must show credits.

### A check ran one frame after the state it guards (2026-10-30)
- **Symptom:** `front_door_regression` failed "the player must not fall" although the player had not fallen.
- **Cause:** the `while world.building` loop checks after its `await`, and by the last pass `main.gd` had rightly
  moved the player to the spawn.
- **Rule:** after an `await` in a polling loop, test the loop's condition again before asserting.
- **Check:** `tests/front_door_regression.gd`.

### Tuk-tuk driver test checks a hidden rig (2026-10-29, open)
- **Symptom:** `tuk_tuk_driver_pose_regression` fails ("Driver wrist must contact its handlebar grip").
- **Cause:** written on 2026-10-27 for the old `DEF-` rig (`character.skeleton`). Since Rahul became the default,
  that rig is hidden and the visible one is `male_skeleton`. On the visible rig the hands sit 2.8 cm from the
  grips at rest, but one hand trails by 7 cm on full steering lock.
- **Rule:** a character test must measure the rig that is actually visible
  (`male_skeleton` when `male_model.visible`). When the default character changes, update its tests too.
- **To do:** move the test to the visible rig and fix the 7 cm lag on full lock.

### White renders were a real bug, not the capture (2026-10-29)
- Over-exposed test renders were dismissed as a capture problem; it was the bridge's Blender lamps lighting the
  whole world. **Rule:** when a render looks wrong, find out why before moving on.

### Another session edited the same files (2026-10-29)
- Two Claude sessions worked in ManaOoru at once (player v2 swap and the AK-47).
- **Rule:** back up or diff the files you will change, and check they are unchanged just before writing; merge by
  hand if not. Never overwrite someone else's change with an older copy.
