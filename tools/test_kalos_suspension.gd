extends "res://tools/test_kalos_tides.gd"
func river()->void:
	place("18",70,83)
	way(70,83,D,"couriway",70,6)
	way(61,25,U,"center_couriway",11,19)
	way(11,19,D,"couriway",61,25)
	if not seek(42,25):return
	await shot("station")
	way(42,23,U,"pass_paldea_n3",15,1)
	way(15,1,U,"couriway",42,24)
	way(55,39,U,"zone_43",7,16)
	way(7,16,D,"couriway",55,39)
	if not seek(78,40):return
	await shot("falls")
	if not seek(68,41):return
	await shot("doctor")
	way(62,59,U,"zone_44",7,16)
	way(7,16,D,"couriway",62,59)
	way(87,60,U,"zone_41",14,14)
	way(14,14,D,"couriway",87,60)
	if not seek(83,41,true):return
	reload_walk()
	ascend(83,41,33,true)
	await shot("high")
	descend(83,33,41)
	game._flags().erase("k_badge_8")
	game._flags().erase("k_hm_5")
	game.save_data.party[0].moves=[70,57,15,249]
	if not seek(76,55,true):return
	way(67,69,D,"zone_39",7,5)
	closed_gate(7,18,D)
	way(7,5,U,"couriway",67,69)
	update_story("k_couriway_prof")
	way(67,69,D,"zone_39",7,5)
	way(7,18,D,"19",56,55)
	if not seek(52,66):return
	await shot("pier")
	collect("k_pick_route19_10",37,66,"up",true)
	if not seek(48,59,true):return
	reload_walk()
	if not seek(38,40,true):return
	await shot("socket")
	game._flags().erase("k_hm_4")
	socket(38,40,"up",true)
	update_story("k_hm_4")
	socket(38,40,"up")
	collect("k_pick_route19_1",38,35,"up")
	if not seek(53,66,true):return
	if not seek(41,79):return
	await shot("shauna")
	way(9,98,L,"zone_224",17,7)
	closed_gate(4,7,L)
	way(17,7,R,"19",9,98)
	collect("k_pick_route19_12",19,58,"down")
	collect("k_pick_route19_8",29,107,"up")
	collect("k_pick_route19_0",51,105,"down")
	collect("k_pick_route19_11",65,105,"down")
	collect("k_pick_route19_9",65,87,"up",true)
	if not seek(60,91,true):return
	update_story("k_bridge_shauna")
	update_story("k_bridge_tierno")
	if not seek(41,79):return
	await shot("company")
	reload_walk()
	way(9,98,L,"zone_224",17,7)
	closed_gate(4,7,L)
	way(17,7,R,"19",9,98)
	update_story("k_bridge_trevor")
	way(56,55,U,"zone_39",7,18)
	way(7,5,U,"couriway",67,69)
	way(70,6,U,"18",70,83)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/kalos_field.gd")
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():snapshots=args[0]
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	game._flags().merge({"k_starter":656,"k_weapon":true,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await river()
	check(closed==3 and collected==7 and climbs==1 and refused==4 and saves==4,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS SUSPENSION ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," pickups=",collected," closed=",closed," climb=",climbs," denied=",refused)
	quit(0 if issues.is_empty() else 1)
