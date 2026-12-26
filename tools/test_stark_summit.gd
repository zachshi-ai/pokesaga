extends "res://tools/test_sinnoh_mines.gd"
## Start and finish the postgame expedition at the same settlement.
var bouts:=0
var formations:=0
var commander_turns:=0

func actor(x:int,y:int,id:="")->void:
	if not issues.is_empty():return
	var found:String=world._npc_at(Vector2i(x,y)).get("local_id","")
	if found!=id:report("at "+str(Vector2i(x,y))+" expected "+id+" found "+found)
	formations+=1

func fight()->void:
	if not issues.is_empty():return
	actor(20,26,"LOCALID_MARS")
	actor(21,26,"LOCALID_JUPITER")
	actor(20,24,"LOCALID_CHARON")
	game._move("up")
	world.tick_walk(1.)
	game._close_all_dialogs()
	for key in ["s_stark_mars","s_stark_jupiter"]:
		var ui=game.active_battle
		if not is_instance_valid(ui):report("no battle "+key);return
		for i in 1400:
			if ui!=game.active_battle or ui.is_queued_for_deletion():break
			if ui.state=="menu":
				ui._on_command_kind("fight")
				ui._on_move(0)
				commander_turns+=1
			else:ui._process(2.)
		game._close_all_dialogs()
		if not game._flags().get(key,false):report("unfinished battle "+key);return
		bouts+=1
	for x in [20,21]:actor(x,26)
	for x in [19,20,21]:actor(x,24)

func mountain(first:bool)->void:
	if first:
		press_rock(16,17,L)
		press_rock(15,17,L)
		take(8,22,D,"ESCAPE_ROPE")
	press_rock(25,15,R)
	press_rock(25,17,R)
	press_rock(26,17,U)
	if first:
		reload_at(26,16,Vector2i(26,15))
		take(32,25,R,"PP_UP")
	for x in [28,27,26,25]:press_rock(x,13,L)
	if first:take(6,7,U,"FULL_HEAL")
	smash(10,11,R)
	for x in [17,18,19]:press_rock(x,9,R)
	if first:
		take(25,8,U,"FULL_RESTORE")
		take(25,5,U,"STAR_PIECE",true)
	leave(17,2,U,"stark_mountain_room_2",42,86)

func meetup(y:int,joined:bool)->void:
	if not seek(42,y):return
	Side.step(game)
	game._close_all_dialogs()
	if game._flags().get("s_buck_joined",false)!=joined:report("wrong companion phase")
	actor(42,68,"" if joined else "LOCALID_BUCK")

func caldera()->void:
	meetup(69,true)
	meetup(70,false)
	meetup(69,true)
	take(13,76,L,"RARE_CANDY")
	seek(21,65)
	rock(D,21,73)
	take(19,73,L,"ULTRA_BALL",true)
	seek(21,73)
	rock(U,21,65)
	take(6,48,L,"FLAME_PLATE",true)
	for x in range(21,13,-1):press_rock(x,30,L)
	take(11,43,D,"TM50")
	take(51,76,D,"MAX_REVIVE",true)
	take(57,77,L,"IRON_BALL")
	seek(38,57)
	rock(U,38,50)
	take(38,43,D,"ULTRA_BALL")
	seek(38,37)
	rock(U,38,30)
	smash(42,30,R)
	take(49,48,D,"CALCIUM")
	take(53,40,U,"STAR_PIECE",true)
	take(86,49,L,"STARDUST",true)
	seek(69,27)
	rock(D,69,36)
	take(69,54,D,"MAX_ELIXIR")
	seek(69,36)
	rock(U,69,27)
	take(74,15,L,"IRON",true)
	seek(86,10)
	rock(U,86,3)
	take(91,3,R,"NUGGET")
	seek(86,3)
	rock(D,86,10)
	take(55,3,L,"MAX_REVIVE")
	smash(42,15,L)
	take(15,13,L,"FIRE_STONE",true)
	seek(44,15)
	rock(D,44,22)
	seek(41,23)
	rock(D,41,30)
	seek(41,30)
	rock(U,41,23)
	seek(44,22)
	rock(U,44,15)
	seek(52,10)
	rock(U,52,3)
	if not seek(47,3):return
	Side.step(game)
	actor(46,3,"LOCALID_BUCK")
	leave(47,2,U,"stark_mountain_room_3",6,17)

