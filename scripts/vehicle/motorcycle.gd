extends "res://scripts/vehicle/rigid_vehicle.gd"
## Motorcycle with two visible wheels and paired centre-line suspension probes.
## Balance assistance keeps low-speed play usable; lean follows lateral acceleration.
## Optional low-speed throttle ramp and speed-sensitive cornering limit.
@export var throttle_rise_rate := 0.0
@export var cornering_acceleration_limit := 0.0
## Keeps tyre probes under the axles when the chassis banks.
@export var bank_independent_suspension := false
## Resist uncommanded yaw while the tyres have contact and steering is centred.
@export var straight_line_yaw_damping := 0.0
## Walking-speed pushback. Zero gives the bike a brake-only backward input.
@export var pushback_speed := 0.0
@export var rider_foot_half_width := 0.24
## Imported rigs may keep their chassis split across several meshes.
@export var body_mesh_name := "BikeBody"
@export var front_wheel_mesh_name := "FrontWheelMesh"
@export var rear_wheel_mesh_name := "RearWheelMesh"
@export var steering_node_name := "Handlebars"
@export var handlebars_position := Vector3(0, .75, .35)
## Local offset applied to the reparented wheel meshes. Wheel nodes are stood
## upright with a PI/2 Z rotation, so a local X offset lifts the mesh while a
## local Y offset slides it sideways. The imported GLBs keep (0.025, 0, 0);
## a model whose wheel geometry is centred on its axle uses (0, -0.025, 0) and
## keeps its wheel nodes at x = -0.025 like every other vehicle.
@export var wheel_visual_offset := Vector3(0.025, 0, 0)
@export var wheel_visual_roll := 0.0
var _handlebars: Node3D
var _lean_target := 0.0
var _throttle := 0.0
var _back_held := false
var _pushing_back := false
func _ready() -> void:
 var model := get_node("BikeModel") as Node3D
 for pair in [[front_wheel_mesh_name, "FrontLeftWheel"], [rear_wheel_mesh_name, "RearLeftWheel"]]:
  var visual := model.find_child(pair[0], true, false) as Node3D
  visual.reparent(get_node(pair[1]), false)
  visual.position = wheel_visual_offset
  visual.rotation.z += wheel_visual_roll
 _handlebars = model.find_child(steering_node_name, true, false) as Node3D
 if _handlebars:
  _handlebars.reparent(self, false)
  _handlebars.position = handlebars_position
 if body_mesh_name.is_empty():
  # Keep all fixed assemblies and disable the source's exploded-view clips.
  for player in model.find_children("*", "AnimationPlayer", true, false):
   (player as AnimationPlayer).active = false
  model.reparent(get_node("Chassis"), false)
 else:
  var body := model.find_child(body_mesh_name, true, false) as Node3D
  body.reparent(get_node("Chassis"), false)
  model.queue_free()
 freeze = not driving_enabled
 super._ready()
func set_driving_enabled(value: bool) -> void:
 super.set_driving_enabled(value)
 if value:
  freeze = false
  sleeping = false
 else:
  _throttle = 0.0
  _back_held = false
  _pushing_back = false
  _lean_target = 0.0
  # Parked on its stand; wake and release the stand when mounting.
  freeze = true
