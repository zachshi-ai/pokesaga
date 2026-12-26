extends "res://tools/test_kalos_tides.gd"
var searches:=0
func clear_path(x:int,y:int,face:String)->void:
	if not seek(x,y):return
	action(face)
	if is_instance_valid(game.active_battle):
		game.active_battle.finished.emit("fled")
		game._close_all_dialogs()

func search(x:int,y:int)->void:
	if not seek(x,y+1):return
	for i in 2:
		action("up")
		if i==0:
			if not check(is_instance_valid(game.active_battle),"no daily encounter"):return
			game.active_battle.finished.emit("fled")
			game._close_all_dialogs()
			reload_walk()
		elif check(not is_instance_valid(game.active_battle),"daily repeat"):searches+=1

func trek()->void:
	place("zone_201",17,7)
	way(17,7,R,"15",11,18)
	collect("k_pick_route15_0",24,62,"up")
	if not seek(41,35):return
	await shot("bridge")
	collect("k_pick_route15_1",55,27,"up")
	clear_path(81,47,"up")
	collect("k_pick_route15_4",81,46,"up")
	collect("k_pick_route15_2",71,64,"left",true)
	ascend(59,60,55,true)
	await shot("upper")
	reload_walk()
	collect("k_pick_route15_13",50,65,"up",true)
	if not seek(40,50,true):return
	game.save_data.party[0].moves=[57,249,127,70]
	clear_path(40,50,"left")
	collect("k_pick_route15_12",39,50,"left")
	descend(59,55,60)
	if not seek(74,71,true):return
	if not seek(113,47):return
	await shot("ruin")
	way(113,47,U,"lost_hotel",39,7)
	if not seek(14,14):return
	await shot("hall")
	search(14,13)
	clear_path(8,19,"down")
	collect("k_pick_losthotel_2",8,20,"down")
	collect("k_pick_losthotel_0",13,22,"up")
	if not seek(13,31):return
	await shot("dance")
	clear_path(22,23,"up")
	collect("k_pick_losthotel_4",22,22,"up")
	search(34,30)
	if not seek(27,26):return
	await shot("weekly")
	var bin:Dictionary={"kalos_bin":"weekly","at":[27,25]}
	for day in [7,8,8,15]:
		Field.search_bin(game,bin,{"year":2026,"month":12,"day":day,"weekday":1 if day==7 else 2})
		var seen:bool=is_instance_valid(game.active_battle)
		if not check(seen==(day==15 or (day==8 and searches==2)),"recycling day"):return
		if seen:
			searches+=1
			game.active_battle.finished.emit("fled")
		game._close_all_dialogs()
	way(35,36,D,"16",94,7)
	game.save_data.party[0].moves=[57,249,15,70]
	for row in [[9,95,24],[12,94,50],[1,93,71]]:
		collect("k_pick_route16_"+str(row[0]),row[1],row[2],"up")
	clear_path(55,31,"up")
	collect("k_pick_route16_8",55,28,"up")
	collect("k_pick_route16_4",23,19,"up")
	collect("k_pick_route16_3",38,49,"up")
	way(28,48,U,"zone_277",7,16)
	await shot("fish")
	way(7,16,D,"16",28,48)
	if not seek(24,50):return
	await shot("jetty")
	collect("k_pick_route16_7",33,62,"up")
	if not seek(61,64):return
	await shot("valley")
	socket(61,64,"down")
	collect("k_pick_route16_10",63,71,"up")
	collect("k_pick_route16_11",59,69,"down")
	way(115,6,U,"15",115,83)
	way(114,70,R,"zone_31",4,7)
	way(4,7,L,"15",114,70)
	way(115,83,D,"16",115,6)
	way(94,7,U,"lost_hotel",35,36)
	way(39,7,U,"15",113,47)
	reload_walk()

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
	game._flags().merge({"k_starter":656,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await trek()
	check(searches==4 and pits==1 and collected==18 and climbs==1,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS RIVERBANK ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," items=",collected," bins=",searches," waterfall=",climbs," boulders=",pits)
	quit(0 if issues.is_empty() else 1)
