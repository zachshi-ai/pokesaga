extends "res://tools/test_unova_districts.gd"
## Every quay at every story phase. Use the real gate, step, enter,
## take the gangway back and ensure the cached water was never changed.
const DOCKS := [
	["pwt","frigate_driftveil",39,46,9,29,"u2_pwt"],
	["21","frigate_seaside",32,49,9,29,"u2_crustle"],
	["21","frigate_seaside",32,39,13,6,"u2_crustle"],
	["b2_zone_233","frigate_giant",42,49,23,29,"u2_chasm"],
	["b2_zone_238","frigate_p2",25,12,9,29,"u2_champion"]]
var variants:=0
var blocked_sea:=0

func harbour(row:Array,phase:int)->void:
	var key: String=row[0]
	current="unova_"+key
	var flags:Dictionary=game._flags()
	flags.merge({"u2_started":true,"u1_memory":false,"u1_started":true,"u1_ghetsis":true,
		"u2_mchn":phase>=1,"u2_ship_ice":phase>=2,"u2_champion":phase==3,
		"u2_badge_5":true,"u2_shadow":true,"u2_crustle":true,"u2_pwt":true,"u2_chasm":true,
		"u2_frigate_port":true,"u2_board_ship":true,"u2_surf":true},true)
	var map:Dictionary=db.load_map("unova",current)
	var present:=int(map.unova_berth.index)==phase
	var start:=Vector2i(row[2]-1,row[3])
	world.taken=flags
	world.load_map(map)
	world.refresh_story_actors(flags)
	world.warp_to(start)
	world.finish_walk()
	world.running=true
	if world.map_data.ship_present!=present:report("ship visual period "+str(phase))
	var layers:Array=world.map_data.hoenn_art.berth_layers
	if layers.size()!=map.unova_berth.stops.size()+int(present):report("pier count")
	if ("launch.png" in layers[0][0])!=present:report("incorrect hull visibility")
	if map.hoenn_art.has("berth_layers"):report("map cache mutated")
	for point in map.unova_berth.blocked:
		if bool(map.physics.water[int(point[1])][int(point[0])])!=true:report("lost sea in cache")
		if world.is_water(vec(point))==present:report("surf under hull or lingering empty collider")
		if present and not world.is_blocked(vec(point)):report("no ship collision")
		blocked_sea+=1
	variants+=1
	if not issues.is_empty():return
	if not present or phase!=3:
		if present:flags[row[6]]=false
		if not world.step(Vector2i.RIGHT):report("no gangway trigger")
		world.tick_walk(1.)
		if world.map_data.id!=current or game._dialogs.is_empty():report("entered before vessel / unlocked story")
		else:denied+=1
		game._close_all_dialogs()
		if not present:return
		flags[row[6]]=true
		seek(start.x,start.y)
	if key=="21":
		seek(31,44)
		seek(start.x,start.y)
	leave(Vector2i.RIGHT,row[1],row[4],row[5])
	await preload("walk_photo.gd").save(self,str(row[1])+"-"+str(row[4]))
	leave(Vector2i.RIGHT if row[4]==13 else Vector2i.LEFT,key,start.x,start.y)
	if issues.is_empty() and not world.map_data.get("ship_present",false):report("ship not present on exit")

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	era="b2"
	db.set_unova_era(era)
	world=game.world
	for phase in 4:
		for row in DOCKS:
			if issues.is_empty():await harbour(row,phase)
	Save.clear_test_slot()
	if transitions!=10 or denied!=19 or variants!=20 or blocked_sea==0:report("incomplete dock test")
	print("UNOVA MOORINGS ", "PASS" if issues.is_empty() else "FAIL", " variants=",variants," walk=",steps," warps=",transitions," denied=",denied," hull and sea cells=",blocked_sea)
	quit(0 if issues.is_empty() else 1)
