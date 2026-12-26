extends Node2D
## Both trains move under the promenade. Clip cars to the actual windows,
## including a partial first or last carriage at the edge of every bay.
const ROOT := "res://assets/street_layers/architecture/train_"
const TRACKS := [9 * 16, 21 * 16]
const PERIOD := 636
const SPEED := [-104, 147]
var host
var bays: Array
var carriages: Array[Texture2D] = []
var glass: Texture2D
var elapsed := 0.0
var columns:Array=[]


func setup(world, windows: Array,open_tracks:Array=[]) -> void:
	host = world
	bays = windows
	columns=open_tracks
	z_index = 1
	for service in ["local", "express"]:
		carriages.append(load(ROOT + service + ".png"))
	glass = load(ROOT + "glass.png")


func _process(delta: float) -> void:
	elapsed = fmod(elapsed + delta, float(PERIOD))
	queue_redraw()


func _draw() -> void:
	if not is_instance_valid(host): return
	var focus := int(host.render_pos.y * 16)
	for bay in bays:
		var top := int(bay[0]) * 16
		var end := (int(bay[1]) + 1) * 16
		if top > focus + 272 or end < focus - 272: continue
		for i in 2:
			var x: int = TRACKS[i] if columns.is_empty() else int(columns[i])*16
			var texture := carriages[i]
			var h := texture.get_height()
			var offset := roundi(elapsed * SPEED[i]) + i * 213
			var origin := top - posmod(top - offset, PERIOD)
			if origin + h <= top: origin += PERIOD
			var start := maxi(origin, top)
			var size := mini(origin + h, end) - start
			if size > 0:
				var src_y := start - origin if i == 0 else h - (start - origin) - size
				draw_texture_rect_region(texture, Rect2(x + 2, start, 28, size if i == 0 else -size),
					Rect2(0, src_y, 28, size))
			if not columns.is_empty():continue
			for y in range(top, end, 32):
				draw_texture(glass, Vector2(x, y))
