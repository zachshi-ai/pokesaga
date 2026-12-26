extends "res://tools/test_unova_stations.gd"
## Test Cut as a physical gate, the shared route to the east, and a
## one-room rock shortcut starting at the far end of the basement.
var foundries:=0
var bridges:=0

func cabinet(x:int,y:int)->void:
	if not seek(x,y+1):return
	var prop:Dictionary=world.object_at(Vector2i(x,y))
	if prop.get("kind","")!="unova_hidden":report("no drawer");return
	act("up")
	if not game._flags().get(prop.flag,false):report("hidden item");return
	gathered+=1

func reopen()->void:
	if not seek(20,36):return
	for y in [35,34]:
		if world.object_at(Vector2i(20,y)).get("kind")!="boulder":report("missing boulder");return
		act("up")
		if not world.step(U):report("stone jam");return
		world.tick_walk(1.)
		steps+=1
		resume()
	for x in [20,21]:
		for y in [32,33]:
			if not world.hole_filled(Vector2i(x,y)):report("unfilled socket");return
	seek(20,30)
	bridges+=1

func salvage(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_school":true,"u1_dex":true,
		"u1_ghetsis":late,"u2_started":late,"u2_starter":501 if late else 0,"u2_champion":late,
		"u2_hm_1":late,"u2_hm_4":late},true)
	load_walk("striaton",Vector2i(68,4))
	pass_at(68,4,R,"dreamyard",9,26)
	read_at(17,26,"up")
	seek(22,26)
	await photo("tree")
	if not late:
		person(32,27,"u1_monkey")
		if world.can_step(R):report("cut early");return
		act("right")
		if world.can_step(R) or game._flags().get("u1_dreamyard_cut",false):report("visitor bypass");return
		seek(32,28)
		await photo("monkey")
		progress("u1_monkey")
		progress("u1_cut")
		progress("u1_hm_1")
	cut_from(23,27,U)
	if not late:
		person(27,12,"u1_dream_mist")
		person(25,11,"u1_dream_mist_guest1")
		person(29,12,"u1_dream_mist_guest2")
		person(26,10,"u1_dreamyard_cut_26_10")
	seek(27,21)
	take_loot(22,17)
	take_loot(17,10)
	seek(27,13)
	await photo("court")
	resume()
	if not late:
		progress("u1_dream_mist")
		for pt in [Vector2i(27,12),Vector2i(26,10),Vector2i(25,11),Vector2i(29,12)]:
			if not world._npc_at(pt).is_empty():report("actors remained at "+str(pt))
		progress("u1_hm_4")
		progress("u1_ghetsis")
		progress("us_bw_look")
	seek(23,27)
	read_at(35,24,"left")
	read_at(37,25,"right")
	seek(36,22)
	await photo("tanks")
	take_loot(35,18)
	if not late:
		take_loot(38,21)
		take_loot(41,16)
		take_loot(45,12)
	else:
		take_loot(41,9)
		present(47,12,"b2_enc_381")
	seek(56,10)
	read_at(55,11,"right")
	seek(52,10)
	await photo("blue")
	pass_at(52,10,D,153,25,3)
	read_at(21,9,"right")
	seek(12,10)
	seek(12,18)
	await photo("room")
	if not late:
		present(13,21,"bw_sage_gorm")
		cabinet(8,12)
		cabinet(8,23)
		cabinet(24,8)
	else:take_loot(24,10)
	take_loot(3,26)
	read_at(23,26,"left")
	pass_at(25,27,R,"dreamyard",53,46)
	seek(43,49)
	await photo("yard")
	take_loot(35 if late else 39,44 if late else 42)
	if not late:take_loot(19,45)
	take_loot(13,43)
	pass_at(20,37,D,153,4,20)
	read_at(6,19,"right")
	take_loot(4,2)
	if late:take_loot(12,3)
	seek(6,6)
	await photo("west")
	resume()
	pass_at(4,20,L,"dreamyard",20,37)
	read_at(21,36,"right")
	seek(20,36)
	await photo("ramp")
	reopen()
	pass_at(9,26,L,"striaton",68,4)
	resume()
	foundries+=1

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
	await salvage(false)
	if issues.is_empty():await salvage(true)
	Save.clear_test_slot()
	if foundries!=2 or bridges!=2 or trees!=2 or gathered!=24:report("incomplete")
	print("UNOVA FACTORY ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" tours=",foundries," bridges=",bridges," trees=",trees," loot=",gathered," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
