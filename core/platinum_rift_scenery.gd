extends Node2D
## Visibility groups and facing-sensitive triggers from Platinum's Distortion World overlay.

# A rotating DS plate can share the projected coordinates of its lip.
# Keep the original show/hide groups. Use an inset glint on the open
# floor, reserving full-size floating rock silhouettes for empty sky.
class Reflection extends Sprite2D:
	var water:=false
	var vine:=false
	func _draw()->void:
		var shade:=Color("414167" if not water else "2b4665")
		var spark:=Color("a1bfdb" if water else "f6c594")
		for i in [-1,1]:
			draw_line(Vector2(2*i,2),Vector2(4*i,0),shade,2.)
			draw_line(Vector2(2*i,1),Vector2(4*i,-1),spark,1.)
			if vine:
				draw_line(Vector2(3*i,-3),Vector2(4*i,-6),Color("68b9bf"),2.)
		draw_rect(Rect2(-1,-4,2,2),Color("fff5da"))

const FACING := ["up", "down", "left", "right"]
var actors: Dictionary = {}
var rules: Array
var world
var active_mask: int
var previous := Vector2i(-1, -1)
var previous_facing := ""

func setup(owner_world, plan: Dictionary) -> void:
	world = owner_world
	rules = plan.triggers
	active_mask = int(world.taken.get("pl_rift_scenery", {}).get(world.map_data.id, plan.visible))
	for row in plan.sprites:
		var pos:=Vector2i(int(row[1]),int(row[2]))
		var anchor:=Vector2(pos*16)+Vector2(8,8)
		var sprite:Sprite2D
		var open_sky:=true
		var art:Texture2D=load(row[5])
		var top:=Vector2i(anchor)+Vector2i(int(row[3]),int(row[4]))
		var end:=top+Vector2i(art.get_size())-Vector2i.ONE
		if plan.get("folded",false):
			for x in range(top.x>>4,(end.x>>4)+1):
				for y in range(top.y>>4,(end.y>>4)+1):
					var tile:=Vector2i(x,y)
					if not world.blocked_by_terrain(tile) or world.is_water(tile):open_sky=false
		if open_sky:
			sprite=Sprite2D.new()
			sprite.centered=false
			sprite.texture=art
			sprite.position=Vector2(top)
			if plan.get("folded",false):sprite.modulate=Color(0.80,0.83,1.,0.66)
		else:
			var light:=Reflection.new()
			light.water=world.is_water(pos)
			light.vine="vine" in str(row[5])
			light.position=anchor+Vector2(-4,-3)
			sprite=light
		# A walkable platform sits beneath the player's feet, even on its lowest edge.
		sprite.z_index = 1
		add_child(sprite)
		var group := int(row[0])
		if not actors.has(group):
			actors[group] = []
		actors[group].append(sprite)
		sprite.visible = (active_mask & (1 << group)) != 0
	set_process(not rules.is_empty())

func _process(_delta: float) -> void:
	if world.walking or (world.player_pos == previous and world.facing == previous_facing):
		return
	previous = world.player_pos
	previous_facing = world.facing
	var next := active_mask
	for rule in rules:
		if FACING[int(rule[1])] != previous_facing:
			continue
		var area := Rect2i(int(rule[3]), int(rule[4]), int(rule[5]), int(rule[6]))
		if area.has_point(previous):
			var bit := 1 << int(rule[0])
			next = (next | bit) if rule[2] else (next & ~bit)
	if next == active_mask:
		return
	for group: int in actors:
		if ((next ^ active_mask) & (1 << group)) != 0:
			for sprite: Sprite2D in actors[group]:
				sprite.visible = (next & (1 << group)) != 0
	active_mask = next
	world.taken.get_or_add("pl_rift_scenery", {})[world.map_data.id] = next
