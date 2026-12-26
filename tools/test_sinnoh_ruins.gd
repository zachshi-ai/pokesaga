extends "res://tools/test_wayward_cycle.gd"
## Use the original warp square, facing and in-game actions. Probe both
## branches of adaptive entrances, including the same threshold on revisit.
var count_rooms:={}
var letters:=0
var plates:=0
var panels:=0

func load_start(name:String,x:int,y:int)->void:
	if not issues.is_empty():return
	current="sinnoh_"+name
	world.load_map(db.load_map("sinnoh",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(x,y))
	world.finish_walk()
	world.running=true
	world.surfing=false
	if world.is_blocked(world.player_pos):report("bad access position")

func press_step(direction:Vector2i)->bool:
	if world.map_data.hoenn_art.has("sanctum") and world.warp_at(world.player_pos).is_empty():
		var pos:Vector2i=world.player_pos
		game._move(DIR[direction])
		return world.player_pos!=pos
	return super.press_step(direction)

func leave(x:int,y:int,dir:Vector2i,mid:String,a:int,b:int)->void:
	if not seek(x,y):return
	count_rooms[current]=true
	crossing(dir,mid,a,b)

func tablet()->void:
	if not seek(5,2):return
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("inscription missing")
	game._close_all_dialogs()
	panels+=1

func branch(door:Dictionary)->void:
	var hall:=current.trim_prefix("sinnoh_")
	var dest:String=door.to.map.trim_prefix("sinnoh_")
	var d:=Vector2i.RIGHT if door.trigger=="right" else Vector2i.LEFT
	leave(door.at[0],door.at[1],d,dest,door.to.at[0],door.to.at[1])
	if not issues.is_empty():return
	if dest.contains("room_1_northwest"):take(3,4,Vector2i.UP,"FIRE_STONE",true)
	elif dest.contains("room_3_southwest"):take(3,4,Vector2i.UP,"WATER_STONE",true)
	elif dest.contains("room_5_southeast"):take(4,4,Vector2i.UP,"THUNDERSTONE",true)
	else:seek(5 if int(door.to.at[0])==2 else 4,4)
	leave(door.to.at[0],door.to.at[1],-d,hall,door.at[0],door.at[1])

func halls()->void:
	load_start("solaceon",51,15)
	crossing(Vector2i.UP,"ruins",5,11)
	tablet()
	# The route in the entrance inscription. The unmarked alcoves
	# are all visited along the way, then descend to the offerings.
	var down:=[[6,3,4,3],[4,10,6,10],[6,3,4,10],[4,3,6,3],[2,3,6,3],[4,10,8,3]]
	for i in down.size():
		if not issues.is_empty():return
		for w in world.map_data.warps:
			if "dead" in w.to.map:branch(w)
		var leg:Array=down[i]
		var d:=Vector2i.RIGHT if leg[0]==6 else Vector2i.LEFT
		leave(leg[0],leg[1],d,"solaceon_ruins_room_%d"%(i+2),leg[2],leg[3])
	tablet()
	take(5,7,Vector2i.RIGHT,"HM05")
	take(5,7,Vector2i.LEFT,"NUGGET")
	take(5,9,Vector2i.RIGHT,"ODD_INCENSE")
	take(5,9,Vector2i.LEFT,"MIND_PLATE")
	if not game._flags().get("s_hm_5",false):report("mist HM absent")
	for i in range(down.size()-1,-1,-1):
		var leg:Array=down[i]
		var d:=Vector2i.LEFT if leg[0]==6 else Vector2i.RIGHT
		leave(leg[2],leg[3],d,"ruins" if i==0 else "solaceon_ruins_room_%d"%(i+1),leg[0],leg[1])
	leave(5,11,Vector2i.DOWN,"solaceon",51,15)

func tunnel()->void:
	if not issues.is_empty():return
	load_start("solaceon",53,12)
	if not world.step(Vector2i.UP):report("no approach to sealed exit")
	world.tick_walk(1.)
	world.finish_walk()
	if world.map_data.id!=current or game._dialogs.is_empty():report("tunnel unlocked from above")
	game._close_all_dialogs()
	load_start("214",9,30)
	var portals:={9:["ruin_maniac_cave_short",6],10:["ruin_maniac_cave_long",60],26:["maniac_tunnel",92]}
	for volume in portals:
		if not issues.is_empty():return
		while letters<volume:
			game.save_data.dex_variants["201|UNOWN_%s|none|"%char(65+letters)]=1
			letters+=1
		var name:String=portals[volume][0]
		var width:int=portals[volume][1]
		crossing(Vector2i.LEFT,name,width,7)
		if volume==9:take(3,3,Vector2i.RIGHT,"TM28")
		else:
			seek(width-3,3)
			if not world._npc_at(Vector2i(width-2,3)).is_empty():report("duplicate machine in longer mine")
			seek(4,7)
		if volume==26:
			leave(2,7,Vector2i.LEFT,"solaceon_ruins_maniac_tunnel_room",8,3)
			tablet()
			leave(5,11,Vector2i.DOWN,"solaceon",53,12)
			crossing(Vector2i.UP,"solaceon_ruins_maniac_tunnel_room",5,11)
			leave(8,3,Vector2i.RIGHT,"maniac_tunnel",2,7)
		leave(width,7,Vector2i.RIGHT,"214",9,30)

func altar(source:String,x:int,y:int,plain:String,special:String,prize:String)->void:
	if not issues.is_empty():return
	load_start(source,x,y)
	var members:=load("res://core/party.gd")
	var giant:Dictionary=members.make(486,80,[33])
	game.save_data.party=members.compact([giant])
	crossing(Vector2i.UP,plain,7,12)
	take(7,8,Vector2i.UP,prize)
	if not issues.is_empty():return
	var pos:=vec(world.map_data.objects[0].at)
	take(pos.x,pos.y+1,Vector2i.UP,"NUGGET",true)
	leave(7,12,Vector2i.DOWN,source,x,y)
	game.save_data.party[0].fateful_encounter=true
	crossing(Vector2i.UP,special,7,12)
	if not issues.is_empty():return
	var seen:={}
	for e in world.map_data.coord_events:
		if "_Dot" not in e.get("source_script",""):continue
		seek(e.at[0],e.at[1])
		if not issues.is_empty():return
		seen[e.source_script]=true
		var memory:Dictionary=Save.load_game().get("s_regi_floor",{})
		for key in seen:
			if key not in memory.get("dots",[]):report("plate not remembered "+key)
		if not is_instance_valid(world.sanctum_lights) or world.sanctum_lights.lit.size()!=memory.dots.size():
			report("floor and memory disagree")
		plates+=1
	world._rebuild()
	game._refresh_scene()
	if world.sanctum_lights.lit.size()!=7:report("rebuilt floor lost lamps")
	seek(7,2)
	leave(7,12,Vector2i.DOWN,source,x,y)
	if game.save_data.has("s_regi_floor"):report("ritual leaked to another chamber")

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	game._flags().merge({"s_started":true,"s_champion":true,"s_national_dex":true},true)
	for event in load("res://core/sinnoh_campaign.gd").data().events:game._flags()[event.id]=true
	world.taken=game._flags()
	game.save_data.js_repel=700
	game.save_data.dex_variants={}
	halls()
	tunnel()
	altar("228",17,20,"route_228_rock_peak_ruins","rock_peak_ruins","HARD_STONE")
	altar("iron_island_b3f",14,1,"iron_island_iron_ruins","iron_ruins","METAL_COAT")
	altar("mt_coronet_1f_north_room_2",15,16,"mt_coronet_iceberg_ruins","iceberg_ruins","NEVERMELTICE")
	if finds!=14 or count_rooms.size()!=28 or plates!=21 or panels!=3:report("incomplete traversal")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("SINNOH RUINS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," rooms=",count_rooms.size(),
		" plates=",plates," panels=",panels," pickups=",finds," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
