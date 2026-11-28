class_name CustomAssetPlacements
extends Node3D

## Dynamic loader and spawner for custom 3D assets imported into ManaOoru.
## Reads asset configurations from res://data/world/custom_placements.json.
## Follows all ManaOoru engineering rules and lessons:
## - Enforces level ground height to avoid floating or sunken assets.
## - Strips any accidental Light3D nodes to prevent scene burnout.
## - Sets visibility_range_end strictly on GeometryInstance3D children.
## - Generates proper static colliders so vehicles and player interact with them.

const PLACEMENTS_DATA_PATH := "res://data/world/custom_placements.json"
const DEFAULT_VISIBILITY := 250.0
const STREAM_IN_DISTANCE := 190.0
const STREAM_OUT_DISTANCE := 340.0
const STARTUP_DISTANCE := 100.0

signal vehicle_streamed_in(vehicle: PhysicsBody3D)
signal vehicle_streamed_out(vehicle: PhysicsBody3D)

var _world: Node3D
var _streamed: Array[Dictionary] = []
var _loading: Dictionary = {}
var _stream_timer := 0.0
var focus: Callable
var deferred_vehicle_names: Array[String] = []

var loaded_count := 0
var spawned_nodes: Array[Node3D] = []

func _init() -> void:
	name = "CustomPlacements"

func build(world: Node3D, stream_distant_vehicles := false) -> void:
	_world = world
	if not FileAccess.file_exists(PLACEMENTS_DATA_PATH):
		print("CustomAssetPlacements: No custom placements file found. Skipping.")
		return
	
	var content := FileAccess.get_file_as_string(PLACEMENTS_DATA_PATH)
	var parsed: Variant = JSON.parse_string(content)
	if not (parsed is Dictionary) or not parsed.has("assets"):
		push_warning("CustomAssetPlacements: Invalid JSON format in " + PLACEMENTS_DATA_PATH)
		return
	
	var spawn: Vector3 = world.player_spawn.get("position", Vector3.ZERO) if stream_distant_vehicles else Vector3.ZERO
	var spawn_point := Vector2(spawn.x, spawn.z)
	var assets_array: Array = parsed["assets"]
	for item in assets_array:
		if not (item is Dictionary):
			continue
		var asset_dict: Dictionary = item
		if stream_distant_vehicles and not asset_dict.get("drivable_scene", "").is_empty():
			var coordinates: Array = asset_dict.position
			var point := Vector2(float(coordinates[0]), float(coordinates[2]))
			var entry := {"data": asset_dict, "point": point, "vehicle": null}
			_streamed.append(entry)
			if point.distance_to(spawn_point) > STARTUP_DISTANCE:
				deferred_vehicle_names.append(str(asset_dict.id))
			else:
				entry.vehicle = _spawn_drivable_asset(world, asset_dict, load(asset_dict.drivable_scene) as PackedScene)
			continue
		_spawn_asset(world, asset_dict)

	print("CustomAssetPlacements: Successfully spawned %d custom assets into the world." % loaded_count)

func _process(delta: float) -> void:
	if not focus.is_valid() or _streamed.is_empty():
		return
	_stream_timer -= delta
	if _stream_timer > 0.0:
		return
	_stream_timer = 0.20
	var center: Vector2 = focus.call()
	if not _loading.is_empty():
		var path: String = _loading.data.drivable_scene
		var status := ResourceLoader.load_threaded_get_status(path)
		if status == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return
		if status == ResourceLoader.THREAD_LOAD_LOADED:
			var scene := ResourceLoader.load_threaded_get(path) as PackedScene
			if scene and center.distance_to(_loading.point) < STREAM_OUT_DISTANCE:
				var vehicle := _spawn_drivable_asset(_world, _loading.data, scene)
				_loading.vehicle = vehicle
				if vehicle:
					vehicle_streamed_in.emit(vehicle)
				else:
					_loading.failed = true
		else:
			_loading.failed = true
			push_warning("Custom vehicle could not be streamed: " + path)
		_loading = {}
	var closest: Dictionary = {}
	var closest_distance := INF
	for item in _streamed:
		var vehicle: PhysicsBody3D = item.vehicle
		var distance := center.distance_to(item.point)
		if is_instance_valid(vehicle):
			if distance > STREAM_OUT_DISTANCE and not vehicle.has_meta("player_used") and vehicle.global_position.distance_to(vehicle.respawn_position) < 1.0:
				vehicle_streamed_out.emit(vehicle)
				spawned_nodes.erase(vehicle)
				loaded_count -= 1
				item.vehicle = null
				vehicle.queue_free()
		elif not item.get("failed", false) and distance < closest_distance:
			var visible_distance := float(item.data.get("visibility_range_end", DEFAULT_VISIBILITY))
			if distance >= maxf(STREAM_IN_DISTANCE, visible_distance + 35.0):
				continue
			closest = item
			closest_distance = distance
	if not closest.is_empty():
		var path: String = closest.data.drivable_scene
		if ResourceLoader.load_threaded_request(path, "PackedScene") == OK:
			_loading = closest
		else:
			closest.failed = true
			push_warning("Custom vehicle could not be queued: " + path)

