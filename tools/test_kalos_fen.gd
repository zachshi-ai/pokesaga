extends "res://tools/test_kalos_tides.gd"
## Reach all eight pickups, cross on foot and ride each direction of the
## factory conveyors with the real field tick. Use an isolated save.
var trips:=0

func travel_belt(x:int,y:int,d:int)->void:
	if not seek(x,y):return
	var to:=Vector2i(x,38-y)
	var push:=Vector2i(0,d)
	if not check(world.step(push),"belt start"):return
	game.run_held=true
	game.held_dir=""
	for i in 12:
		game._process(1.)
		if i==4:
			world.tick_walk(1.)
			if not check(world.auto_step_dir()==push and not world.step(-push),"belt reversal on foot"):return
			reload_walk()
			if not check(world.auto_step_dir()==push,"lost belt"):return
			await shot("belt"+str(trips))
			game._process(1.)
	if not check(world.player_pos==to and not world.walking,"conveyor stop"):return
	check(world.auto_step_dir()==Vector2i.ZERO and not world.step(-push),"back on belt")
	trips+=1
	game.run_held=false

func walk_fen()->void:
	place("zone_73",7,5)
	way(7,5,U,"14",21,122)
	if not seek(21,110):return
	await shot("park")
	collect("k_pick_route14_10",12,78,"up")
	collect("k_pick_route14_7",13,78,"up")
	collect("k_pick_route14_1",14,78,"up")
	collect("k_pick_route14_9",22,78,"up")
	if not seek(37,79):return
	action("up")
	collect("k_pick_route14_8",37,78,"up")
	if not seek(31,84):return
	await shot("pond")
	collect("k_pick_route14_0",37,72,"up")
	if not seek(26,66):return
	await shot("boardwalk")
	collect("k_pick_route14_4",14,68,"up",true)
	await shot("island")
	reload_walk()
	if not seek(18,56,true):return
	collect("k_pick_route14_2",18,56,"up")
	if not seek(10,24):return
	await shot("cottage")
	closed_gate(22,5,U)
	way(10,23,U,"scary_house",7,16)
	if not seek(8,9):return
	await shot("tale")
	action("up")
	if not check(game._flags().get("k_scary_house",false),"story"):return
	way(7,16,D,"14",10,23)
	way(22,5,U,"laverre",23,81)
	if not seek(30,72):return
	await shot("tailor")
	if not seek(38,60):return
	await shot("water")
	if not seek(38,51):return
	await shot("oak")
	for x in [32,44]:
		if not seek(x,49):return
		await shot("roots"+str(x))
	way(38,50,U,"gym_laverre",24,41)
	way(24,41,D,"laverre",38,50)
	update_story("k_badge_6")
	way(26,28,U,"factory_gate",65,83)
	if not seek(65,68):return
	await shot("group")
	closed_gate(66,40,U)
	if not seek(67,68):return
	action("up")
	if not check(game._flags().get("k_factory_gate",false),"gate meeting"):return
	if not seek(66,42):return
	await shot("works")
	way(66,40,U,"factory",16,35)
	await travel_belt(9,25,-1)
	if not seek(17,11):return
	await shot("officers")
	way(5,7,U,"zone_311",4,10)
	way(4,10,D,"factory",5,7)
	way(30,7,U,"zone_312",7,10)
	way(7,10,D,"factory",30,7)
	await travel_belt(23,13,1)
	if not seek(11,27):return
	action("up")
	if not check(game._flags().get("k_freight_return",false),"panel failed"):return
	reload_walk()
	await travel_belt(23,25,-1)
	await travel_belt(9,13,1)
	if not seek(21,13):return
	action("up")
	check(not game._flags().get("k_freight_return",false),"reset panel")
	way(16,35,D,"factory_gate",66,40)
	way(65,83,D,"laverre",26,28)
	way(23,82,D,"14",22,6)
	way(21,122,D,"zone_73",7,5)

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
	game._flags().merge({"k_starter":656,"k_dressed":true,"k_rules":true,"k_surf":true,"k_skates":true,
		"k_badge_1":true,"k_hm_1":true,"k_badge_3":true,"k_hm_3":true,"k_kings_rock":true,
		"k_badge_4":true,"k_badge_5":true,"k_marsh_rival":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await walk_fen()
	check(trips==4 and closed==2 and collected==8 and saves==6,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS FEN ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," denied=",closed," pickups=",collected," belts=",trips," surf=",afloat)
	quit(0 if issues.is_empty() else 1)
