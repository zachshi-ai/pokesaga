extends "res://tools/test_kalos_tides.gd"
var taught:=0

func lesson()->void:
	var dragon:Dictionary=load("res://core/party.gd").make(149,60,[33,57,70,127])
	var apprentice:Dictionary=load("res://core/party.gd").make(147,20,[33,43])
	dragon.friendship=254
	apprentice.friendship=254
	game.save_data.party.append(dragon)
	game.save_data.party.append(apprentice)
	if not seek(7,9):return
	action("up")
	if not check(dragon.moves==[33,57,70,127] and apprentice.moves==[33,43] and not game.panel_open,"too early"):return
	await shot("mat")
	dragon.friendship=255
	apprentice.friendship=255
	for choice in ["算了",String(db.move_of(33).name)]:
		world.facing="up"
		game._on_action()
		if not press(dragon.name) or not press(choice):return
		game._close_all_dialogs()
		if choice=="算了" and not check(dragon.moves==[33,57,70,127],"cancelled move"):return
	if check(dragon.moves==[434,57,70,127] and int(dragon.pp[0])==int(db.move_of(434).pp),"replacing move"):taught+=1
	world.facing="up"
	game._on_action()
	if not press(apprentice.name):return
	game._close_all_dialogs()
	if check(apprentice.moves==[33,43,434] and int(apprentice.pp[2])==int(db.move_of(434).pp),"new move"):taught+=1
	reload_walk()
	action("up")
	for m in [game.save_data.party[1],game.save_data.party[2]]:
		check(m.moves.filter(func(n):return int(n)==434).size()==1,"duplicate after save")

func last_road()->void:
	place("zone_223",4,7)
	closed_gate(4,7,L)
	update_story("k_badge_8")
	way(4,7,L,"21",84,60)
	if not seek(74,23):return
	await shot("meteor")
	way(74,21,U,"zone_284",7,16)
	await lesson()
	way(7,16,D,"21",74,21)
	collect("k_pick_route21_1",79,25,"up",true)
	if not seek(72,28,true):return
	socket(42,69,"left")
	collect("k_pick_route21_6",25,66,"down",true)
	if not seek(35,75,true):return
	await shot("stone")
	action("left")
	collect("k_pick_route21_3",25,76,"up")
	if not seek(15,76,true):return
	reload_walk()
	if not seek(35,75,true):return
	way(39,43,U,"league_gate",28,57)
	way(28,57,D,"21",39,43)
	way(84,60,R,"zone_223",4,7)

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
	game._flags().merge({"k_starter":656,"k_bridge_trevor":true,"k_village":true,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await last_road()
	check(taught==2 and collected==3 and saves==3 and closed==1,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS METEOR ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," pickups=",collected," gates=",closed," lessons=",taught," pits=",pits)
	quit(0 if issues.is_empty() else 1)
