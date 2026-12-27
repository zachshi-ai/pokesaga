extends "res://tools/test_world_walks.gd"
## Use audit_field_upgrade.py to sample changed squares in an older APK.
## Exercise resume_footing, load the real regional geometry and test that
## a player can walk away. No progress flags or existing saves are written.
var saved_revision := 0
var examined := 0
var moved := 0
var wet := 0
var warnings := {}
var trace: FileAccess

func problem(key:String, old:Vector2i, fresh:Vector2i)->void:
	var message := "%s %s %s -> %s"%[key,current,old,fresh]
	if not warnings.has(key):warnings[key]=0
	warnings[key]+=1
	if int(warnings[key])<=6:print(message)
	if trace:trace.store_line(message)

func probe(old:Vector2i, afloat:bool)->void:
	examined+=1
	if afloat:wet+=1
	world.player_pos=vec(world.map_data.spawn)
	world.surfing=false
	world.bike=false
	var tile:Vector2i=world.resume_footing(old, afloat, saved_revision)
	if world.map_data.get("source_id","")==load("res://core/sinnoh_amity.gd").PARK:
		tile=load("res://core/sinnoh_amity.gd").return_to_bank(world,tile,{})
	if old!=tile:moved+=1
	world.player_pos=tile
	world.last_elevation=world.elevation_at(tile)
	world.surfing=afloat and world.is_water(tile)
	world.bike=world.surfing and world.map_data.region in ["galar","armor","crown"]
	if not Rect2i(Vector2i.ZERO,world.tile_size).has_point(tile):
		problem("outside",old,tile)
	elif saved_revision>=1 and afloat and not world.is_water(tile):
		problem("beached",old,tile)
	elif world.is_water(tile) and not afloat:
		problem("soaked",old,tile)
	elif not world.surfing and world.is_blocked(tile):
		problem("occupied",old,tile)
	elif world.is_waterfall(tile) or world._blocked_by_object(tile):
		problem("obstacle",old,tile)
	elif not world.warp_at(tile).is_empty() and not (world.map_data.get("hoenn_art",{}).get("rift",{}).get("folded",false)
			and (world.warp_at(tile).get("mechanism","") == "distortion_lift" or
			world.warp_at(tile).get("trigger","") in world.WARP_DIR)):
		# The rift's lift needs A and the directional edge tiles need
		# a movement input. Reloading an occupied platform is safe.
		problem("on_exit",old,tile)
	elif not DIR.keys().any(func(d):return world.can_step(d)):
		problem("stuck",old,tile)
	elif tile!=world.resume_footing(tile,world.surfing,1):
		problem("second_load",old,tile)

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if not args or not FileAccess.file_exists(args[0]):
		push_error("Pass the sample file from tools/audit_field_upgrade.py after --")
		quit(2)
		return
	var report:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	if args.size()>1:trace=FileAccess.open(args[1],FileAccess.WRITE)
	if args.size()>2:saved_revision=int(args[2])
	db=root.get_node("Data")
	world=Walker.new()
	root.add_child(world)
	var region:=""
	var count:=0
	for row in report.maps:
		if region!=row[0]:
			region=row[0]
			if region in ["bw","b2"]:db.set_unova_era(region)
			print("checking ",region," after ",examined," samples")
		current=row[2]
		var m:Dictionary=db.load_map(row[1],current)
		if m.is_empty():
			problem("map",Vector2i.ZERO,Vector2i.ZERO)
			continue
		world.taken={"u2_started":region=="b2","g_water_bike":true,"a_version":"ultra_moon",
			"g_version":"sword","k_badge_3":true,"k_badge_8":true}
		world.load_map(m)
		world.finish_walk()
		for xy in row[3]:probe(vec(xy),false)
		for xy in row[4]:probe(vec(xy),true)
		count+=1
	if trace:trace.close()
	if count!=report.stats.changed or examined!=report.stats.dry+report.stats.wet or count<1:
		warnings["coverage"]=1
	print("FIELD UPGRADE ","PASS" if warnings.is_empty() else "FAIL"," maps=",count,
		" revision=",saved_revision," positions=",examined," moved=",moved," water=",wet," issues=",warnings)
	world.queue_free()
	quit(int(not warnings.is_empty()))
