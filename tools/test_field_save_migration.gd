extends SceneTree
## A redraw may place a wall on an old coordinate. Nearby disconnected floors, NPCs, warp cells,
## and dry-land saves that became water must not capture the restored player.
class Reader extends "res://core/world.gd":
	func _ready() -> void: pass
	func _rebuild(_story_flags: Variant = null) -> void: pass

func _initialize() -> void:
	call_deferred("check")

func check() -> void:
	var field := Reader.new()
	root.add_child(field)
	var tiles := []
	for y in 8:
		var row := []
		for x in 10:
			row.append(1 if x in [0,9] or y in [0,7] or x==5 else 0)
		tiles.append(row)
	tiles[2][3]=2
	field.load_map({"id":"migration_room","region":"galar","size":[10,8],"spawn":[1,1],"tiles":tiles,
		"npcs":[{"at":[2,3]}],"warps":[{"at":[4,3],"to":{"region":"galar","map":"galar_1","at":[1,1]}}]})
	var ok := true
	for old in [Vector2i(3,2),Vector2i(2,3),Vector2i(4,3),Vector2i(6,4),Vector2i(12,12)]:
		var fresh := field.restored_field_position(old,false)
		if fresh.x>=5 or field.is_water(fresh) or field.is_blocked(fresh) or not field.warp_at(fresh).is_empty(): ok=false
	ok = ok and field.restored_field_position(Vector2i(3,2),true)==Vector2i(3,2)
	ok = ok and field.restored_field_position(Vector2i(4,5),false)==Vector2i(4,5)
	# A Kalos lift may have delivered the player to a platform without a walking connection.
	field.map_data["kalos_furniture_feet"] = [[5,4]]
	ok = ok and field.restored_field_position(Vector2i(6,4),false)==Vector2i(6,4)
	var moved := field.restored_field_position(Vector2i(5,4),false)
	ok = ok and moved.x < 5 and not field.is_blocked(moved)
	# The spawn is on a sandbar. A pre-upgrade player can only walk out via
	# the left pier. The right puddle is cut off even after earning the bike.
	var coast := []
	for y in 7:
		var row := []
		for x in 14:
			row.append(1 if x==0 or x>=10 or y in [0,6] else 2 if x in [4,5,6] else 0)
		coast.append(row)
	coast[2][12]=2
	coast[3][0]=0
	field.load_map({"id":"old_coast","region":"armor","size":[14,7],"spawn":[8,3],"tiles":coast,
		"street_plan":1,"street_shores":[[1,3]],"street_actors":[[2,3]],
		"npcs":[{"at":[2,4]}],"warps":[{"at":[0,3],"to":{"region":"armor","map":"armor_fields","at":[1,1]}}]})
	for old in [Vector2i(8,3),Vector2i(5,2),Vector2i(2,3),Vector2i(0,3),Vector2i(2,4)]:
		var point := field.restored_field_position(old,true)
		ok = ok and point.x in [1,2,3] and point!=Vector2i(2,3) and not field.is_blocked(point)
	ok = ok and field.restored_field_position(Vector2i(1,3),false)==Vector2i(1,3)
	field.taken.g_water_bike=true
	ok = ok and field.restored_field_position(Vector2i(5,2),true)==Vector2i(5,2)
	ok = ok and field.restored_field_position(Vector2i(8,3),false)==Vector2i(8,3)
	ok = ok and field.restored_field_position(Vector2i(2,3),false)!=Vector2i(2,3)
	ok = ok and field.restored_field_position(Vector2i(12,2),true).x==9
	ok = ok and not field.is_water(field.restored_field_position(Vector2i(5,2),false))
	# The stored ticket has its own revision, independent of the current save.
	field.map_data.street_relocations=[[[1,3],[3,4]]]
	field.arrive({"at":[1,3],"return_revision":0})
	ok = ok and field.player_pos==Vector2i(3,4)
	field.arrive({"at":[1,3],"return_revision":1})
	ok = ok and field.player_pos==Vector2i(1,3)
	field.arrive({"at":[5,2],"return_revision":1,"surf_arrival":true})
	ok = ok and field.player_pos==Vector2i(5,2) and field.surfing
	# An enclosed patch, even a spacious one, is not a second trailhead.
	field.load_map({"id":"blind","region":"kalos","tiles":tiles,"size":[10,8],"spawn":[1,1],
		"street_plan":1,"footpaths":{},"npcs":[],"warps":[]})
	ok = ok and field.street_landing(Vector2i(7,3),false).x<5
	# A previous visit to a moon-island pool could leave the player on blue
	# pixels. Both new crossings must stay accessible from the forest door.
	field.surfing=false
	var db=root.get_node("Data")
	for id in ["sinnoh_fullmoon_island_forest","sinnoh_newmoon_island_forest"]:
		field.load_map(db.load_map("sinnoh",id))
		var full:bool=id.contains("fullmoon")
		var old:=Vector2i(19,15) if full else Vector2i(14,13)
		var bridge:=Vector2i(16,18) if full else Vector2i(16,16)
		var dry:=field.street_landing(old,false)
		ok = ok and field.map_data.get("street_plan",0)==1 and field.is_blocked(old)
		ok = ok and dry!=old and not field.is_blocked(dry) and field.warp_at(dry).is_empty()
		ok = ok and field.street_landing(bridge,false)==bridge
		field.arrive({"at":[old.x,old.y],"platinum_native":true,"return_revision":0})
		ok = ok and field.player_pos==dry and not field.surfing
	# Connecting Cave has three separate sections before Strength. The
	# current map spawn cannot reach either outer entrance on foot.
	field.load_map(db.load_map("kalos","kalos_cave"))
	for origin in [Vector2i(15,14),Vector2i(67,23),Vector2i(49,50)]:
		var chosen:Vector2i=field.resume_footing(origin,false,0)
		if chosen!=origin:
			print("tunnel ",origin," was sent to ",chosen)
			ok=false
		field.arrive({"at":[origin.x,origin.y],"kalos_native":true,"return_revision":0})
		ok=ok and field.player_pos==origin and field._dry_exit(origin)
	for stone in [Vector2i(39,29),Vector2i(40,29),Vector2i(52,37),Vector2i(52,38)]:
		var relocated:Vector2i=field.resume_footing(stone,false,0)
		ok=ok and relocated!=stone and not field._blocked_by_object(relocated) and not field.is_hole(relocated)
	if ok:print("REGIONAL FIELD SAVE MIGRATION PASS")
	else:push_error("REGIONAL FIELD SAVE MIGRATION FAIL")
	quit(0 if ok else 1)
