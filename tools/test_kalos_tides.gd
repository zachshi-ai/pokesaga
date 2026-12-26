extends "res://tools/test_kalos_coast.gd"
## Require the machine and the local badge even when travelling with a high-level party.
var leaps:=0
var collected:=0
var denials:=0

func vault(x:int,y:int)->void:
	if not seek(x-1,y):return
	var here:=Vector2i(x-1,y)
	var far:=here+R*2
	if not check(Saddle.at(world.map_data,here)==672,"no mount"):return
	world.running=false
	check(not world.step(R),"vault when walking")
	world.running=true
	game.run_held=true
	world.npcs.append({"at":[far.x,far.y],"name":"障碍"})
	check(not world.step(R),"occupied landing")
	world.npcs.pop_back()
	for d in [R,L]:
		if not check(world.step(d) and world.jumping,"missing vault"):return
		world.tick_walk(.08)
		if d==R:await shot("jump"+str(x))
		check(not world.step(d),"queue during jump")
		world.tick_walk(1.)
		check(world.player_pos==(far if d==R else here) and not world.jumping,"landing")
		leaps+=1
	game.run_held=false
	if x==84:
		reload_walk()
		check(Saddle.at(world.map_data,world.player_pos)==672,"lost rider")

func collect(key:String,x:int,y:int,face:String,boat:=false)->void:
	if not seek(x,y,boat):return
	action(face)
	if check(game._flags().get(key,false),"pickup "+key):collected+=1

func harvest_shore()->void:
	place("zone_173",17,7)
	way(17,7,R,"12",37,16)
	if not seek(49,16):return
	await shot("lapras")
	if not seek(52,16):return
	for pair in [[false,true],[true,false]]:
		game._flags().k_hm_3=pair[0]
		game._flags().k_badge_3=pair[1]
		action("right")
		if check(not world.surfing and not world.can_step(R) and not game._party_can_move("SURF"),"surf early"):denials+=1
	update_story("k_hm_3")
	update_story("k_badge_3")
	action("right")
	if not press("好"):return
	world.tick_walk(1.)
	if not check(world.surfing,"boarding"):return
	await shot("surf")
	if not seek(62,16,true):return
	if not check(not world.surfing,"east dock"):return
	way(77,33,U,"zone_271",10,11)
	way(10,11,D,"12",77,33)
	if not seek(77,35):return
	await shot("pasture")
	await vault(84,29)
	await vault(86,37)
	await vault(79,40)
	collect("k_pick_route12_0",99,24,"up")
	collect("k_pick_route12_2",103,24,"up",true)
	collect("k_pick_route12_7",97,42,"up",true)
	if not seek(94,40):return
	for key in ["k_hm_1","k_badge_1"]:
		game._flags()[key]=false
		action("up")
		if check(not world.can_step(U),"cut early"):denials+=1
		update_story(key)
	action("up")
	collect("k_pick_route12_8",94,38,"up")
	collect("k_pick_route12_4",64,55,"down")
	if not seek(58,67):return
	action("down")
	collect("k_pick_route12_1",57,72,"up")
	collect("k_pick_route12_6",57,72,"right")
	reload_walk()
	if not seek(55,5,true):return
	await shot("buoys")
	change(U,"azure",55,203,true)
	if not seek(56,188,true):return
	await shot("start")
	reload_walk()
	if not seek(85,177,true):return
	await shot("jetty")
	collect("k_pick_azurebay_1",91,175,"up")
	collect("k_pick_azurebay_3",91,181,"up")
	collect("k_pick_azurebay_5",91,187,"down")
	collect("k_pick_azurebay_2",101,185,"down")
	collect("k_pick_azurebay_6",103,187,"down")
	if not seek(98,182) or not seek(83,145,true):return
	await shot("rock")
	if not seek(61,112,true):return
	await shot("guide")
	if not seek(71,72,true):return
	await shot("den")
	way(71,71,R,"sea_spirits_den",18,24)
	if not seek(18,11):return
	await shot("roost")
	way(18,24,D,"azure",71,71)
	if not seek(55,204,true):return
	change(D,"12",55,6,true)
	if not seek(52,16,true):return
	way(37,16,L,"zone_173",17,7)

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
		"k_ring_rival":true,"k_reflection":true,"k_badge_1":true,"k_hm_1":true,"k_badge_3":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await harvest_shore()
	check(leaps==6 and collected==12 and denials==4,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS TIDES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," denied=",denials," items=",collected," jumps=",leaps," surf=",afloat)
	quit(0 if issues.is_empty() else 1)
