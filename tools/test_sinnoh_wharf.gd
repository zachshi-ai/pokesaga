extends "res://tools/test_sinnoh_towns.gd"
## Cross the drawbridge from the centre and use both quays, including
## the postern behind the lock and the landing under the southern trees.
func western_bank()->void:
	if not seek(16,20):return
	if world._npc_at(Vector2i(5,19)).is_empty():report("absent rival")
	game._move("left")
	world.tick_walk(1.0)
	check_scene("s_canalave_rival",true)
	if not world._npc_at(Vector2i(5,19)).is_empty():report("rival stayed")
	notice(12,22,"down")
	building(5,15,"library",11,11)
	building(7,28,"canalave_city_gym",16,27)
	building(6,37,"canalave_city_west_house",4,8)
	building(7,45,"canalave_city_sailor_eldritch_house",4,8)
	take(4,50,U,"BIG_PEARL",true)
	notice(9,49,"right")
	notice(9,52,"right")
	if not seek(13,47):return
	if world.can_step(D):report("walk into basin")
	if not seek(12,30,true) or not world.surfing:return
	seek(17,30,true)
	seek(17,52,true)
	seek(12,49,true)
	seek(14,61,true)
	take(3,58,L,"TM89")
	if not seek(13,47,true):return
	if world.surfing:report("still afloat")
	if use_at(13,47,"up") and speaker.ends_with("SailorEldritch") and push("暂时不上船"):spoken+=1
	game._close_all_dialogs()

func eastern_bank()->void:
	building(26,19,"canalave_city_pokecenter_1f",8,12)
	building(21,29,"canalave_city_east_house",4,8)
	building(21,37,"canalave_city_mart",3,11)
	building(22,45,"canalave_city_southeast_house",4,8)
	if not seek(26,10):return
	game._move("up")
	world.tick_walk(1.0)
	if world.player_pos!=Vector2i(26,10) or world.map_data.id!=current:report("entered locked inn")
	game._close_all_dialogs()
	for row in [50,51]:
		leave(31,row,R,"route_218_gate_to_canalave_city",1,7)
		leave(1,7,L,"canalave",31,50)

func greetings()->void:
	for visiting in [true,false]:
		game._flags().s_dex=true
		game._flags().s_parcel=not visiting
		load_start("twinleaf",20,22)
		leave(20,22,U,"twinleaf_town_player_house_1f",6,10)
		present(8,8,"RIVAL_MOM" if visiting else "")
		present(6,10,"")
		if visiting:
			seek(8,9)
			seek(6,10)
		leave(6,10,D,"twinleaf",20,22)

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
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,100,[53,249,70,431]),members.make(395,99,[57,127,432])])
	game._flags().merge({"s_started":true,"s_poketch":true,"s_fantina_ready":true,"s_starter":390,
		"s_surf":true,"s_hm_3":true,"s_badge_5":true},true)
	load_start("canalave",26,19)
	western_bank()
	eastern_bank()
	greetings()
	if issues.is_empty() and [bosses,buildings,transitions,posted,spoken,finds]!=[1,8,24,3,1,2]:report("missed visit")
	print("SINNOH WHARF ","PASS" if issues.is_empty() else "FAIL"," battles=",bosses," buildings=",buildings," crossings=",transitions,
		" signs=",posted," people=",spoken," finds=",finds," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
