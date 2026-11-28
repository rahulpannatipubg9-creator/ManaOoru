class_name WaterInfrastructure
extends Node3D

## Park municipal water tankers at clear roadside spots near mapped water facilities.

const TANKER_BLUE := Color("#2d79b8")
const TANKER_CAB := Color("#f2f2ed")

var tanker_count := 0

func build(world: Node, data: MapData) -> void:
	name = "WaterInfrastructure"
	if OS.has_feature("android"):
		return
	for building in data.buildings:
		if building.tags.get("man_made") != "water_tower":
			continue
		var center := _centroid(building.points)
		if tanker_count < 2:
			_add_tanker(world, center)

func _add_tanker(world: Node, near: Vector2) -> void:
	var road: Dictionary = world.signage._nearest_road(near, 90.0)
	if road.is_empty():
		return
	var normal: Vector2 = road.normal
	var spot: Vector2 = road.point + normal * (road.half_width + 3.0)
	if not world.buildings.is_clear(spot, 4.5):
		spot = road.point - normal * (road.half_width + 3.0)
	if not world.buildings.is_clear(spot, 4.5):
		return
	var ground: float = world.ground_height(spot)
	var yaw := atan2(road.direction.x, road.direction.y)
	var tanker := Node3D.new()
	tanker.name = "MunicipalWaterTanker"
	add_child(tanker)
	_box(tanker, Vector3(spot.x, ground + 0.65, spot.y), Vector3(2.25, 1.1, 7.2), yaw, Color("#43484b"))
	var cab: Vector2 = spot + road.direction * 2.6
	_box(tanker, Vector3(cab.x, ground + 1.15, cab.y), Vector3(2.15, 1.9, 1.9), yaw, TANKER_CAB)
	var tank := CylinderMesh.new()
	tank.top_radius = 1.0
	tank.bottom_radius = 1.0
	tank.height = 4.25
	tank.radial_segments = 14
	var mesh := _add_mesh(tanker, tank, Vector3(spot.x - road.direction.x * 0.65, ground + 1.75, spot.y - road.direction.y * 0.65), TANKER_BLUE)
	mesh.rotation = Vector3(0.0, yaw, PI * 0.5)
	for side in [-0.85, 0.85]:
		for along in [-2.25, 2.25]:
			var wheel: Vector2 = spot + road.direction * along + normal * side
			_cylinder(tanker, Vector3(wheel.x, ground + 0.42, wheel.y), 0.42, 0.28, Color("#222426"), Vector3(PI * 0.5, yaw, 0.0))
	tanker_count += 1

func _add_mesh(parent: Node3D, mesh: Mesh, position: Vector3, color: Color) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.position = position
	instance.material_override = _material(color)
	parent.add_child(instance)
	return instance

func _box(parent: Node3D, position: Vector3, size: Vector3, yaw: float, color: Color) -> void:
	var mesh := BoxMesh.new()
	mesh.size = size
	var instance := _add_mesh(parent, mesh, position, color)
	instance.rotation.y = yaw

func _cylinder(parent: Node3D, position: Vector3, radius: float, height: float, color: Color, rotation := Vector3.ZERO) -> void:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	mesh.radial_segments = 10
	var instance := _add_mesh(parent, mesh, position, color)
	instance.rotation = rotation

static func _material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.7
	return material

static func _centroid(points: PackedVector2Array) -> Vector2:
	var center := Vector2.ZERO
	for point in points:
		center += point
	return center / points.size()