func _spawn_asset(world: Node, data: Dictionary) -> void:
	if OS.has_feature("android") and data.get("skip_on_android", false):
		return
	# On mobile / benchmark devices, do not load heavy distant assets (> 500m) at startup to stay within RAM limits.
	if OS.has_feature("mobile") or OS.has_feature("pad7_benchmark"):
		var pos_arr: Array = data.get("position", [0.0, 0.0, 0.0])
		var map_x: float = float(pos_arr[0])
		var map_z: float = float(pos_arr[2]) if pos_arr.size() > 2 else float(pos_arr[1])
		if Vector2(map_x, map_z).length() > 500.0:
			return

	var drivable_path: String = data.get("drivable_scene", "")
	if not drivable_path.is_empty():
		_spawn_drivable_asset(world, data, load(drivable_path) as PackedScene)
		return

	var model_path: String = data.get("model_path", "")
	if model_path.is_empty() or not (FileAccess.file_exists(model_path) or ResourceLoader.exists(model_path)):
		push_warning("CustomAssetPlacements: Model path not found: " + model_path)
		return

	var scene := load(model_path) as PackedScene
	if scene == null:
		push_warning("CustomAssetPlacements: Failed to load scene: " + model_path)
		return
	
	var instance := scene.instantiate() as Node3D
	if instance == null:
		push_warning("CustomAssetPlacements: Instantiated root is not Node3D: " + model_path)
		return
	
	var asset_id: String = data.get("id", "custom_asset")
	instance.name = asset_id
	
	# Strip any accidental lights or cameras that might exist
	for light in instance.find_children("*", "Light3D", true, false):
		light.queue_free()
	for cam in instance.find_children("*", "Camera3D", true, false):
		cam.queue_free()
	
	# Determine Position
	var pos_arr: Array = data.get("position", [0.0, 0.0, 0.0])
	var map_x: float = float(pos_arr[0])
	var map_z: float = float(pos_arr[2]) if pos_arr.size() > 2 else float(pos_arr[1])
	
	var ground_y := 0.0
	if data.get("use_ground_height", true) and world.has_method("ground_height"):
		ground_y = float(world.ground_height(Vector2(map_x, map_z)))
	else:
		ground_y = float(pos_arr[1])
	
	var ground_offset: float = float(data.get("ground_offset_y", 0.02))
	instance.position = Vector3(map_x, ground_y + ground_offset, map_z)
	
	# Rotation & Scale
	var yaw_deg: float = float(data.get("rotation_y_deg", 0.0))
	instance.rotation.y = deg_to_rad(yaw_deg)
	
	var scale_arr: Array = data.get("scale", [1.0, 1.0, 1.0])
	if scale_arr.size() == 3:
		instance.scale = Vector3(float(scale_arr[0]), float(scale_arr[1]), float(scale_arr[2]))
	
	# Visibility range (Lesson: Set only on GeometryInstance3D, never on base Node3D)
	var vis_dist: float = float(data.get("visibility_range_end", DEFAULT_VISIBILITY))
	for geom in instance.find_children("*", "GeometryInstance3D", true, false):
		var g := geom as GeometryInstance3D
		if g:
			g.visibility_range_end = vis_dist
	
	# Collision Setup
	var collision_type: String = data.get("collision_type", "trimesh")
	var existing_bodies := instance.find_children("*", "CollisionObject3D", true, false)
	if existing_bodies.is_empty():
		_setup_collision(instance, collision_type, data)
	
	# Metadata tagging
	instance.set_meta("custom_asset", true)
	instance.set_meta("location_name", data.get("location_name", "Unknown"))
	instance.set_meta("district", data.get("district", "Godavarikhani"))
	
	add_child(instance)
	spawned_nodes.append(instance)
	loaded_count += 1

