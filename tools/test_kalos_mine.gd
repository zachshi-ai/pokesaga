extends "res://tools/test_kalos_tides.gd"
var split:=0
var rope:=0

func dig(n:int,x:int,y:int)->void:
	if not seek(x,y+2):return
	game.save_data.party[0].moves=[33,57,15,70]
	action("up")
	if not check(not world.can_step(U),"rock opened without smash"):return
	game.save_data.party[0].moves=[70,57,15,249]
	action("up")
	if is_instance_valid(game.active_battle):
		game.active_battle.finished.emit("fled")
		game._close_all_dialogs()
	if not check(world.can_step(U),"cannot smash "+str(world.player_pos)):return
	collect("k_pick_terminuscave_"+str(n),x,y+1,"up")
	split+=1

func to_vault()->void:
	way(68,37,U,"terminus_entrance",8,36)
	if not seek(16,29):return
	await shot("siding")
	collect("k_pick_terminuscave_5",13,23,"up")
	way(30,10,U,"zone_344",20,16)
	collect("k_pick_terminuscave_3",25,36,"up")
	dig(8,28,26)
	if not seek(36,51):return
	reload_walk()
	await shot("west")
	way(36,51,L,"zone_345",35,69)
	dig(6,55,57)
	if not seek(51,39):return
	await shot("lower")
	way(74,71,R,"zone_344",63,54)
	reload_walk()
	closed_gate(59,16,U)
	update_story("k_champion")
	update_story("k_parade")
	way(59,16,U,"terminus_cave",59,70)
	dig(7,32,41)
	collect("k_pick_terminuscave_2",66,55,"up")
	if not seek(52,29):return
	await shot("jade")
	reload_walk()
	way(59,70,D,"zone_344",59,16)
	way(63,54,R,"zone_345",74,71)
	way(35,69,L,"zone_344",36,51)
	way(20,16,L,"terminus_entrance",30,10)
	way(8,36,D,"18",68,37)

func mine()->void:
	place("zone_213",7,18)
	way(7,18,D,"18",21,21)
	collect("k_pick_route18_6",31,27,"up")
	if not seek(46,37):return
	await shot("inver")
	way(47,35,U,"zone_280",9,13)
	if not seek(9,8):return
	await shot("arena")
	way(9,13,D,"18",47,35)
	collect("k_pick_route18_4",61,41,"up")
	if not seek(68,39):return
	await shot("upper")
	await to_vault()
	collect("k_pick_route18_8",75,45,"up")
	way(64,53,U,"zone_347",16,34)
	dig(0,24,14)
	way(16,34,D,"18",64,53)
	if not seek(73,61):return
	await shot("kiln")
	way(76,59,U,"zone_348",14,34)
	dig(4,12,18)
	reload_walk()
	if not check(game._bag_count("离洞绳")>0,"rope missing"):return
	if not preload("res://core/kalos_items.gd").use(game,"离洞绳") or not press("离开洞窟"):return
	current=world.map_data.id
	if check(current=="kalos_18" and world.player_pos==Vector2i(76,59) and game._bag_count("离洞绳")==0,
			"wrong exit "+current+str(world.player_pos)):rope+=1
	collect("k_pick_route18_0",50,72,"up")
	collect("k_pick_route18_7",26,63,"left")
	reload_walk()
	way(21,21,U,"zone_213",7,18)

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
	await mine()
	check(closed==1 and split==5 and rope==1 and collected==13 and saves==5,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS MINE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," pickups=",collected," smash=",split," rope=",rope)
	quit(0 if issues.is_empty() else 1)
