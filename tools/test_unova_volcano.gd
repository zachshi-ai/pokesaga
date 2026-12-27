extends "res://tools/test_unova_stations.gd"
## From the airstrip, walk every paired vent and come back through the
## other survey. No reload at an invented point in either gallery.
var passes:=0

func barrier(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	if not world.step(d):report("cannot test barrier");return
	world.tick_walk(1.)
	if world.map_data.id!=current or game._dialogs.is_empty():report("leaked through "+current);return
	game._close_all_dialogs()
	denied+=1

func escort(heal:bool)->void:
	if not issues.is_empty():return
	var pal=world.get_node_or_null("ReversalHiker")
	if not heal:
		if is_instance_valid(pal):report("companion reappeared")
		return
	if not is_instance_valid(pal):report("missing companion");return
	var delta:Vector2i=pal.tile-world.player_pos
	var dirs:={U:"up",R:"right",D:"down",L:"left"}
	if not dirs.has(delta):report("companion gap");return
	if world.is_blocked(pal.tile) or not world.can_step(delta):
		report("companion blocks path");return
	game.save_data.party[0].hp=1
	act(dirs[delta])
	if game.save_data.party[0].hp<=1:report("missed heal");return
	healed+=1

func traverse(hot:bool)->void:
	var shift:=6 if hot else 0
	var top:=18 if hot else 14
	var back:=24 if hot else 27
	var side:=14 if hot else 11
	var east:=14 if hot else 11
	var name:="red" if hot else "blue"
	if not hot:
		era="b2"
		db.set_unova_era(era)
		game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,
			"u2_starter":501,"u2_badge_6":true,"u2_flight":true},true)
		load_walk("lentimas",Vector2i(31,18))
		arrival(R,"reverse",0,18,false)
		read_at(12,20,"up")
		read_at(16,8,"up")
		barrier(18,7,U)
		seek(16,8)
		await photo("twin")
	pass_at(top,7,U,531+shift,25,26)
	read_at(22,7,"left")
	seek(16,15)
	pass_at(28,4,R,533+shift,5,9)
	if not hot:
		person(8,9,"u2_reverse")
		seek(8,10)
		await photo("meet")
		barrier(90,9,R)
		action_from(8,10)
		game._close_all_dialogs()
		if not game._flags().get("u2_reverse",false):report("no escort");return
	seek(13,9)
	escort(not hot)
	read_at(14,8,"up")
	seek(31 if hot else 28,12 if hot else 19)
	await photo(name+"-bank")
	resume()
	escort(not hot)
	seek(54,10)
	read_at(77,10,"down")
	if hot:
		pass_at(61,29,R,538,22,25)
		read_at(22,20,"left")
		seek(27,21)
		seek(6,8)
		read_at(11,6,"up")
		await photo(name+"-samples")
		pass_at(22,25,L,539,61,29)
	else:
		pass_at(78,45,D,532,27,7)
		read_at(24,12,"down")
		seek(13,8)
		read_at(13,6,"up")
		await photo(name+"-samples")
		pass_at(27,7,U,533,78,45)
	seek(78 if not hot else 79,36)
	seek(61,35)
	seek(60,47)
	read_at(41,50,"right")
	pass_at(40,50,U,534+shift,10,24)
	read_at(9,18,"left")
	seek(10,14)
	await photo(name+"-vent")
	resume()
	escort(not hot)
	pass_at(10,24,D,533+shift,40,50)
	pass_at(8,56,D,535+shift,8,3)
	read_at(7,6,"left")
	pass_at(12,7,R,"reverse",34,side)
	seek(39,13)
	await photo(name+"-house")
	pass_at(34,side,L,535+shift,12,7)
	pass_at(8,14,D,"reverse",back,19)
	read_at(29,21,"up")
	pass_at(back,19,U,535+shift,8,14)
	pass_at(8,3,U,533+shift,8,56)
	seek(8,21)
	pass_at(90,9,R,536+shift,22,4)
	read_at(23,13,"right")
	seek(25,19)
	escort(not hot)
	await photo(name+"-out")
	pass_at(26,25,R,"undella",6,east)
	seek(8,13)
	await photo(name+"-return")
	resume()
	escort(false)
	pass_at(6,east,L,536+shift,26,25)
	seek(25,19)
	escort(false)
	pass_at(22,4,L,533+shift,90,9)
	pass_at(5,9,L,531+shift,28,4)
	pass_at(25,26,D,"reverse",top,7)
	escort(false)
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
	await traverse(false)
	if issues.is_empty():await traverse(true)
	Save.clear_test_slot()
	if passes!=2 or denied!=2 or healed!=4:report("incomplete")
	print("UNOVA VOLCANO ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" visits=",passes," locked=",denied," heals=",healed," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
