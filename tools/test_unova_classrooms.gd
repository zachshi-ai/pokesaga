extends "res://tools/test_unova_stations.gd"
## Arrive at the counter through its real door. Each converted warehouse
## also has a separate shutter leading to the steps behind the building.
var addresses_checked:=0
var registers:=0
var campuses:=0
var parcels:=0
var descents:=0
var classmates:=0

func first_visit()->void:
	era="bw"
	db.set_unova_era(era)
	game._flags().u1_started=true
	load_walk("bw_home_2f",Vector2i(5,6))
	person(4,5,"u1_first_battle")
	person(5,5,"juniper_parcel")
	person(6,5,"u1_first_battle_guest1")
	await photo("gift")
	action_from(5,6)
	game._close_all_dialogs()
	press("藤藤蛇","选择合众的初始伙伴")
	game._close_all_dialogs()
	if not issues.is_empty():return
	for i in 20:
		if is_instance_valid(game.active_battle):break
		await process_frame
	if int(game._flags().get("u1_starter",0))!=495 or not is_instance_valid(game.active_battle):
		report("gift battle");return
	# The opening exhibition is allowed to end in defeat.
	game.active_battle.finished.emit("lost")
	for i in 12:
		game._close_all_dialogs()
		await process_frame
	if not game._flags().get("u1_first_battle",false) or world._npc_at(Vector2i(5,5)).get("local_id","")=="juniper_parcel":
		report("package did not clear");return
	person(6,5,"u1_cheren_home")
	resume()
	seek(5,5)
	parcels+=1

func apartment_visits()->void:
	load_walk("aspertia",Vector2i(11,47))
	for r in [[11,47,429],[6,58,431],[27,20,433]]:
		pass_at(r[0],r[1],U,r[2],5,10)
		pass_at(6,1,R,r[2]+1,10,2)
		if not issues.is_empty():return
		resume()
		leave(L,zone(r[2]),6,1)
		pass_at(6,10,D,"aspertia",r[0],r[1])
		addresses_checked+=1
	person(9,36,"u2_returns")
	person(5,36,"u2_returns_guest1")
	person(11,36,"u2_returns_guest2")
	seek(7,37)
	resume()
	game._refresh_hud()
	await photo("greeting")
	pass_at(7,35,U,436,8,24)
	read_at(2,17,"up")
	seek(9,12)
	await photo("school")
	pass_at(9,2,U,"b2_gym_aspertia",13,23)
	resume()
	leave(D,zone(436),9,2)
	pass_at(8,24,D,"aspertia",7,35)
	action_from(9,37)
	game._close_all_dialogs()
	if not game._flags().get("u2_returns",false):report("did not receive TM27");return
	if world.npcs.any(func(n):return n.get("role","").begins_with("u2_returns")):report("stale greeting")
	resume()
	campuses+=1
	if not seek(18,60):return
	world.facing="right"
	if game._party_can_move("SURF"):report("cross-era surf");return
	game._on_action()
	game._close_all_dialogs()
	if world.surfing:report("surf before lesson");return
	game._flags().merge({"u2_hm_3":true,"u2_surf":true,"u2_badge_6":true},true)
	if not game._party_can_move("SURF"):report("license ignored");return
	game._on_action()
	if game._has_rod():press("冲浪","这里是水面")
	press("好","要冲浪吗")
	world.tick_walk(1.)
	if not seek(24,61,true):return
	if not world.surfing:report("walked on lake");return
	resume()
	await photo("lake")
	take_loot(29,61)
	if world.surfing:report("still surfing on bank");return
	resume()
	if world.object_at(world.player_pos).has("unova_item"):report("TM53 reappeared")
	seek(15,58,true)
	game._flags().merge({"u2_home":true,"u2_first_battle":true},true)
	for tread in [4,5,6]:
		if not seek(6,10):return
		leave(U,"aspertia_lookout",5,8)
		if not issues.is_empty():return
		if tread==4:
			resume()
			await photo("lookout")
		for rev in [0,1]:
			var landing:Vector2i=world.resume_footing(Vector2i(tread,10),false,rev)
			if landing.y!=9 or not world.warp_at(landing).is_empty() or world.is_blocked(landing):
				report("old balcony save on stair "+str([rev,tread,landing]));return
			world.warp_to(landing)
			world.finish_walk()
			if world.resume_footing(landing,false,1)!=landing:
				report("double move at lookout");return
		pass_at(tread,10,D,"aspertia",tread,11)
		if not issues.is_empty():return
		descents+=1
	pass_at(6,10,U,"aspertia_lookout",5,8)
	pass_at(5,9,R,"aspertia",5,10)
	resume()