func _physics_process(delta: float) -> void:
 var saved_touch := touch_move_input
 var saved_keyboard := keyboard_input_enabled
 var command := touch_move_input if touch_move_input.length_squared() > 0.0 else resolve_keyboard_input() if keyboard_input_enabled else Vector2.ZERO
 var controlled := driving_enabled and input_authority and GameplayControls.allows(self)
 if not controlled:
  command = Vector2.ZERO
 var back := command.y > 0.01
 if back and not _back_held:
  # Holding the brake through a stop never changes it into pushback.
  _pushing_back = pushback_speed > 0.0 and linear_velocity.length() < 0.25
 elif not back:
  _pushing_back = false
 _back_held = back
 if throttle_rise_rate > 0.0:
  var requested_throttle := maxf(-command.y, 0.0)
  _throttle = minf(requested_throttle, _throttle + throttle_rise_rate * delta)
  if command.y < 0.0:
   command.y = -_throttle
 touch_move_input = command
 keyboard_input_enabled = false
 super._physics_process(delta)
 touch_move_input = saved_touch
 keyboard_input_enabled = saved_keyboard
 if freeze or sleeping:
  return
 var forward := global_basis.z
 var target_lean := 0.0
 if controlled and current_speed > 0.0 and (wheel_contacts[0] or wheel_contacts[2]):
  target_lean = clampf(atan(current_speed * current_speed * tan(_steer) / (_wheelbase() * _gravity)), -0.48, 0.48)
 # Smooth the bank target in both directions and bring it back to upright on release.
 _lean_target = lerpf(_lean_target, target_lean, 1.0 - exp(-6.0 * delta))
 var target_up := Vector3.UP.rotated(forward, -_lean_target)
 # Tune balance against roll inertia, not total mass. Excess angular damping
 # in an explicit torque controller reverses roll velocity every physics tick.
 var frequency := 17.0 if bank_independent_suspension else 11.0
 var error := global_basis.y.cross(target_up).dot(forward)
 var rate := angular_velocity.dot(forward)
 var desired_acceleration := frequency * frequency * error - 2.0 * frequency * rate
 var acceleration := desired_acceleration / (1.0 + 2.0 * frequency * delta + frequency * frequency * delta * delta)
 apply_torque(forward * inertia.z * acceleration)
 if straight_line_yaw_damping > 0.0 and absf(command.x) <= 0.01 and wheel_contacts[0] and wheel_contacts[2]:
  var yaw_rate := angular_velocity.dot(Vector3.UP)
  var damping := (1.0 - exp(-straight_line_yaw_damping * delta)) / delta
  apply_torque(-Vector3.UP * yaw_rate * inertia.y * damping)
 if _handlebars:
  _handlebars.rotation.y = _steer
func _service_brake_requested(throttle: float) -> bool:
 if throttle < -0.01:
  return not _pushing_back or current_speed > HOLD_SPEED
 return super._service_brake_requested(throttle)

func _drive_force(throttle: float, delta: float) -> float:
 if _pushing_back and throttle < -0.01:
  gearbox.update(0.0, 0.0, wheel_radius, delta)
  # A low-force backward push for parking, without engaging reverse gear.
  var target_speed := pushback_speed * throttle
  return mass * clampf((target_speed - current_speed) * 3.0, -1.8, 1.8)
 return super._drive_force(throttle, delta)

func _suspension_up() -> Vector3:
 if bank_independent_suspension:
  var forward := global_basis.z
  return (Vector3.UP - forward * forward.y).normalized()
 return super._suspension_up()

func _wheelbase() -> float:
 return _mounts[0].z - _mounts[2].z

func _steering_lock() -> float:
 var lock := super._steering_lock()
 if cornering_acceleration_limit <= 0.0:
  return lock
 # Reduce steering lock as speed rises so a held key still gives a controlled turn.
 var speed_squared := maxf(current_speed * current_speed, 1.0)
 return minf(lock, atan(cornering_acceleration_limit * _wheelbase() / speed_squared))

func entry_door_position(side: float) -> Vector3:
 return global_transform * Vector3(side * .65, .1, seat_hip.z)

func _lateral_stop_mass(contact: Vector3, direction: Vector3) -> float:
 # Four near-centreline probes share the same roll/yaw response. Limiting each
 # by a quarter of chassis mass ignores that response and overshoots sideways.
 var lever := contact - (global_transform * center_of_mass)
 var angular := global_basis.inverse() * lever.cross(direction)
 var inverse_mass := 1.0 / mass
 inverse_mass += angular.x * angular.x / inertia.x
 inverse_mass += angular.y * angular.y / inertia.y
 inverse_mass += angular.z * angular.z / inertia.z
 return 0.125 / inverse_mass
