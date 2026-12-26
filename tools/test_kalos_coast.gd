extends "res://tools/test_kalos_parfum.gd"
## Exercise the actual controls in an isolated slot. Boss battles, gifts
## and trainer progression are run by the uninterrupted version journeys.
const Wheels=preload("res://core/kalos_wheels.gd")
const Saddle=preload("res://core/kalos_rides.gd")
var circuits:=0
var riding_steps:=0
var pits:=0
var mounted:=0
var registered:=0
var scales:=0

func press_step(dir:Vector2i)->bool:
	if world.has_meta(Wheels.REG):
		var from:Vector2i=world.player_pos
		game._move(DIR[dir])
		riding_steps+=1
		return world.player_pos==from+dir
	return world.step(dir)

func restart()->bool:
	if not seek(104,103):return false
	action("left")
	if not press("挑战一圈"):return false
	game._close_all_dialogs()
	registered+=1
	return check(world.has_meta(Wheels.REG),"no referee")

func loop()->void:
	if not restart():return
	if not seek(107,103) or not seek(107,97):return
	check(int(world.get_meta(Wheels.REG).index)==1,"missed line")
	# A shortcut across the pedestrian mall invalidates the lap.
	if not seek(102,96):return
	check(not world.has_meta(Wheels.REG) and not game._flags().has("ks_cycle_best"),"cut across town")
	if not restart():return
	if not seek(104,99) or not seek(107,99) or not seek(107,103):return
	check(int(world.get_meta(Wheels.REG).index)==0,"backwards start counted")
	if not seek(107,101):return
	await shot("start")
	game._use_bag_item(Wheels.ITEM)
	check(not world.bike and not world.has_meta(Wheels.REG),"dismount")
	game._use_bag_item(Wheels.ITEM)
	if not restart():return
	if not seek(107,103):return
	for x in [107,109]:
		if circuits and not restart():return
		for point in [[x,103],[x,97],[107,90],[117,90],[117,81],[117,70],[119,68],
			[121,66],[128,66],[130,68],[132,70],[132,95],[132,102],[130,104],[128,106],
			[123,106],[123,116],[114,116],[107,116],[107,103],[107,101]]:
			if not seek(point[0],point[1]):return
			if point==[117,81] and not circuits:await shot("bend")
			if point==[114,116] and not circuits:await shot("gym")
			if not check(world.has_meta(Wheels.REG)==(point!=[107,101]),"premature finish "+str(point)):return
		if not check(int(game._flags().get("ks_cycle_best",0))>105,"no best"):return
		circuits+=1
	await shot("finish")
	reload_walk()
	check(world.bike and not world.has_meta(Wheels.REG) and game._flags().has("ks_cycle_best"),"lap reload")
	way(93,93,U,"cyllage_bike_shop",7,10)
	check(not world.bike,"rode inside")
	way(7,10,D,"cyllage",93,93)
	check(not world.bike,"rode out of shop")

func shop()->void:
	if not seek(93,95):return
	await shot("store")
	game._toggle_bike()
	check(not world.bike,"foreign bike")
	way(93,93,U,"cyllage_bike_shop",7,10)
	if not seek(8,7):return
	await shot("display")
	action("up")
	if not press("一只"):return
	game._close_all_dialogs()
	check(not game._flags().has("k_bike"),"failed quiz")
	action("up")
	if not press("两只") or not press("绿色单车"):return
	game._close_all_dialogs()
	action("up")
	check(game._flags().get("k_bike","")=="mint" and game._bag_count(Wheels.ITEM)==1,"bike gift")
	game._use_bag_item(Wheels.ITEM)
	check(not world.bike,"mounted indoors")
	reload_walk()
	way(7,10,D,"cyllage",93,93)
	game._use_bag_item(Wheels.ITEM)
	check(world.bike,"no bike")
	await loop()

func socket(x:int,y:int,face:String,locked:=false)->void:
	if not seek(x,y):return
	var delta:Vector2i={"down":D,"right":R,"up":U,"left":L}[face]
	var target:Vector2i=world.player_pos+delta*2
	if not check(not world.can_step(delta) and not world.can_enter(target,delta,true),"no boulder or hole"):return
	action(face)
	if locked:
		check(not world.hole_filled(target) and not world.can_step(delta),"crossed before badge")
		refused+=1
		return
	if not check(world.hole_filled(target) and world.can_step(delta),"push"):return
	if not seek(target.x,target.y):return
	pits+=1
	reload_walk()
	check(world.hole_filled(target),"pit reload")