func warehouses()->void:
	load_walk("nacrene",Vector2i(49,10))
	for v in [[49,10,22],[40,22,23],[18,22,24]]:
		if not issues.is_empty():return
		pass_at(v[0],v[1],U,v[2],5,9)
		if v[2]==24:
			action_from(4,5)
			var panel=game.menu_layer.get_child(-1)
			if not panel or not "goods" in panel or panel.goods.is_empty():
				report("closed shop");return
			panel.closed.emit()
			panel.queue_free()
			registers+=1
			await photo("checkout")
		pass_at(10,3,R,"nacrene",v[0]+3,v[1]-3)
		resume()
		leave(U,zone(v[2]),10,3)
		pass_at(6,9,D,"nacrene",v[0],v[1])
		addresses_checked+=1
	seek(18,23)
	await photo("warehouse")

func striaton_lesson(late:bool)->void:
	game._flags().merge({"u1_dex":true,"u1_bianca_2":true,"u1_school":late,"u1_badge_1":late,"u1_ghetsis":late},true)
	load_walk("striaton",Vector2i(38,11))
	leave(U,"striaton_school",7,14)
	if not issues.is_empty():return
	await photo("lesson-door")
	var students:={}
	for npc in world.npcs:
		var gfx:=int(npc.get("unova_gfx",-1))
		if gfx not in [11,12,14,30,44]:continue
		var p:=vec(npc.at)
		for d in [D,L,R,U]:
			if world.is_blocked(p+d) or not world.warp_at(p+d).is_empty():continue
			read_at(p.x+d.x,p.y+d.y,DIR[-d])
			students[gfx]=true
			classmates+=1
			break
	if students.size()!=5:report("class missing "+str(students));return
	read_at(3,3,"up")
	if not late:
		var who:Dictionary=world._npc_at(Vector2i(9,2))
		if who.get("unova_actor","")!="黑连":report("missing classmate "+str(world.npcs).left(210));return
		seek(9,3)
		await photo("lesson-rival")
		game._flags().u1_school=true
		world.refresh_story_actors(game._flags())
	if world.npcs.any(func(n):return n.get("unova_actor","")=="黑连"):report("rival remained");return
	pass_at(8,14,D,"striaton",38,11)
	game._flags().merge({"u1_school":true,"u1_badge_1":true,"u1_ghetsis":true},true)


func classrooms(late:bool)->void:
	if not late:await first_visit()
	if not issues.is_empty():return
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_starter":495,
		"u1_badge_1":true,"u1_dream_mist":true,"u1_badge_2":true,"u2_started":late,"u2_pwt":late,
		"u2_school":late,"u2_maps":late,"u2_badge_1":late,"u2_starter":501,"u2_champion":late,"u2_undella":late},true)
	await striaton_lesson(late)
	if not issues.is_empty():return
	load_walk("3",Vector2i(68,12))
	leave(U,zone(322),5,10)
	read_at(3,3,"up")
	if world.npcs.any(func(n):return n.get("unova_side","")==era+"_daycare"):report("wrong house")
	pass_at(5,10,D,"3",68,12)
	seek(73,14)
	await photo("route")
	pass_at(77,12,U,323,6,12)
	if not present(6,6,era+"_daycare"):return
	action_from(6,8)
	press("离开","3号道路")
	resume()
	await photo("parents")
	registers+=1
	pass_at(6,12,D,"3",77,12)
	await warehouses()
	if late and issues.is_empty():await apartment_visits()

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	await classrooms(false)
	if issues.is_empty():await classrooms(true)
	Save.clear_test_slot()
	if classmates!=10 or descents!=3 or addresses_checked!=9 or registers!=4 or campuses!=1 or parcels!=1 or gathered!=1:report("incomplete")
	print("UNOVA CLASSROOMS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" houses=",addresses_checked," registers=",registers," classmates=",classmates," schools=",campuses," descents=",descents," parcels=",parcels," machines=",gathered," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
