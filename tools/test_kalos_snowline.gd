extends "res://tools/test_kalos_tides.gd"
var slides:=0
var broken:=0
func glide(x:int,y:int,d:Vector2i,n:int)->void:
	if not seek(x,y):return
	var start:=Vector2i(x,y)
	if not check(world.step(d),"skid missing"):return
	for i in n:
		world.tick_walk(1.)
		if not check(world.is_ice(world.player_pos) and world.auto_step_dir()==d,"slide failed"):return
		if not check(not world.step(Vector2i(d.y,d.x)),"turned on ice"):return
		if not check(world.step(d),"stopped prematurely"):return
	world.tick_walk(1.)
	if check(world.player_pos==start+d*(n+1) and not world.is_ice(world.player_pos),"wrong stop"):slides+=1

func charge(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	if not check(Saddle.at(world.map_data,world.player_pos)==473,"not mounted"):return
	if not check(not world.can_step(d),"no rock"):return
	action(DIR[d])
	if not check(world.can_step(d),"charge failed"):return
	reload_walk()
	if check(world.can_step(d) and Saddle.at(world.map_data,world.player_pos)==473,"lost saddle"):broken+=1

func expedition()->void:
	place("zone_31",17,7)
	game._flags().erase("k_factory_reward")
	closed_gate(17,7,R)
	update_story("k_factory_reward")
	way(17,7,R,"dendemille",7,39)
	if not seek(18,41):return
	await shot("news")
	action("up")
	if not check(game._flags().get("k_frost_news",false),"news"):return
	way(20,37,U,"zone_36",9,12)
	way(9,12,D,"dendemille",20,37)
	if not seek(31,39):return
	await shot("bridge")
	way(40,44,U,"zone_34",9,12)
	way(9,12,D,"dendemille",40,44)
	way(21,59,U,"center_dendemille",11,19)
	way(11,19,D,"dendemille",21,59)
	way(49,72,R,"zone_32",4,7)
	closed_gate(17,7,R)
	way(4,7,L,"dendemille",49,72)
	if not seek(24,19):return
	await shot("mill")
	way(24,17,U,"zone_37",9,12)
	way(9,12,D,"dendemille",24,17)
	way(43,17,U,"zone_35",9,12)
	way(9,12,D,"dendemille",43,17)
	way(35,10,U,"frost_entrance",60,117)
	if not seek(59,84):return
	await shot("south")
	if not seek(63,64):return
	await shot("lake")
	if not seek(60,38):return
	await shot("cave")
	way(60,37,U,"frost_main",39,46)
	glide(39,37,U,5)
	glide(39,31,D,5)
	way(27,31,U,"zone_315",37,66)
	glide(37,65,U,4)
	if not seek(46,55):return
	await shot("b2")
	way(46,55,U,"zone_316",40,67)
	if not seek(49,67):return
	glide(51,67,D,5)
	if not seek(55,61):return
	await shot("ribbon")
	reload_walk()
	way(66,84,D,"zone_315",72,57)
	way(74,52,D,"frost_main",64,18)
	way(55,18,U,"zone_315",65,52)
	way(46,61,D,"frost_main",36,26)
	way(36,26,U,"zone_315",46,61)
	if not seek(38,24):return
	game._flags().erase("k_frost_news")
	closed_gate(38,24,D)
	update_story("k_frost_news")
	way(38,24,D,"frost",19,26)
	glide(20,23,R,5)
	glide(26,23,L,5)
	collect("k_pick_frostcavern_3",12,19,"up")
	if not seek(35,19):return
	await shot("rescue")
	update_story("k_abomasnow")
	if not seek(38,19):return
	action("up")
	if not check(game._flags().get("ks_abomasite",false),"stone"):return
	way(19,26,D,"zone_315",38,24)
	way(37,66,D,"frost_main",27,31)
	way(39,46,D,"frost_entrance",60,37)
	way(61,117,D,"dendemille",36,10)
	way(49,72,R,"zone_32",4,7)
	way(17,7,R,"17",16,56)
	if not seek(23,56):return
	await shot("start")
	charge(28,55,R)
	collect("k_pick_route17_0",36,39,"up")
	if not seek(48,49):return
	await shot("tracks")
	charge(75,21,R)
	collect("k_pick_route17_1",83,21,"up")
	if not seek(72,51):return
	await shot("ridge")
	charge(51,77,D)
	collect("k_pick_route17_3",54,84,"up")
	if not seek(85,78):return
	check(Saddle.at(world.map_data,world.player_pos)==0,"platform")
	await shot("lookout")
	collect("k_pick_route17_4",90,95,"up")
	way(110,96,R,"zone_212",4,7)
	way(4,7,L,"17",110,96)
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
	await expedition()
	check(broken==3 and closed==3 and slides==6 and collected==5,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS SNOWLINE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," items=",collected," blocks=",closed," slides=",slides," charges=",broken)
	quit(0 if issues.is_empty() else 1)
