extends "res://tools/test_unova_soundings.gd"
## Check the two waterfall crests in both directions and every directional
## sea connection across the southern beach. No scripted grant for HM04/05.
var migrated:=0
var dismounts:=0
var teachers:=0

func load_walk(mid:String,at:Vector2i)->void:
	current="unova_"+mid
	world.taken=game._flags()
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(at)
	world.finish_walk()
	world.running=true
	world.surfing=world.is_water(at)
	# A direct fixture load does not emit the normal scene change.
	game._refresh_hud()

func study(index:int,move:String)->void:
	if not issues.is_empty():return
	var name:String=Field.machine_name(game,index,true)
	if game._bag_count(name)!=1:report("no machine "+name)
	Field.hm_menu(game)
	press(name,"合众秘传学习器")
	press(game.save_data.party[0].name,name)
	game._close_all_dialogs()
	if not game._party_can_move(move):report("did not learn "+move)
	else:teachers+=1

func lessons()->void:
	load_walk("nimbasa",Vector2i(14,42))
	seek(15,40)
	leave(Vector2i.UP,zone(88),6,9)
	if not present(4,3,"bw_strength"):return
	seek(4,4)
	act("up")
	study(4,"STRENGTH")
	seek(6,9)
	leave(Vector2i.DOWN,"nimbasa",15,40)
	load_walk("18",Vector2i(54,54))
	seek(5,48,true)
	if not issues.is_empty():return
	if world.object_at(Vector2i(5,49)).get("unova_item","")!="HM05":report("no waterfall pickup")
	act("down")
	study(5,"WATERFALL")
	resume()

func old_shore(loc:Vector2i)->void:
	var land:Vector2i=world.street_landing(loc,false)
	if world.is_water(land) or world.is_blocked(land) or not world.warp_at(land).is_empty():
		report("no shore for "+str(loc)+" "+str(land))
	else:migrated+=1

func border()->void:
	load_walk("undella",Vector2i(56,13))
	await field_view(era+"-sea")
	seek(48,17)
	await field_view(era+"-rail")
	seek(31 if era=="bw" else 30,19)
	await field_view(era+"-sand")
	seek(18,31)
	if world.step(Vector2i.RIGHT):report("walked on the bay from the west")
	arrival(Vector2i.DOWN,"14",50,0,false)
	if world.step(Vector2i.RIGHT):report("walked on water from the sand")
	arrival(Vector2i.UP,"undella",18,31,false)
	for x in range(19,53):
		if not issues.is_empty():return
		world.surfing=false
		old_shore(Vector2i(x,31))
		if x==19:
			world.facing="right"
			world.toggle_surf()
			world.tick_walk(1.)
		else:
			world.surfing=true
			if not world.step(Vector2i.RIGHT):report("shore blocked "+str(x))
			world.tick_walk(1.)
		if not world.surfing:report("water flagged as land at "+str(x))
		arrival(Vector2i.DOWN,"14",x+32,0,true)
		world.surfing=false
		old_shore(Vector2i(x+32,0))
		world.surfing=true
		arrival(Vector2i.UP,"undella",x,31,true)
		shore_checks+=1
	if not issues.is_empty():return
	seek(46,31,true)
	arrival(Vector2i.DOWN,"14",78,0,true)
	resume()
	seek(78,2,true)
	if world.surfing:report("never landed")
	else:dismounts+=1
	seek(75,9)
	seek(75,23)
	seek(62,33)
	seek(57,43)
	seek(19,55)
	leave(Vector2i.DOWN,zone(375),4,2)
	# Return from the route-house innermost walk, not from its warp.
	leave(Vector2i.UP,"14",19,55)

func cascade(x:int,foot:int,crest:int)->void:
	if not issues.is_empty():return
	if not seek(x,foot,true):return
	var key:="u2_hm_5" if era=="b2" else "u1_hm_5"
	for state in range(3):
		game._flags()[key]=state>0
		game.save_data.party[0].moves=[33,57] if state==1 else [33,57,127]
		if world.step(Vector2i.UP):report("surf upstream without waterfall")
		world.facing="up"
		if not game._use_waterfall():report("unrecognized cascade "+str(world.player_pos))
		game._close_all_dialogs()
		if state<2:
			if world.player_pos!=Vector2i(x,foot):report("climbed before HM or move")
			else:denied+=1
	if not world.surfing or world.player_pos!=Vector2i(x,crest):report("wrong crest "+str(world.player_pos))
	else:climbs+=1

func downstream(end:int)->void:
	if not issues.is_empty():return
	while world.player_pos.y<end:
		if not world.step(Vector2i.DOWN):
			report("cannot ride waterfall "+str(world.player_pos))
			return
		world.tick_walk(1.)
		steps+=1
		if world.is_waterfall(world.player_pos) and (world.step(Vector2i.RIGHT) or world.step(Vector2i.UP)):
			report("side exit "+str(world.player_pos))
			return

func climb_shrine()->void:
	if not issues.is_empty():return
	seek(57,43)
	seek(55,43)
	seek(55,39,true)
	cascade(39,35,29)
	seek(42,27,true)
	seek(39,29,true)
	downstream(35)
	if not issues.is_empty():return
	# Use the high bank between two distinct catchments. The low pools
	# are separated by a rock ridge. The second fall faces that ridge.
	world.facing="up"
	game._use_waterfall()
	game._close_all_dialogs()
	seek(35,30,true)
	seek(22,33)
	seek(18,34,true)
	downstream(39)
	cascade(18,39,34)
	seek(22,34,true)
	seek(18,34,true)
	downstream(39)
	seek(10,43,true)
	seek(5,38)
	leave(Vector2i.UP,zone(376),50,53)
	leave(Vector2i.DOWN,"14",5,38)
	seek(8,43)
	seek(31,44,true)
	seek(32,44)
	arrival(Vector2i.RIGHT,"14",34,44,false)
	seek(40,44)
	seek(42,51)
	seek(57,48)
	seek(75,10)
	seek(48,0)
	arrival(Vector2i.UP,"undella",16,31,false)
	seek(56,13)

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_memory":false,"u1_badge_3":true,
		"u2_started":late,"u2_champion":late,"u2_flight":late,"u2_undella":late,
		"u1_hm_3":true,"u2_hm_3":late},true)
	db.set_unova_era(era)
	if not late:lessons()
	if not issues.is_empty():return
	await border()
	climb_shrine()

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
	await tour("bw")
	if issues.is_empty():await tour("b2")
	Save.clear_test_slot()
	if shore_checks!=68 or migrated!=136 or dismounts!=2 or denied!=8 or climbs!=4 or teachers!=2:report("incomplete circuit")
	print("UNOVA TIDES ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps," warps=",transitions,
		" coast=",shore_checks," migrated=",migrated," dismount=",dismounts,
		" climbs=",climbs," refused=",denied," taught=",teachers," saves=",restores)
	quit(0 if issues.is_empty() else 1)