func rescue()->void:
	if not issues.is_empty():return
	actor(7,11,"LOCALID_CHARON")
	actor(5,15,"LOCALID_BUCK")
	actor(10,13,"LOCALID_ROCK_SMASH_LOOKER")
	actor(7,6)
	if not seek(7,14):return
	if not Side.step(game) or game._dialogs.is_empty():report("missing arrest");return
	game._dialogs.back()._close()
	actor(10,13,"LOCALID_LOOKER")
	actor(9,13,"LOCALID_CROAGUNK")
	actor(5,12,"LOCALID_POLICEMAN_1")
	actor(9,12,"LOCALID_POLICEMAN_2")
	actor(7,17)
	if game._dialogs.is_empty():report("missing exit");return
	game._dialogs.back()._close()
	current=world.map_data.id
	if current!="sinnoh_stark" or world.player_pos!=Vector2i(14,8):report("missing escort")
	actor(14,9,"LOCALID_BUCK")
	actor(15,8,"LOCALID_LOOKER")
	game._close_all_dialogs()
	actor(14,9)
	actor(15,8)
	if not game._flags().get("s_charon_arrested",false) or game._flags().get("s_stark_finished",false):report("wrong arrest flags")
	leave(14,7,U,"stark_mountain_room_1",20,29)
	downhill()
	crossing(L,"survival",31,18)
	actor(12,19,"LOCALID_BUCK")
	if not seek(12,20):return
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	if not game._flags().get("s_stark_finished",false):report("survival encounter")
	actor(12,19)
	leave(31,18,R,"226",0,18)
	cliffs()
	seek(25,49)
	jump(L,21,49,true)
	seek(18,53)
	jump(L,14,53,true)
	seek(14,55)
	jump(D,14,57)
	seek(3,50)
	seek(24,4)
	jump(D,24,6)
	seek(24,8)
	jump(D,24,10)
	leave(29,0,U,"stark",29,31)
	leave(14,7,U,"stark_mountain_room_1",20,29)
	mountain(false)
	if not issues.is_empty():return
	actor(42,68)
	seek(52,10)
	rock(U,52,3)
	leave(47,2,U,"stark_mountain_room_3",6,17)
	for pt in [[5,12],[9,12],[7,11],[10,13],[5,15],[9,13]]:actor(pt[0],pt[1])
	actor(7,6,"LOCALID_HEATRAN")
	if not seek(7,7):return
	world.facing="up"
	game._on_action()
	var ui=game.active_battle
	if not is_instance_valid(ui) or ui.battle.cur_b().species_id!=485:report("no final encounter");return
	for i in 600:
		if not is_instance_valid(game.active_battle):break
		if ui.state=="menu":ui._on_command_kind("flee")
		else:ui._process(2.)
	game._close_all_dialogs()
	leave(7,17,D,"stark_mountain_room_2",47,2)
	seek(52,3)
	rock(D,52,10)
	leave(42,86,D,"stark_mountain_room_1",17,2)

	for x in range(19,11,-1):press_rock(x,9,L)
	smash(12,11,L)
	for x in range(26,29):press_rock(x,13,R)
	press_rock(27,15,L)
	press_rock(27,17,L)
	press_rock(26,17,U)
	if not seek(20,29):return
	downhill()
	crossing(L,"survival",31,18)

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
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,94,[53,249,70,431]),members.make(395,92,[57,89])])
	game._flags().merge({"s_champion":true,"s_national_dex":true,"s_bike":true,"s_fight_area_tag":true,
		"s_surf":true,"s_badge_7":true,"s_hm_6":true,"s_hm_4":true,"s_badge_1":true,"s_badge_6":true},true)
	game._give_item("自行车",1,"key")
	load_start("survival",31,18)
	crossing(R,"226",0,18)
	cliffs()
	foothills()
	fight()
	mountain(true)
	caldera()
	rescue()
	if bouts!=2 or finds!=20 or formations<30:report("unfinished")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("STARK SUMMIT ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," climbs=",climbs," actors=",formations,
		" pushes=",shoves," items=",finds," battles=",bouts," turns=",commander_turns," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