func _setup_collision(root: Node3D, collision_type: String, data: Dictionary) -> void:
	if collision_type == "trimesh":
		for mesh_node in root.find_children("*", "MeshInstance3D", true, false):
			var m := mesh_node as MeshInstance3D
			if m and m.mesh:
				m.create_trimesh_collision()
	elif collision_type == "box":
		var box_size := Vector3.ZERO
		var box_center := Vector3.ZERO
		var dims: Dictionary = data.get("metadata", {}).get("dimensions", {})
		var sx: float = float(dims.get("width_x", 0.0))
		var sy: float = float(dims.get("height_z", 0.0))
		var sz: float = float(dims.get("depth_y", 0.0))
		if sx > 0.1 and sx < 30.0 and sy > 0.1 and sy < 30.0 and sz > 0.1 and sz < 30.0:
			box_size = Vector3(sx, sy, sz)
			box_center = Vector3(0.0, sy * 0.5, 0.0)
		else:
			var aabb := _calculate_aabb(root)
			box_size = aabb.size
			box_center = aabb.get_center()

		var body := StaticBody3D.new()
		body.name = "AutoBoxCollider"
		var col := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = box_size
		col.shape = box
		col.position = box_center
		body.add_child(col)
		root.add_child(body)
	elif collision_type == "cylinder":
		var aabb := _calculate_aabb(root)
		var body := StaticBody3D.new()
		body.name = "AutoCylinderCollider"
		var col := CollisionShape3D.new()
		var cyl := CylinderShape3D.new()
		cyl.radius = clampf(maxf(aabb.size.x, aabb.size.z) * 0.4, 0.2, 15.0)
		cyl.height = clampf(maxf(aabb.size.y, 0.5), 0.5, 30.0)
		col.shape = cyl
		col.position = aabb.get_center()
		body.add_child(col)
		root.add_child(body)

func _calculate_aabb(root: Node3D) -> AABB:
	var total_aabb := AABB()
	var first := true
	for node in root.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if mesh and mesh.mesh:
			var box := mesh.get_aabb()
			var t := Transform3D.IDENTITY
			var curr: Node3D = mesh
			while curr != null and curr != root:
				t = curr.transform * t
				curr = curr.get_parent() as Node3D
			var transformed_box := t * box
			if first:
				total_aabb = transformed_box
				first = false
			else:
				total_aabb = total_aabb.merge(transformed_box)
	if first:
		return AABB(Vector3(-0.5, 0, -0.5), Vector3(1, 1, 1))
	# Clamp rogue scales to sane bounds
	total_aabb.size.x = clampf(total_aabb.size.x, 0.2, 30.0)
	total_aabb.size.y = clampf(total_aabb.size.y, 0.2, 30.0)
	total_aabb.size.z = clampf(total_aabb.size.z, 0.2, 30.0)
	return total_aabb

## Vehicle scenes own their collision, camera, audio and wheel rigs. Never add
## the decorative static collider to a drivable vehicle or it becomes a wall.
func _spawn_drivable_asset(world: Node, data: Dictionary, scene: PackedScene) -> PhysicsBody3D:
	if scene == null:
		push_error("CustomAssetPlacements: Missing vehicle scene: " + str(data.get("drivable_scene", "")))
		return null
	var vehicle := scene.instantiate() as PhysicsBody3D
	if vehicle == null:
		push_error("CustomAssetPlacements: Vehicle root must be a physics body: " + str(data.get("drivable_scene", "")))
		return null
	vehicle.name = data.get("id", "custom_vehicle")
	var coordinates: Array = data.get("position", [0.0, 0.0, 0.0])
	var x := float(coordinates[0])
	var z := float(coordinates[2])
	var y := float(world.ground_height(Vector2(x, z))) if world.has_method("ground_height") else float(coordinates[1])
	vehicle.position = Vector3(x, y + 0.1, z)
	vehicle.rotation.y = deg_to_rad(float(data.get("rotation_y_deg", 0.0)))
	vehicle.set_meta("custom_asset", true)
	vehicle.set_meta("location_name", data.get("location_name", "Unknown"))
	vehicle.set_meta("placement_spawn", true)
	vehicle.set_meta("district", data.get("district", "Godavarikhani"))
	vehicle.add_to_group("enterable_vehicle")
	vehicle.freeze = vehicle.get("keep_placement_spawn") == true
	vehicle.set_driving_enabled(false)
	vehicle.set_keyboard_input_enabled(false)
	add_child(vehicle)
	vehicle.respawn_position = vehicle.global_position
	vehicle.settle_on_ground()
	for node in vehicle.find_children("*", "GeometryInstance3D", true, false):
		(node as GeometryInstance3D).visibility_range_end = float(data.get("visibility_range_end", DEFAULT_VISIBILITY))
	spawned_nodes.append(vehicle)
	loaded_count += 1
	return vehicle
