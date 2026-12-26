extends "res://tools/test_kalos_tides.gd"
var reservations:=0
var refusals:=0
var belt:=0

func visit(door:Array,room:String,mat:Vector2i,pos:Vector2i,tag:String,formats:Array,price:int)->void:
	place(door[0],door[1],door[2])
	way(door[1],door[2],U,room,mat.x,mat.y)
	if not seek(pos.x,pos.y):return
	await shot(tag)
	game.save_data.money=999999
	if tag=="sushi":
		action("up")
		if not check(not game.save_data.has("kalos_dining") and game.panel_open==0,"early sushi"):return
		refusals+=1
		update_story("ks_case1")
		if not seek(14,23):return
		await shot("belt")
		if snapshots:
			var field=world.find_child("ExitSigns",true,false)
			if not check(field!=null and field.rail.size()==4,"no belt"):return
			var start:int=field.rail_offset
			for n in range(60):
				await process_frame
				if field.rail_offset!=start:
					belt+=1
					break
			if not check(belt==1,"belt jam"):return
		if not seek(pos.x,pos.y):return
	var team=game.save_data.party
	game.save_data.party=[team[0]]
	action("up")
	if not press(formats[0]):return
	game._close_all_dialogs()
	if not check(game.save_data.money==999999 and not game.save_data.has("kalos_dining"),"short team"):return
	refusals+=1
	game.save_data.party=team
	for style in formats:
		game.save_data.money=0
		action("up")
		if not press(style):return
		game._close_all_dialogs()
		if not check(not game.save_data.has("kalos_dining"),"free dinner"):return
		refusals+=1
		game.save_data.money=999999
		action("up")
		if not press(style) or not press("稍后继续"):return
		reload_walk()
		if not check(game.save_data.get("kalos_dining",{}).get("tag","")==tag,"lost order"):return
		action("up")
		if not press("稍后继续"):return
		if not check(game.save_data.money==999999-price,"incorrect bill"):return
		game.save_data.erase("kalos_dining")
		reservations+=1
	way(mat.x,mat.y,D,door[0],door[1],door[2])

func trek()->void:
	game.save_data.kalos_style=90
	game.save_data.party.append(load("res://core/party.gd").make(6,62,[53]))
	game.save_data.party.append(load("res://core/party.gd").make(25,60,[85]))
	await visit([S,77,141],"zone_141",Vector2i(15,39),Vector2i(15,34),"lenah",["双打"],2700)
	await visit([P,76,97],"zone_126",Vector2i(15,39),Vector2i(12,34),"leyeah",["三打","轮盘"],13500)
	await visit([P,179,116],"zone_140",Vector2i(15,39),Vector2i(15,33),"lewow",["轮盘","双打","三打"],90000)
	await visit([P,79,113],"sushi_high_roller",Vector2i(14,40),Vector2i(14,36),"sushi",["轮盘","三打","双打"],500000)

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
	game._flags().merge({"k_starter":656,"k_plant":true,"k_prism":true,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await trek()
	check(reservations==9 and refusals==14,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS DINING ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," bookings=",reservations," refused=",refusals," belt=",belt)
	quit(0 if issues.is_empty() else 1)
