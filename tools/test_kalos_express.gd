extends "res://tools/test_kalos_tides.gd"
var splice:=0
var safari_battles:=0
var gifts:=0
var grants:=0

func tickets()->void:
	place(E,85,144)
	way(85,144,U,"lumiose_station",10,30)
	closed_gate(31,14,U)
	update_story("k_champion")
	update_story("k_parade")
	collect("k_train_pass",18,23,"up")
	if not check(game._bag_count("ＴＭＶ自由票")==1,"no pass"):return
	if not seek(31,16):return
	await shot("train")
	way(31,14,U,"kiloude_station",11,74)
	if not seek(7,79):return
	var stock:int=game._bag_count("活力块")
	for answer in ["映雪市","先不答","密阿雷市"]:
		action("up")
		if not press(answer):return
		game._close_all_dialogs()
		if not check(game._bag_count("活力块")==stock+int(answer=="密阿雷市"),"question"):return
	action("up")
	if check(game._bag_count("活力块")==stock+1,"duplicate quiz"):gifts+=1
	reload_walk()
	way(11,85,D,"kiloude",20,89)
	if not seek(21,92):return
	await shot("station")

func splicers()->void:
	if not seek(12,10):return
	var unova=load("res://core/unova_side.gd")
	var party=load("res://core/party.gd")
	var row:Dictionary=unova.book().filter(func(r):return r.id=="b2_splicers")[0]
	action("up")
	if not check(game._bag_count("基因之楔")==0,"free key without Kyurem"):return
	game.save_data.party.append(party.make(646,74,[58]))
	var ally:Dictionary=party.make(644,70,[85])
	ally.test_uuid="Zekrom from Unova"
	game.save_data.party.append(ally)
	for first in [true,false]:
		game._flags().erase("us_b2_splicers")
		if first:action("up")
		unova.interact(game,row)
		game._close_all_dialogs()
		for i in 2:action("up")
		if not check(game._bag_count("基因之楔")==1,"duplicate key"):return
		game._use_bag_item("基因之楔")
		if not press("合体"):return
		game._close_all_dialogs()
		if not check(not unova.has_mon(game,644) and game.save_data.party.any(func(m):return m.get("form","")=="KYUREM_BLACK"),"fusion"):return
		reload_walk()
		game._use_bag_item("基因之楔")
		if not press("分离"):return
		game._close_all_dialogs()
		if check(game.save_data.party.any(func(m):return m.get("test_uuid","")=="Zekrom from Unova" and int(m.species_id)==644),"separation"):splice+=1
		if first:game._consume_item("基因之楔")

func household(n:int,x:int,y:int)->void:
	var flag:="ks_tm"+str(n)
	collect(flag,x,y,"up")
	var item:String=Field.machine_name(game,n,false)
	reload_walk()
	action("up")
	if check(game._bag_count(item)==1 and not world._npc_at(Vector2i(x,y-1)).is_empty(),"duplicate gift or vanished resident"):grants+=1

func neighbours()->void:
	way(32,90,U,"zone_235",10,14)
	if not seek(8,10):return
	var start:int=game._bag_count("活力碎片")
	action("up")
	if not check(game._bag_count("活力碎片")==start,"free revive"):return
	game.save_data.party.append(load("res://core/party.gd").make(3,60,[572]))
	for n in 2:action("up")
	if check(game._bag_count("活力碎片")==start+1,"petal demonstration"):gifts+=1
	way(10,14,D,"kiloude",32,90)
	way(40,90,U,"center_kiloude",11,19)
	if not seek(16,15):return
	var mon:Dictionary=game.save_data.party[0]
	mon.ivs={"hp":30,"atk":31,"def":0,"spa":10,"spd":8,"spe":31}
	var lines:=str(load("res://core/kalos_kiloude.gd").appraisal(mon))
	check("攻击、速度" in lines and "防御" in lines and "110" in lines,"judge "+lines)
	action("down")
	if not press(mon.name):return
	game._close_all_dialogs()
	way(11,19,D,"kiloude",40,90)
	if not seek(46,89):return
	await shot("square")
	way(58,90,U,"zone_240",10,14)
	household(91,12,10)
	way(10,14,D,"kiloude",58,90)
	way(25,59,U,"zone_238",10,14)
	household(58,8,10)
	way(10,14,D,"kiloude",25,59)
	way(36,59,U,"zone_239",10,14)
	splicers()
	way(10,14,D,"kiloude",36,59)

func reserve()->void:
	way(68,58,U,"friend_safari_gate",8,16)
	closed_gate(10,6,U)
	if not seek(5,11):return
	action("up")
	if not press("可尔妮"):return
	game._close_all_dialogs()
	var ids:Array=game.save_data.kalos_safari_cards["1"].duplicate()
	reload_walk()
	way(10,6,U,"friend_safari",23,36)
	if not seek(23,20):return
	if not check(not world.wild_tile_here(),"central walk"):return
	await shot("safari")
	game.rng.seed=40969
	var explore=load("res://core/kalos_side_explore.gd")
	for pt in [Vector2i(14,16),Vector2i(31,16),Vector2i(31,27),Vector2i(14,26)]:
		if not seek(pt.x,pt.y):return
		if not check(world.wild_tile_here(),"missing habitat"):return
		for i in 100:
			if explore.step(game):
				if not check(is_instance_valid(game.active_battle),"no opponent"):return
				var enemy:Dictionary=game.active_battle.battle.cur_b()
				if check(int(enemy.level)==30 and int(enemy.species_id) in ids,"wrong Safari encounter"):safari_battles+=1
				game.active_battle.finished.emit("fled")
				game._close_all_dialogs()
				break
	way(23,36,D,"friend_safari_gate",10,6)
	if not seek(5,11):return
	action("up")
	if not press("可尔妮"):return
	game._close_all_dialogs()
	var restored:Array=game.save_data.kalos_safari_cards["1"]
	check(restored.map(func(id):return int(id))==ids,"card changed "+str(restored)+" wanted "+str(ids))
	way(8,16,D,"kiloude",68,58)

func ride()->void:
	await tickets()
	await neighbours()
	await reserve()
	if not seek(46,79):return
	await shot("maison")
	way(46,75,U,"battle_maison",12,20)
	for trip in [[7,12,"离开"],[18,12,"返回"]]:
		if not seek(trip[0],trip[1]):return
		action("up")
		if not press(trip[2]):return
	way(12,6,U,"zone_242",18,27)
	if not seek(18,13):return
	await shot("match")
	action("up")
	way(18,27,D,"battle_maison",12,6)
	way(12,20,D,"kiloude",46,75)
	if not seek(48,52):return
	check(world._npc_at(Vector2i(48,51)).is_empty(),"early rival")
	update_story("ks_maison_played")
	check(world._npc_at(Vector2i(48,51)).get("kalos_side","")=="rival","rival")
	await shot("lake")
	way(20,89,U,"kiloude_station",11,85)
	way(11,74,U,"lumiose_station",31,14)
	way(10,30,D,E,85,144)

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
	await ride()
	check(closed==2 and splice==2 and grants==2 and collected==3 and gifts==2 and safari_battles==4 and saves==6,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS EXPRESS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," fusions=",splice," gifts=",gifts," machines=",grants," encounters=",safari_battles," closed=",closed)
	quit(0 if issues.is_empty() else 1)
