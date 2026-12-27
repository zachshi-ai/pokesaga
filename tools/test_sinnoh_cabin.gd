extends "res://tools/test_sinnoh_towns.gd"
## Leave the quay, visit either side of the bed and return through the same door.
const HOME:="canalave_city_sailor_eldritch_house"
var views:=0

func picture(tag:String)->void:
	if not issues.is_empty():return
	var args:=OS.get_cmdline_user_args()
	if args and DisplayServer.get_name()!="headless":
		# Capture the line after the dialogue box has opened.
		if tag=="3-recovery":
			for tick in 24:await process_frame
		await RenderingServer.frame_post_draw
		if root.get_texture().get_image().save_png(args[0]+"/"+tag+".png")!=OK:report("failed export")
	views+=1

func pose(rest:bool)->void:
	if not issues.is_empty():return
	var child:Dictionary=world._npc_at(Vector2i(5,5))
	if child.get("cabin_rest",false)!=rest or child.get("local_id","")!="LOCALID_LITTLE_BOY":report("bedside occupancy")
	if not world._npc_at(world.player_pos).is_empty():report("player trapped")
	var shown:=0
	for node in world._npc_nodes:
		if node.has_meta("rest"):shown+=1
	if shown!=int(rest):report("sleeping pose "+str(shown))

func check_reload()->void:
	if not issues.is_empty():return
	var before:Vector2i=world.player_pos
	game._persist()
	game._restore_from_save()
	game._close_all_dialogs()
	if world.player_pos!=before or world.map_data.id!=current:report("bedside restore")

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
	game.save_data.party=members.compact([members.make(392,52,[53,249,70,431])])
	game._flags().merge({"s_started":true,"s_poketch":true,"s_fantina_ready":true,"s_starter":390,"s_badge_5":true,"s_canalave_rival":true},true)
	game.save_data.js_repel=1000
	load_start("canalave",7,46)
	# A badge and a carried party cannot stand in for the Celestic errand.
	if seek(7,45):
		game._move("up")
		world.tick_walk(1.)
		if world.map_data.id!=current or world.player_pos!=Vector2i(7,45) or not str(game._last_dialog_lines()).contains("神和镇"):
			report("missing delivery gate")
		game._close_all_dialogs()
	game._flags().merge({"s_surf":true,"s_hm_3":true},true)
	leave(7,45,U,HOME,4,8)
	pose(false)
	await picture("1-afternoon")
	if use_at(6,7):
		if feature!="CanalaveHouse_Berth" or game._flags().get("s_sailor_son",false):report("early trigger")
		expect_message()
	leave(4,8,D,"canalave",7,45)
	game._flags().s_national_dex=true
	leave(7,45,U,HOME,4,8)
	pose(true)
	await picture("2-asleep")
	check_person(8,5,"up","House_PokefanF")
	if use_at(7,7):
		if feature!="CanalaveHouse_Berth" or not game._flags().get("s_sailor_son",false):report("missed berth")
		expect_message()
	check_reload()
	pose(true)
	check_person(5,6,"up","House_LittleBoy")
	if game._flags().get("s_son_cured",false):report("early cure")
	game._flags().s_cresselia_roaming=true
	Side.give(game,"LUNAR_WING")
	var feather:String=Side.item_name("LUNAR_WING")
	if game._bag_count(feather)!=1:report("wing missing")
	if use_at(6,7):
		if feature!="CanalaveHouse_Berth" or not game._flags().get("s_son_cured",false) or game._bag_count(feather):report("cure")
		await picture("3-recovery")
		expect_message()
	check_reload()
	pose(false)
	await picture("4-awake")
	check_person(5,6,"up","House_LittleBoy")
	if game._bag_count(feather)!=0:report("wing returned")
	leave(4,8,D,"canalave",7,45)
	if issues.is_empty() and (spoken!=3 or views!=4 or transitions!=4):report("short visit")
	print("CABIN ","PASS" if issues.is_empty() else "FAIL"," views=",views," steps=",steps," gates=",transitions," sides=",calls," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
