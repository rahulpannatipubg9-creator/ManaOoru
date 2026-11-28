extends SceneTree
## Rideable retro roadster: rests on both tyres, rides, steers its handlebar
## assembly, keeps both wheel meshes on their axles and parks with the engine off.
var failures := 0

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var ground := StaticBody3D.new()
	var col := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(1000, 1, 1000)
	col.shape = box
	col.position.y = -0.5
	ground.add_child(col)
	root.add_child(ground)
	var bike: RigidVehicle = load("res://scenes/vehicles/gdk_retro_roadster.tscn").instantiate()
	root.add_child(bike)
	GameplayControls.blocked = false
	bike.set_input_authority(true)
	for i in 90:
		await physics_frame
	check(not bike.freeze, "Roadster must not remain frozen")
	check(bike.wheel_contacts.all(func(c): return c), "Roadster tyres must contact ground")
	# Both wheel meshes must sit on their axles and touch the ground (no orbiting wheels).
	for i in [0, 2]:
		var wheel_node: Node3D = bike.wheels[i]
		# The base scene's hidden "Tyre" mesh also lives here; pick the roadster's own wheel.
		var mi := wheel_node.find_child("Wheel_Front" if i == 0 else "Wheel_Rear", true, false) as MeshInstance3D
		check(mi != null, "Roadster wheel %d must carry its mesh" % i)
		if mi:
			# A spinning wheel's world AABB grows with rotation, so measure the axle, not the box bottom.
			var aabb: AABB = mi.global_transform * mi.mesh.get_aabb()
			var centre_offset := aabb.get_center().distance_to(wheel_node.global_position)
			var tyre_radius := mi.mesh.get_aabb().size.y * 0.5
			var gap := mi.global_position.y - tyre_radius
			print("ROADSTER wheel ", i, " centre_offset=", snappedf(centre_offset, 0.001), " axle_y=", snappedf(mi.global_position.y, 0.001), " tyre_r=", snappedf(tyre_radius, 0.001), " ground_gap=", snappedf(gap, 0.001))
			check(centre_offset < 0.05, "Roadster wheel %d mesh must stay centred on its axle" % i)
			check(absf(gap) < 0.04, "Roadster wheel %d tyre must touch the ground" % i)
	var start := bike.global_position
	bike.set_touch_move_input(Vector2(0, -1))
	for i in 180:
		await physics_frame
	print("ROADSTER speed=", bike.current_speed, " travelled=", bike.global_position.distance_to(start), " contacts=", bike.wheel_contacts)
	check(bike.current_speed > 3, "Roadster must accelerate beyond 10.8 km/h")
	check(bike.global_position.distance_to(start) > 4, "Roadster must translate under throttle")
	var bars := bike.find_child("Steering_Assembly", true, false) as Node3D
	check(bars != null and bars.get_parent() == bike, "Steering assembly must be bound as the handlebars")
	bike.set_touch_move_input(Vector2(0.4, -1))
	for i in 60:
		await physics_frame
	if bars:
		print("ROADSTER handlebar yaw=", snappedf(bars.rotation.y, 0.001), " rake_x=", snappedf(bars.rotation.x, 0.001))
		check(absf(bars.rotation.y) > 0.01, "Handlebars must turn with steering input")
		check(absf(bars.rotation.x + deg_to_rad(25.0)) < 0.05, "Handlebars must keep the 25 degree rake while steering")
	check(bike.global_basis.y.dot(Vector3.UP) > 0.7, "Bike balance assistance must prevent falling over")
	bike.set_driving_enabled(false)
	for i in 5:
		await physics_frame
	check(not bike.get_node("EngineAudio").engine_running, "Parked roadster engine muted")
	print("PASS retro roadster regression" if failures == 0 else "FAIL retro roadster regression")
	quit(0 if failures == 0 else 1)

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)
