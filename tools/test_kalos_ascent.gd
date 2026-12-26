extends "res://tools/test_kalos_tides.gd"
## Exercise all branches, both directions. The main journey covers
## the actual trainer fights and the rival on the fortified bridge.
var sky:=0
var prize:=0

func overhead()->void:
	if not issues.is_empty():return
	var shade=world.find_child("FlightShadows",true,false)
	if not check(is_instance_valid(shade),"no flight"):return
	var visible:={}
	for row in shade.flights:
		for n in int(row[2]):
			var pt:=Vector2i(row[0]+n,row[1])
			visible[pt]=true
			if not check(world.tile_at(pt)==11 and Field.terrain(world.map_data,pt,false)=="ambush_shadow","lost flight "+str(pt)):return
	var elapsed:float=shade.elapsed
	shade._process(.3)
	if not check(shade.elapsed>elapsed,"frozen"):return
	for y in world.tile_size.y:
		for x in world.tile_size.x:
			var pt:=Vector2i(x,y)
			if not check((world.tile_at(pt)==11)==visible.has(pt),"unexpected wild patch "+str(pt)):return
	sky+=visible.size()

func treasury()->void:
	if not seek(61,56):return
	var pt:=Vector2i(61,55)
	var Quest=load("res://core/kalos_side.gd")
	var row:Dictionary=Quest.by_id.dusk_garchompite
	var flags:Dictionary=game._flags()
	if not check(world._npc_at(pt).is_empty() and not Quest.eligible(row,flags,20),"early glint"):return
	update_story("ks_sundial")
	for h in [19,20,21]:
		if not check(Quest.eligible(row,flags,h)==(h==20),"glint hour"):return
	if not check(not Quest.eligible(row,{"ks_sundial":true,"ks_dusk_garchompite":true},20),"duplicate stone"):return
	await shot("ruin")
	prize+=1

func trek()->void:
	place("league_gate",13,7)
	way(13,7,U,"victory",32,74)
	collect("k_pick_victoryroad_0",27,45,"up")
	way(32,38,U,"zone_322",48,78)
	if not seek(33,60,true):return
	await shot("river")
	reload_walk()
	if not seek(18,42,true):return
	way(18,42,U,"zone_323",68,111)
	await process_frame
	overhead()
	way(68,111,D,"zone_322",18,42)
	way(47,41,U,"zone_324",66,81)
	way(66,81,D,"zone_322",47,41)
	way(10,55,L,"zone_323",57,131)
	way(20,105,U,"zone_324",10,24)
	if not seek(23,17):return
	await shot("crack")
	check(not world.can_step(U),"open crack")
	action("up")
	if is_instance_valid(game.active_battle):
		game.active_battle.finished.emit("fled")
		game._close_all_dialogs()
	collect("ks_tm3",23,16,"up")
	reload_walk()
	way(10,24,L,"zone_323",20,105)
	if not seek(48,92):return
	await shot("bridge")
	way(58,87,U,"zone_324",50,88)
	way(50,88,D,"zone_323",58,87)
	way(37,83,U,"zone_324",30,81)
	way(77,62,R,"zone_325",43,70)
	await process_frame
	overhead()
	if not seek(52,49):return
	await shot("rival")
	if not check(not world._npc_at(Vector2i(56,49)).is_empty(),"missing rival"):return
	for pt in [Vector2i(77,30),Vector2i(66,57),Vector2i(88,50)]:
		closed_gate(pt.x,pt.y,U)
	update_story("k_road_rival")
	reload_walk()
	if not check(world._npc_at(Vector2i(56,49)).is_empty(),"rival stayed"):return
	way(88,50,U,"zone_326",16,37)
	way(16,37,L,"zone_325",88,50)
	way(77,30,U,"zone_326",14,23)
	way(14,23,L,"zone_325",77,30)
	way(66,57,U,"zone_326",10,60)
	way(82,42,R,"zone_327",35,48)
	await process_frame
	overhead()
	if not seek(38,56):return
	await shot("spring")
	await treasury()
	reload_walk()
	way(16,63,D,"zone_328",33,83)
	if not seek(49,47,true):return
	await shot("rapids")
	ascend(49,47,41,true)
	collect("ks_tm2",53,35,"up",true)
	reload_walk()
	descend(49,41,47)
	if not seek(18,47,true):return
	way(32,14,U,"league",40,102)
	await shot("approach")
	way(40,102,D,"zone_328",32,14)
	if not seek(33,56,true):return
	way(33,83,D,"zone_327",16,63)
	way(35,48,U,"zone_326",82,42)
	way(10,60,L,"zone_325",66,57)
	way(43,70,D,"zone_324",77,62)
	way(57,23,U,"zone_325",31,60)
	way(31,60,D,"zone_324",57,23)
	way(30,81,D,"zone_323",37,83)
	way(57,131,D,"zone_322",10,55)
	if not seek(48,78,true):return
	way(48,78,D,"victory",32,38)
	way(32,74,D,"league_gate",13,7)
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
	game._flags().merge({"k_starter":656,"k_badge_8":true,"k_badge_4":true,"k_badge_5":true,"k_badge_6":true,"k_badge_7":true,"k_league_gate":true,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await trek()
	check(sky>20 and prize==1 and closed==3 and collected==3 and climbs==1 and refused==3 and saves==6,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS ASCENT ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," pickups=",collected," gates=",closed," overhead=",sky," stone=",prize," climbs=",climbs)
	quit(0 if issues.is_empty() else 1)
