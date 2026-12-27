extends "res://tools/test_unova_stations.gd"
## One continuous trip: test the blocked east mouth first, sail home to
## meet the scientist, then wake the blocker and take the ship gangway.
var passes:=0
var swims:=0
var awakened:=0


func blocked_mouth()->void:
	if not seek(29,10):return
	if not world.step(R):report("missing gate");return
	world.tick_walk(1.)
	if world.map_data.id!=current or game._dialogs.is_empty():report("passed crab");return
	game._close_all_dialogs()
	denied+=1

func try_shoals(equipped:bool)->void:
	if not equipped:
		era="b2"
		db.set_unova_era(era)
		game._flags().merge({"u1_started":true,"u1_ghetsis":true,
			"u2_started":true,"u2_starter":501,"u2_hm_3":true,"u2_surf":true,
			"u2_shadow":true,"u2_badge_8":true},true)
		load_walk("humilau",Vector2i(13,62))
	else:
		seek(0,13,true)
		arrival(L,"22",63,13,false)
		person(34,10,"u2_mchn")
		seek(34,11)
		act("up")
		if not game._flags().get("u2_mchn",false) or game._bag_count("阿克罗玛机器")!=1:
			report("machine not received");return
		resume()
		seek(63,13)
		arrival(R,"humilau",0,13,false)
		seek(13,62,true)
	if not issues.is_empty():return
	world.facing="down"
	world.toggle_surf()
	world.tick_walk(1.)
	arrival(D,"21",13,0,true)
	for slot in [[20,20],[18,30],[4,22],[13,7]]:
		var pos:=vec(slot)
		var guest:Dictionary=world._npc_at(pos)
		if not world.is_water(pos) or not guest.has("unova_trainer") or not guest.get("in_water_pose",false):
			report("swimmer "+str(pos));return
		swims+=1
	seek(14,10,true)
	seek(16,21,true)
	await photo("reef")
	seek(16,32,true)
	resume()
	seek(11,45,true)
	if world.surfing:report("still wet")
	read_at(15,49,"up")
	seek(14,49)
	await photo("west")
	leave(D,"seaside_cave",6,15)
	read_at(8,15,"up")
	if not equipped:
		hop(5,24,D)
		hop(5,31,D)
		hop(6,39,D)
		pass_at(6,55,D,240,14,7)
		leave(U,"seaside_cave",6,55)
	else:
		read_at(19,25,"left")
		await photo("causeway")
	read_at(12,41,"up")
	read_at(14,47,"left")
	seek(23,51,true)
	seek(25,32,true)
	resume()
	seek(17,14,true)
	pass_at(16,14,D,516,9,15)
	read_at(11,15,"up")
	seek(16,17)
	await photo("boulders")
	read_at(8,25,"down")
	resume()
	pass_at(9,15,U,"seaside_cave",16,14)
	read_at(24,11,"up")
	if not equipped:
		read_at(27,10,"right")
		blocked_mouth()
	else:
		person(28,10,"u2_crustle")
		blocked_mouth()
		seek(27,10)
		await photo("crab")
		act("right")
		if not issues.is_empty():return
		if not is_instance_valid(game.active_battle):report("no battle");return
		var enemy:Dictionary=game.active_battle.battle.cur_b()
		if int(enemy.get("species_id",0))!=558 or int(enemy.get("level",0))!=42:
			report("wrong blocker");return
		game.active_battle.finished.emit("fled")
		await process_frame
		game._close_all_dialogs()
		resume()
		if not game._flags().get("u2_crustle",false) or game._bag_count("阿克罗玛机器")!=0:
			report("machine not spent");return
		if not world._npc_at(Vector2i(28,10)).is_empty():report("still sealed");return
		awakened+=1
		pass_at(29,10,R,"21",24,49)
		read_at(26,50,"down")
		read_at(30,51,"down")
		seek(31,48)
		await photo("berth")
		pass_at(31,39,R,"frigate_seaside",13,6)
		leave(R,"21",31,39)
		seek(31,49)
		resume()
		pass_at(24,49,L,"seaside_cave",29,10)
	seek(22,15,true)
	seek(14,48,true)
	await preload("walk_photo.gd").save(self,"inlet")
	pass_at(6,15,U,"21",14,49)
	seek(13,0,true)
	arrival(U,"humilau",13,63,true)
	seek(13,62,true)
	resume()
	passes+=1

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
	await try_shoals(false)
	if issues.is_empty():await try_shoals(true)
	Save.clear_test_slot()
	if passes!=2 or swims!=8 or awakened!=1 or denied!=2 or drops!=3:report("incomplete")
	print("UNOVA SHOALS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" visits=",passes," swimmers=",swims," seals=",denied," jumps=",drops," cleared=",awakened," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
