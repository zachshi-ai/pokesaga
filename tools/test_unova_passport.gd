extends "res://tools/test_unova_pastures.gd"
## All eight seals, the alternate east arch and return lanes. Deliberately
## incomplete badges here, real earned badges in the campaign replay.
var inspected:=0
var eastern:=0
var rails:=0
var slopes:=0

func summit(index:int,xy:Vector2i,door:Vector2i,target:String,arrival_xy:Vector2i)->void:
	var flag:="u1_badge_"+str(index)
	if not issues.is_empty():return
	game._flags()[flag]=false
	world.refresh_story_actors(game._flags())
	var clerk:Dictionary=world._npc_at(Vector2i(19,8))
	if clerk.get("seal","")!=flag or clerk.lines[0]!=clerk.sealed:
		report("inspector "+str(index)+" "+str(clerk).left(112));return
	read_at(19,9,"up")
	if not seek(xy.x,xy.y):return
	locked(door-xy)
	if world.walk_carry!=0.0 or world.walking:report("kept running into a locked door");return
	progress(flag)
	var after:Dictionary=world._npc_at(Vector2i(19,8))
	if after.lines[0]==after.sealed:report("refused after badge");return
	leave(door-xy,target,arrival_xy.x,arrival_xy.y)
	inspected+=1

func route()->void:
	load_walk(zone(132),Vector2i(4,2))
	leave(Vector2i.UP,"10",14,30)
	person(48,24,"u1_badge_8_48_24")
	progress("u1_master_ball")
	person(51,22,"u1_last_rival")
	person(51,23,"u1_last_rival_guest1")
	seek(51,24)
	cross(56,22,false)
	seek(82,12)
	locked(Vector2i.UP)
	seek(51,24)
	progress("u1_last_rival")
	person(51,22,"")
	person(51,23,"")
	read_at(16,28,"up")
	take_loot(21,18)
	take_loot(17,16)
	seek(52,19)
	seek(56,20,true)
	cross(56,22,true)
	seek(56,25,true)
	seek(56,19,true)
	seek(34,10,true)
	cross(30,10,true)
	seek(24,10,true)
	seek(30,7,true)
	cross(30,10,false)
	seek(30,4)
	take_loot(38,3)
	take_loot(41,4)
	take_loot(40,17)
	if not seek(39,17):return
	if not world.step(Vector2i.DOWN) or not world.jumping:report("failed to jump");return
	world.tick_walk(1.)
	if world.player_pos!=Vector2i(39,19):report("missed ledge");return
	slopes+=1
	seek(74,22)
	if not world.step(Vector2i.DOWN) or not world.jumping:report("failed second jump");return
	world.tick_walk(1.)
	if world.player_pos!=Vector2i(74,24):report("bad second landing");return
	slopes+=1
	take_loot(76,25)
	seek(82,12)
	leave(Vector2i.UP,zone(356),14,24)

func checks()->void:
	for index in range(1,9):
		if not issues.is_empty():return
		var x:=15 if index==3 else 14 if index==6 else 13
		if index==2:
			cross(15,14,false)
			seek(10,12)
			seek(10,14,true)
			cross(15,14,true)
			seek(20,14,true)
			seek(19,9,true)
		if index==3:
			if not seek(15,18):return
			if world.tile_at(world.player_pos)!=11:report("wrong maze terrain");return
		if index==7:
			if not seek(14,14):return
			if world.step(Vector2i.LEFT):report("walked off the elevated bridge");return
			if not seek(16,14):return
			if world.step(Vector2i.RIGHT):report("walked off the open side");return
			rails+=2
		if not seek(15,16):return
		await field_view("seal-"+str(index))
		if index==5:
			for lane in [16,17]:
				summit(index,Vector2i(lane,8),Vector2i(lane,7),zone(361),Vector2i(16,20))
				leave(Vector2i.DOWN,zone(360),16,8)
				eastern+=1
		summit(index,Vector2i(13,8),Vector2i(13,7),zone(356+index),Vector2i(x,20))
		resume()
	seek(15,14)
	await field_view("seal-9")
	seek(15,4)
	leave(Vector2i.UP,"victory",48,65)
	resume()
	leave(Vector2i.DOWN,zone(364),15,4)
	for index in range(8,0,-1):
		if not issues.is_empty():return
		var x:=15 if index==3 else 14 if index==6 else 13
		if not seek(x,20):return
		game._flags()["u1_badge_"+str(index)]=false
		leave(Vector2i.DOWN,zone(355+index),13,8)
		game._flags()["u1_badge_"+str(index)]=true
	seek(14,24)
	leave(Vector2i.DOWN,"10",82,12)
	seek(14,30)
	leave(Vector2i.DOWN,zone(132),4,2)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	world=game.world
	era="bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_surf":true,"u1_hm_3":true},true)
	for i in range(1,9):game._flags()["u1_badge_"+str(i)]=true
	route()
	await checks()
	Save.clear_test_slot()
	if inspected!=10 or gates!=11 or eastern!=2 or rails!=2 or slopes!=2:report("short trip")
	print("UNOVA PASSPORT ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" gates=",inspected," refusals=",gates," returns=",eastern," ledges=",slopes," rails=",rails,
		" actors=",actors," signs=",signs," decks=",decks," channels=",crossings," supplies=",gathered," saves=",restores)
	quit(0 if issues.is_empty() else 1)
