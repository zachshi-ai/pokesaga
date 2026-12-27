extends "res://tools/test_kalos_tides.gd"
var gifts:=0
var draws:=0
var duels:=0
var doors_seen:=0
var city

func present(x:int,y:int,direction:String,job:String)->void:
	if not seek(x,y):return
	var before:Dictionary={}
	for data in city.GIFTS[job]:before[data[0]]=game._bag_count(data[0])
	for i in 2:
		action(direction)
		if not check(game._flags().get("ks_office_"+job,false),"gift "+job):return
		for data in city.GIFTS[job]:
			if not check(game._bag_count(data[0])==before[data[0]]+int(data[1]),"gift number "+job):return
			for row in game.bag_items:
				if row.name==data[0]:
					if not check(row.category==data[2],"bag "+job+str(row)):return
					if row.category=="held":check(row.held in ["QUICK_CLAW","EXPERT_BELT"],"hold "+job)
					if row.category=="evo":check(row.evo=="PRISM_SCALE","scale")
		if i==0:reload_walk()
	gifts+=1

func damage(script,held:String,species:int,seed_value:int)->int:
	var foe=load("res://core/battle.gd").make_combatant(species,50,[33],"")
	var lead=load("res://core/battle.gd").make_combatant(6,50,[53],"")
	lead.held=held
	var battle=script.new(seed_value)
	battle.start([lead],[foe])
	return battle.damage(battle.cur_a(),battle.cur_b(),db.moves[53])

func belt_case()->void:
	var basic=load("res://core/battle.gd")
	for mode in [basic,load("res://core/unova_side_film_battle.gd")]:
		for species in [1,19,7]:
			for n in range(11,21):
				var first:=damage(basic,"",species,n)
				var goal:int=roundi(first*1.2) if species==1 else first
				if not check(first>0 and damage(mode,"EXPERT_BELT",species,n)==goal,"belt "+str(species)):return
				duels+=1

func offices()->void:
	place(S,123,149)
	way(123,149,U,"zone_86",11,16)
	present(11,10,"up","claw")
	way(17,8,R,"zone_87",17,8)
	present(10,9,"up","timing")
	way(17,8,R,"zone_86",17,8)
	way(11,16,D,S,123,149)
	place(W,17,164)
	way(17,164,U,"zone_91",11,16)
	if not seek(11,11):return
	await shot("track")
	way(6,7,L,"zone_92",6,7)
	# The seated cartographer and the sketch on the same desk have
	# independent interactions from neighbouring standing cells.
	for visit in [[13,"从楼下沿着喷泉北边"],[14,"制图员正用圆规"]]:
		if not seek(visit[0],11):return
		world.facing="up"
		game._on_action()
		check(str(game._last_dialog_lines()).contains(visit[1]),"desk target "+str(visit[0]))
		if not snapshots.is_empty():
			for tick in 32:await process_frame
			await shot("map-desk-"+str(visit[0]))
		game._close_all_dialogs()
	way(6,7,L,"zone_91",6,7)
	way(11,16,D,W,17,164)
	place(W,30,101)
	way(30,101,U,"zone_144",11,16)
	way(16,8,R,"zone_145",16,8)
	way(16,8,R,"zone_144",16,8)
	way(11,16,D,W,30,101)
	place(E,97,154)
	way(97,154,U,"zone_111",11,16)
	if not seek(15,13):return
	action("up")
	if not check(not game._flags().has("ks_office_veil"),"no veil"):return
	game.save_data.party.append(load("res://core/party.gd").make(669,18,[33]))
	present(15,13,"up","veil")
	if not seek(11,10):return
	await shot("shoot")
	way(18,7,R,"zone_112",18,7)
	way(6,7,L,"zone_113",6,7)
	present(16,11,"up","scale")
	way(6,7,L,"zone_112",6,7)
	way(18,7,R,"zone_111",18,7)
	way(11,16,D,E,97,154)
	place(N,37,78)
	way(37,78,U,"zone_114",11,16)
	if not seek(18,7):return
	if not world.step(R):
		report("landing")
		return
	world.tick_walk(1.)
	current=world.map_data.id
	transitions+=1
	if not check(current=="kalos_zone_115" and game._flags().get("ks_empty_office",false) and not game._dialogs.is_empty(),"missing visitor"):return
	if not check(world.find_child("HallVisitor",true,false)!=null,"no visitor"):return
	if snapshots:
		for tick in 28:await process_frame
		if not check(world.find_child("HallVisitor",true,false)!=null,"visitor unloaded"):return
	await shot("visitor")
	game._close_all_dialogs()
	if snapshots:
		for tick in 40:await process_frame
		if not check(world.find_child("HallVisitor",true,false)==null,"visitor never departed"):return
	reload_walk()
	for tick in 2:await process_frame
	if not check(world.find_child("HallVisitor",true,false)==null,"stuck visitor"):return
	way(6,7,L,"zone_116",6,7)
	present(9,12,"left","belt")
	present(17,12,"up","protein")
	if not seek(13,11):return
	await shot("dojo")
	way(6,7,L,"zone_115",6,7)
	way(18,7,R,"zone_114",18,7)
	way(18,7,R,"zone_115",18,7)
	if not check(world.find_child("HallVisitor",true,false)==null,"repeated visitor"):return
	way(18,7,R,"zone_114",18,7)
	way(11,16,D,N,37,78)
	doors_seen+=1

func prize()->void:
	place(P,134,71)
	way(134,71,U,"zone_118",11,19)
	if not check(world._npc_at(Vector2i(11,13)).get("name","")=="实习记者","too early"):return
	update_story("k_alexa")
	if not check(world._npc_at(Vector2i(11,13)).get("name","")=="三色堇","reporter missing"):return
	if not seek(11,15):return
	action("up")
	if not press("先不坐"):return
	way(11,19,D,P,134,71)
	way(152,76,U,"zone_147",7,14)
	if not seek(7,10):return
	await shot("loto")
	game.save_data.js_trainer_id=0
	var visitor=load("res://core/party.gd").make(25,10,[33])
	visitor.ot_id=12345
	for n in [1,2,3,4,5]:
		var id:int=[0,5,45,345,2345,12345][n]
		var label:String=city.PRIZES[n][0]
		var before:int=game._bag_count(label)
		game.save_data.kalos_loto={"date":Time.get_date_string_from_system(),"number":id}
		game.save_data.boxes=[{"mons":[visitor.duplicate(true)]}]
		game.save_data.boxes[0].mons[0].is_egg=true
		action("up")
		if not press("核对号码"):return
		game._close_all_dialogs()
		if not check(not game.save_data.kalos_loto.get("paid",false),"egg"):return
		game.save_data.boxes[0].mons[0].is_egg=false
		action("up")
		if not press("核对号码"):return
		game._close_all_dialogs()
		reload_walk()
		action("up")
		if not check(game._bag_count(label)==before+1 and game.panel_open==0 and game.save_data.kalos_loto.get("paid",false),"claim "+label):return
		draws+=1
	way(7,14,D,P,152,76)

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
	city=load("res://core/kalos_offices.gd")
	game._flags().k_visited_kalos_lumiose=true
	belt_case()
	await offices()
	await prize()
	check(draws==5 and duels==60 and gifts==6 and doors_seen==1,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS OFFICES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," gifts=",gifts," tickets=",draws," damage=",duels)
	quit(0 if issues.is_empty() else 1)
