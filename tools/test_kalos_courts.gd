extends "res://tools/test_kalos_tides.gd"
var turns:=0
var resumed:=0
var people:=0
func only_one(active:bool)->bool:
	var count:=0
	for mid in ["kalos_zone_153","kalos_zone_154","kalos_zone_155"]:
		var rows=load("res://core/kalos_side.gd").decorate(db.load_map("kalos",mid),game._flags(),[])
		for row in rows:
			if row.get("kalos_side","")=="mimi":count+=1
	if not check(count==int(active),"Mimi count "+str(count)):return false
	resumed+=1
	return true

func find_npc(id:String,x:int,y:int)->bool:
	var hit:bool=world.npcs.any(func(n):return n.get("kalos_side","")==id and vec(n.at)==Vector2i(x,y))
	if not check(hit,"missing "+id):return false
	people+=1
	return true

func befriend(x:int,y:int,text:String,spot:int)->void:
	if not find_npc("mimi",x,y) or not seek(x,y+1):return
	await shot("mimi"+str(spot))
	action("up")
	if not press(text):return
	game._close_all_dialogs()
	if text=="离开":
		if not find_npc("mimi",x,y):return
	else:
		if not check(world.npcs.all(func(n):return n.get("kalos_side","")!="mimi"),"stayed after choice"):return
	reload_walk()
	var ok:=text=="跳舞"
	if not only_one(not ok):return
	if not check(game._flags().get("ks_mimi",false)==ok and int(game._flags().get("ks_mimi_hide",0))==spot,"hidden state"):return
	turns+=1

func street()->void:
	place(S,77,141)
	if not seek(89,131):return
	await shot("court")
	way(89,129,U,"lumiose_galettes",29,54)
	update_story("ks_case2")
	for j in range(4):
		var x:int=[31,24,21,18][j]
		var y:int=[49,47,43,37][j]
		if not find_npc("alley"+str(j),x,y) or not seek(x,y+1):return
		if j==0:await shot("chalk")
		update_story("ks_alley"+str(j))
	if not find_npc("emma",12,35) or not seek(12,36):return
	action("up")
	reload_walk()
	if not only_one(true):return
	way(29,54,D,S,89,129)
	way(49,142,L,W,84,208)
	way(30,61,U,N,27,141)
	if not find_npc("galette",80,49) or not seek(80,50):return
	await shot("stall")
	way(66,45,U,"zone_153",29,54)
	await befriend(11,42,"离开",0)
	await befriend(11,42,"追过去",1)
	way(29,54,D,N,66,45)
	way(118,57,U,"zone_154",29,54)
	await befriend(15,36,"微笑",2)
	way(29,54,D,N,118,57)
	way(173,56,R,E,34,37)
	way(101,129,U,"zone_155",29,54)
	await befriend(12,37,"跳舞",0)
	way(29,54,D,E,101,129)
	way(34,37,L,N,173,56)
	way(66,45,U,"zone_153",29,54)
	if not only_one(false):return
	way(29,54,D,N,66,45)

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
	game._flags().merge({"k_starter":656,"k_plant":true,"k_champion":true,"k_prism":true,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await street()
	check(people==11 and turns==4 and resumed==6,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS COURTS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," actors=",people," choices=",turns," counts=",resumed)
	quit(0 if issues.is_empty() else 1)
