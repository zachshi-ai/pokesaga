extends "res://tools/test_kalos_tides.gd"
var visits:=0
var works:=0
var routes:=0

func inspect_at(x:int,y:int,id:int)->void:
	if not seek(x,y+1):return
	var obj:Dictionary=world.object_at(Vector2i(x,y))
	if not check(int(obj.get("gallery_id",-1))==id,"unlabelled work"):return
	world.facing="up"
	game._on_action()
	if check(not game._dialogs.is_empty(),"plaque didn't open"):works+=1
	game._close_all_dialogs()

func see(phase:int)->void:
	if not seek(32,11):return
	await process_frame
	var board=world.find_child("ExitSigns",true,false)
	if not check(is_instance_valid(board) and board.damaged==(phase==1),"mismatch case state"):return
	if not check(world.npcs.any(func(n):return n.get("name","")=="美术馆馆长")==bool(phase),"director"):return
	await shot("canvas"+str(phase))
	inspect_at(32,8,0)
	var label:String=preload("res://core/kalos_gallery.gd").plaque(game._flags(),world.object_at(Vector2i(32,8)))
	if not check(label.contains("油漆")==(phase==1),"label case state"):return
	if phase:
		if not seek(36,12):return
		action("up")
		if not check(game._flags().get("ks_canvas" if phase==1 else "ks_last_witness",false),"witness"):return
	if not seek(29,23):return
	action("up")
	if not press("听导览"):return
	game._close_all_dialogs()
	visits+=1

func circuit()->void:
	place(N,77,80)
	way(77,80,U,"lumiose_museum",32,26)
	await see(0)
	inspect_at(18,11,1)
	if not seek(16,15):return
	action("up")
	if not check(game._flags().get("ks_tm82",false),"TM82"):return
	reload_walk()
	way(11,17,L,"zone_105",11,17)
	inspect_at(25,12,4)
	inspect_at(32,9,3)
	inspect_at(39,12,5)
	way(15,9,L,"zone_106",15,9)
	inspect_at(20,6,6)
	inspect_at(32,5,8)
	if not seek(32,10):return
	await shot("lens")
	inspect_at(44,6,7)
	reload_walk()
	way(49,9,R,"zone_105",49,9)
	way(53,17,R,"lumiose_museum",53,17)
	inspect_at(46,11,2)
	way(32,26,D,N,77,80)
	routes+=1
	update_story("ks_gang2")
	place(P,174,86)
	way(174,86,U,"zone_127",7,14)
	way(13,6,R,"looker_bureau",4,6)
	if not seek(10,9):return
	action("up")
	if not check(game._flags().get("ks_museum_case",false),"no report"):return
	reload_walk()
	way(4,6,L,"zone_127",13,6)
	way(7,14,D,P,174,86)
	place(N,77,80)
	way(77,80,U,"lumiose_museum",32,26)
	await see(1)
	reload_walk()
	way(53,17,R,"zone_105",53,17)
	way(49,9,R,"zone_106",49,9)
	way(15,9,L,"zone_105",15,9)
	update_story("ks_suit2")
	update_story("ks_letter")
	way(11,17,L,"lumiose_museum",11,17)
	await see(2)
	way(32,26,D,N,77,80)
	routes+=1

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
	await circuit()
	check(visits==3 and works==11 and routes==2,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS GALLERY ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," visits=",visits," labels=",works," routes=",routes)
	quit(0 if issues.is_empty() else 1)
