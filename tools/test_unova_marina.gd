extends "res://tools/test_unova_tides.gd"
## Door alignment, local cast, signed seams, hidden and visible pickups.
var calls:=0
var meetings:=0
var room_talks:=0

func inspect_room(x:int,y:int,companion:=false)->void:
	if not seek(x,y):return
	if companion and not world._npc_at(Vector2i(x,y-1)).get("room_partner",false):
		report("missing house companion");return
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("nothing to examine at "+str(world.player_pos))
	else:room_talks+=1
	game._close_all_dialogs()

func stop(x:int,y:int,id:int)->void:
	if not seek(x,y+1):return
	leave(Vector2i.UP,zone(id),5,8)
	if id==468:inspect_room(3,8)
	if id==469:inspect_room(8,4,true)
	if id==470:inspect_room(5,4,true)
	seek(5,6)
	seek(5,8)
	leave(Vector2i.DOWN,"humilau",x,y+1)
	calls+=1

func take(x:int,y:int,id:int)->void:
	if not seek(x,y):return
	var key:="u_b2_pick_"+str(id)
	var object:Dictionary=world.object_at(Vector2i(x,y))
	if object.get("flag","")!=key:
		report("no pickup "+str(Vector2i(x,y)))
		return
	var label:String=load("res://core/unova_side.gd").item_name(object.unova_item)
	var old:int=game._bag_count(label)
	act("up")
	if not game._flags().get(key,false) or game._bag_count(label)<=old:report("lost "+key)
	else:collected+=1

func guide(x:int,y:int)->void:
	if not issues.is_empty():return
	var n:=0
	for row in world.npcs:
		if row.get("name")=="道馆向导":
			n+=1
			if vec(row.at)!=Vector2i(x,y):report("misplaced guide")
	if n!=(1 if x>=0 else 0):report("guide count "+str(n))
	else:meetings+=1

func leader()->void:
	if not seek(15,55):return
	if world._npc_at(Vector2i(15,56)).get("role","")!="u2_marlon":
		report("missing leader")
		return
	world.facing="down"
	game._on_action()
	for i in 12:
		if game._dialogs.is_empty():break
		game._dialogs[-1].advance()
	if not game._flags().get("u2_marlon",false):report("no meeting")
	if not world._npc_at(Vector2i(15,56)).is_empty():report("leader remained")
	guide(17,45)

func pier()->void:
	era="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_memory":false,
		"u2_started":true,"u2_champion":false,"u2_flight":true,"u2_undella":true,
		"u2_shadow":true,"u2_hm_3":true,"u2_marlon":false,"u2_badge_8":false},true)
	db.set_unova_era(era)
	load_walk(zone(471),Vector2i(2,5))
	leave(Vector2i.LEFT,"humilau",22,51)
	guide(21,50)
	for pos in [Vector2i(25,51),Vector2i(11,12),Vector2i(11,35),Vector2i(17,42),Vector2i(19,16)]:old_shore(pos)
	leader()
	resume()
	seek(15,45)
	leave(Vector2i.UP,"b2_gym_humilau",15,74)
	leave(Vector2i.DOWN,"humilau",15,45)
	seek(7,49)
	leave(Vector2i.UP,zone(472),6,18)
	seek(7,12)
	seek(6,18)
	leave(Vector2i.DOWN,"humilau",7,49)
	take(11,39,7171)
	stop(27,27,466)
	stop(9,25,467)
	stop(11,11,468)
	take(15,14,8208)
	stop(4,5,470)
	take(11,1,7164)
	stop(29,5,469)
	take(29,8,7304)
	seek(0,13)
	if not issues.is_empty():return
	if not world.step(Vector2i.LEFT):report("no checkpoint")
	world.tick_walk(1.)
	if world.map_data.id!=current:report("skipped badge check")
	else:denied+=1
	game._close_all_dialogs()
	game._flags().u2_badge_8=true
	world.refresh_story_actors(game._flags())
	guide(4,14)
	for y in [13,14,12]:
		seek(0,y)
		arrival(Vector2i.LEFT,"22",63,y,false)
		arrival(Vector2i.RIGHT,"humilau",0,y,false)
	game._flags().u2_crustle=true
	world.refresh_story_actors(game._flags())
	guide(-1,-1)
	seek(18,33)
	if not issues.is_empty():return
	if world.step(Vector2i.DOWN):report("walked off pier")
	seek(19,35,true)
	resume()
	seek(15,51,true)
	if world.surfing:report("wet on compass")
	for x in range(9,18):
		seek(x,62)
		if not issues.is_empty():return
		if world.step(Vector2i.DOWN):report("walked off beach")
		world.facing="down"
		world.toggle_surf()
		world.tick_walk(1.)
		arrival(Vector2i.DOWN,"21",x,0,true)
		arrival(Vector2i.UP,"humilau",x,63,true)
		seek(x,62,true)
		shore_checks+=1
	seek(22,51)
	leave(Vector2i.RIGHT,zone(471),2,5)
	resume()

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57])]
	world=game.world
	pier()
	if room_talks!=3:report("missing home interactions")
	Save.clear_test_slot()
	if calls!=5 or collected!=4 or meetings!=4 or denied!=1 or restores!=3 or shore_checks!=9 or migrated!=5:report("incomplete trip")
	print("UNOVA MARINA ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps,
		" transfers=",transitions," homes=",calls," cast=",meetings," items=",collected,
		" refused=",denied," coast=",shore_checks," saves=",restores," old=",migrated)
	quit(0 if issues.is_empty() else 1)