func motor()->void:
	way(75,25,R,"zone_46",4,6)
	way(17,6,R,"9",10,57)
	if not seek(20,57):return
	await shot("station")
	if not seek(30,52):return
	check(Saddle.at(world.map_data,world.player_pos)==111 and world._player_sprite.hframes==9,"no saddle")
	mounted+=1
	await shot("rider")
	reload_walk()
	check(Saddle.at(world.map_data,world.player_pos)==111,"lost mount")
	check(not world.can_step(R),"walked over rock")
	action("right")
	check(world.can_step(R),"charge")
	if not seek(54,73):return
	check(Saddle.at(world.map_data,world.player_pos)==0,"stuck on mount")
	await shot("rest")
	if not seek(95,82):return
	if not seek(83,73):return
	way(95,47,U,"glitter_entrance",26,75)
	if not seek(25,33):return
	await shot("vein")
	way(44,6,U,"glitter",29,42)
	if not seek(29,32):return
	check(Field.terrain(world.map_data,world.player_pos,false)=="ambush_dust","dust habitat")
	if not seek(29,22):return
	await shot("pit")
	way(29,42,D,"glitter_entrance",44,6)
	way(26,75,D,"9",95,47)
	way(10,57,L,"zone_46",17,6)
	way(4,6,L,"ambrette",75,25)

func coast()->void:
	place("7_west",34,80)
	for entry in [[34,79,"北口"],[13,100,"南口"]]:
		var door:Dictionary=world.warp_at(Vector2i(entry[0],entry[1]))
		if not check(door.get("kalos_label","")=="串连地洞・"+entry[2],"ambiguous passage"):return
	way(34,80,U,"cave",82,34)
	if not seek(67,26):return
	await shot("upper")
	if not seek(41,29):return
	check(not world.can_step(L),"shortcut from behind")
	way(82,34,D,"7_west",34,80)
	way(13,101,U,"cave",59,55)
	if not seek(53,46):return
	await shot("fork")
	if not seek(52,39):return
	await shot("stone")
	socket(52,39,"up",true)
	way(17,55,D,"8",120,19)
	await shot("mouth")
	way(120,19,U,"cave",17,55)
	if not seek(17,50):return
	await shot("lower")
	way(17,55,D,"8",120,19)
	if not seek(119,24):return
	await shot("coast")
	way(114,97,D,"ambrette",70,6)
	if not seek(60,28):return
	await shot("town")
	await motor()
	way(54,12,U,"ambrette_aquarium",19,23)
	if not seek(13,14):return
	await shot("aquarium")
	closed_gate(4,9,U)
	update_story("k_fossil")
	way(4,9,U,"8",99,94)
	if not seek(94,55):return
	await shot("beach")
	if not seek(70,55,true):return
	await shot("secret")
	if not check(world.object_at(Vector2i(71,55)).has("scale_beacon"),"beacon out of reach"):return
	world.facing="right"
	game._on_action()
	if not check(not game._dialogs.is_empty(),"no clue"):return
	game._close_all_dialogs()
	var before:int=game._bag_count("心之鳞片")
	game._flags().k_badge_3=false
	action("down")
	if not check(game._bag_count("心之鳞片")==before,"foreign surf"):return
	game._flags().k_badge_3=true
	action("down")
	if not check(game._flags().get("ks_heart_scale_2",false) and game._bag_count("心之鳞片")==before+1,"lost scale"):return
	reload_walk()
	action("down")
	if not check(game._bag_count("心之鳞片")==before+1,"duplicate scale"):return
	scales+=1
	if not seek(79,56,true):return
	reload_walk()
	if not seek(93,41,true):return
	await shot("pier")
	way(99,7,U,"cyllage",97,123)
	if not seek(103,99):return
	await shot("trainer")
	update_story("k_grant_slope")
	await shop()
	if not issues.is_empty():return
	closed_gate(66,46,U)
	update_story("k_badge_2")
	way(112,81,U,"cave",12,20)
	socket(38,29,"right")
	if not seek(52,36):return
	check(not world.can_step(D),"rolled boulder from wrong side")
	way(82,34,D,"7_west",34,80)
	way(13,101,U,"cave",59,55)
	socket(52,39,"up")
	if not seek(41,29):return
	check(world.hole_filled(Vector2i(40,29)),"short cut lost on return")
	way(17,55,D,"8",120,19)
	socket(112,77,"down")
	way(114,97,D,"ambrette",70,6)
	way(54,12,U,"ambrette_aquarium",19,23)
	way(4,9,U,"8",99,94)
	way(99,7,U,"cyllage",97,123)
	way(66,46,U,"10",66,122)
	if not seek(56,80):return
	await shot("stones")
	way(66,122,D,"cyllage",66,46)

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
	game._flags().merge({"k_starter":656,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_diantha_cafe":true,
		"k_korrina_5":true,"k_dance":true,"k_castle":true,"k_badge_3":true,"k_hm_3":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,127])]
	game._flags().merge({"k_snorlax":true,"k_route7_tag":true,"k_coastal":true,"k_fossil_lab":true,
		"k_hm_4":true,"k_hm_3":true,"k_skates":true},true)
	await coast()
	check(circuits==2 and pits==3 and mounted==1 and closed==2 and refused==1 and registered==4 and scales==1,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS COAST ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" scales=",scales," laps=",circuits," rode=",riding_steps," mounted=",mounted," filled=",pits," refused=",refused+closed," saves=",saves)
	quit(0 if issues.is_empty() else 1)
