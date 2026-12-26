extends "res://tools/test_native_streets.gd"
## Start outside Survival Area with the required story flags and use the
## same field controller from the first climb to the cave, then ride back.
const Save=preload("res://core/save_game.gd")
var Side
var game
var climbs:=0
var hops:=0
var pads:=0
var events:=0

func road()->PackedByteArray:
	var m:Dictionary=world.map_data
	var bytes:=ceili((world.tile_size.x*world.tile_size.y)/8.0)
	return Marshalls.base64_to_raw(m.footpaths).decompress(bytes,FileAccess.COMPRESSION_DEFLATE)

func seek(x:int,y:int,surf:=false)->bool:
	if not issues.is_empty():return false
	return go(Vector2i(x,y),road(),surf)

func crossing(d:Vector2i,name:String,x:int,y:int)->void:
	if not issues.is_empty():return
	if not press_step(d):
		report("no transfer "+str(world.player_pos))
		return
	world.tick_walk(1.)
	if world.walking:world.tick_walk(1.) # door exit animation
	current=world.map_data.id
	transitions+=1
	if current!="sinnoh_"+name or world.player_pos!=Vector2i(x,y):
		report("wrong landing "+str(world.player_pos)+" wanted "+name+" "+str(Vector2i(x,y)))
	game._close_all_dialogs()

func rock(d:Vector2i,x:int,y:int)->void:
	if not issues.is_empty():return
	world.facing=DIR[d]
	if world.can_step(d) or not world.climb_up() or world.player_pos!=Vector2i(x,y):
		report("cliff "+str(world.player_pos)+" wanted "+str(Vector2i(x,y)))
	climbs+=1
	world.finish_walk()

func jump(d:Vector2i,x:int,y:int,ramp:=false)->void:
	if not issues.is_empty():return
	if ramp:
		world.bike=false
		if world.can_step(d) or world.step(d):report("walked across gap")
		game._toggle_bike()
		if not world.bike:report("could not mount bike")
		game._flags().s_bike=false
		if world.can_step(d):report("cross-region bicycle on ramp")
		game._flags().s_bike=true
		world.npcs.append({"at":[x,y],"local_id":"blocked_landing"})
		if world.can_step(d):report("occupied ramp landing")
		world.npcs.pop_back()
		pads+=1
	if not world.hop_wanted(d) or not world.step(d) or not world.jumping:
		report("no jump from "+str(world.player_pos))
		return
	world.tick_walk(1.)
	hops+=1
	if world.player_pos!=Vector2i(x,y) or world.can_step(-d):
		report("bad jump or reversible ledge at "+str(world.player_pos))

func story(actors:Array,key:String)->void:
	if not issues.is_empty():return
	for tile in actors:
		if world._npc_at(vec(tile)).is_empty():report("absent "+str(tile))
	if not Side.step(game) or not game._flags().get(key,false):report("no encounter "+key)
	game._close_all_dialogs()
	for tile in actors:
		if not world._npc_at(vec(tile)).is_empty():report("did not leave "+str(tile))
	if not Save.load_game().flags.get(key,false):report("did not save "+key)
	events+=1

func cliffs()->void:
	seek(14,22)
	rock(Vector2i.UP,14,16)
	seek(18,16)
	rock(Vector2i.DOWN,18,20)
	seek(28,19)
	rock(Vector2i.UP,28,13)
	seek(33,11)
	rock(Vector2i.DOWN,33,20)
	seek(50,21)
	seek(67,20,true)
	seek(87,17,true)
	seek(81,0)
	crossing(Vector2i.UP,"227",17,63)

func foothills()->void:
	seek(25,49)
	jump(Vector2i.LEFT,21,49,true)
	seek(18,53)
	jump(Vector2i.LEFT,14,53,true)
	seek(14,55)
	jump(Vector2i.DOWN,14,57)
	seek(3,50)
	story([[2,49],[3,49]],"s_227_camp")
	seek(4,47)
	crossing(Vector2i.UP,"route_227_house",4,8)
	crossing(Vector2i.DOWN,"227",4,47)
	if not issues.is_empty():return
	if not world._npc_at(Vector2i(3,49)).is_empty():report("rival returned after house")
	seek(22,20)
	story([[22,19]],"s_227_buck")
	seek(24,4)
	jump(Vector2i.DOWN,24,6)
	seek(24,8)
	jump(Vector2i.DOWN,24,10)
	seek(29,0)
	crossing(Vector2i.UP,"stark",29,31)
	seek(16,11)
	story([[6,8],[6,9]],"s_stark_approach")
	seek(14,7)
	crossing(Vector2i.UP,"stark_mountain_room_1",20,29)

func downhill()->void:
	crossing(Vector2i.DOWN,"stark",14,7)
	seek(12,25)
	rock(Vector2i.DOWN,12,30)
	seek(6,31)
	crossing(Vector2i.DOWN,"227",6,0)
	seek(6,4)
	jump(Vector2i.DOWN,6,6)
	seek(13,49)
	jump(Vector2i.DOWN,13,51)
	seek(14,55)
	jump(Vector2i.DOWN,14,57)
	seek(14,59)
	jump(Vector2i.DOWN,14,61)
	seek(17,63)
	crossing(Vector2i.DOWN,"226",81,0)
	seek(87,17)
	seek(67,20,true)
	seek(50,21,true)
	seek(33,20)
	rock(Vector2i.UP,33,11)
	seek(28,13)
	rock(Vector2i.DOWN,28,19)
	seek(18,20)
	rock(Vector2i.UP,18,16)
	seek(14,16)
	rock(Vector2i.DOWN,14,22)
	seek(0,18)

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	world=game.world
	game._close_all_dialogs()
	game._flags().merge({"s_started":true,"s_champion":true,"s_national_dex":true,"s_bike":true,
		"s_fight_area_tag":true,"s_surf":true,"s_badge_7":true},true)
	game._give_item("自行车",1,"key")
	era="sinnoh"
	current="sinnoh_226"
	world.taken=game._flags()
	world.load_map(db.load_map("sinnoh",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(0,18))
	world.finish_walk()
	world.running=true
	cliffs()
	foothills()
	downhill()
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("STARK APPROACH ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," cliffs=",climbs," jumps=",hops," ramps=",pads," surf=",afloat," events=",events," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
