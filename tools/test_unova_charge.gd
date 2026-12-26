extends "res://tools/test_unova_stations.gd"
## Five stair pairs including one ledge-only balcony, both surface
## approaches and a direction-sensitive web. Battle is covered by the
## separate journey, here the flag isolates the change in the field.
var screens:=0
var circuits:=0

func fabric()->float:
	for node in world._tile_nodes:
		var seam=node.get_node_or_null("ChargedSeam")
		if seam:return seam.thread
	report("missing seam")
	return -1.

func halt_at(x:int,y:int)->void:
	if not seek(x,y):return
	if not world.step(U):report("could not approach");return
	world.tick_walk(1.)
	if current!=world.map_data.id or game._dialogs.is_empty():report("open early");return
	game._close_all_dialogs()
	screens+=1

func cross_cave(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_badge_5":true,"u1_bianca_fly":true,
		"u1_ghetsis":late,"u2_started":late,"u2_starter":501 if late else 0,"u2_badge_5":late,"u2_frigate_port":late},true)
	load_walk("6",Vector2i(7,0))
	arrival(U,"chargestone",7,31,false)
	read_at(9,25,"up")
	if not late:
		person(10,21,"u1_web")
		if fabric()!=1.:report("no silk");return
		seek(10,22)
		await photo("web")
		halt_at(11,20)
		action_from(10,22)
		game._close_all_dialogs()
		if not game._flags().get("u1_web",false):report("no leader");return
		for tick in 24:await process_frame
		if fabric()!=0.:report("did not clear");return
		resume()
	if fabric()!=0.:report("repeat closure");return
	seek(11,24)
	await photo("entrance")
	pass_at(11,20,U,195,7,59)
	read_at(8,54,"right")
	if not late:
		person(8,45,"u1_cave_n_guest1")
		person(10,45,"u1_cave_n_guest2")
		read_at(8,46,"up")
		seek(9,46)
		await photo("survey")
	seek(17,41)
	seek(37,38)
	await photo("edge")
	seek(48,41)
	await photo("deck")
	seek(59,39)
	seek(68,47)
	read_at(68,47,"up")
	pass_at(67,50,L,196,60,50)
	read_at(59,49,"up")
	seek(42,52)
	await photo("camp")
	seek(31,44)
	pass_at(24,42,L,195,21,42)
	seek(25,54)
	await photo("alcove")
	pass_at(21,42,R,196,24,42)
	seek(42,37)
	resume()
	seek(36,21)
	read_at(43,7,"up")
	pass_at(42,8,L,197,8,7)
	read_at(8,6,"up")
	seek(8,35)
	seek(16,48)
	await photo("deep")
	seek(24,5)
	resume()
	pass_at(8,7,R,196,42,8)
	pass_at(52,5,R,195,56,5)
	seek(72,8)
	if not late:
		person(73,9,"u1_cave_n")
		await photo("city")
		halt_at(75,6)
		progress("u1_cave_n")
	read_at(73,8,"up")
	pass_at(75,6,U,"mistralton",39,54)
	resume()
	pass_at(39,54,D,195,75,6)
	pass_at(56,5,L,196,52,5)
	pass_at(24,42,L,195,21,42)
	if not seek(19,41):return
	if not world.step(L):report("west shortcut");return
	for i in 5:world.tick_walk(1.)
	if world.player_pos!=Vector2i(17,41):report("ledge landing "+str(world.player_pos));return
	pass_at(7,59,D,"chargestone",11,20)
	if seek(17,31):arrival(D,"6",17,0,false)
	circuits+=1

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
	await cross_cave(false)
	if issues.is_empty():await cross_cave(true)
	Save.clear_test_slot()
	if circuits!=2 or screens!=2 or signs!=15:report("incomplete")
	print("UNOVA CHARGE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" detours=",circuits," closed=",screens," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
