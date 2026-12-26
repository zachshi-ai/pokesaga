extends "res://tools/test_unova_districts.gd"
## From the office district visit all five piers, loop through both pairs
## of streets and the fountain, and try the secondary entrances as well.
## One spawn per era. No loading a new scene in place of a real crossing.

func through(x:int,y:int,d:Vector2i,zone:int,tx:int,ty:int)->void:
	seek(x,y)
	leave(d,"castelia" if zone==0 else era+"_zone_"+str(zone),tx,ty)

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_memory":false,
		"u1_skull_back":true,"u2_ferry":late,"u2_started":late,"u2_champion":late,"us_b2_alder":false},true)
	db.set_unova_era(era)
	world.taken=game._flags()
	current="unova_castelia"
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(20,32))
	world.finish_walk()
	world.running=true
	through(17,37,Vector2i.LEFT,36,31,7)
	seek(20,21)
	through(31,7,Vector2i.UP,0,17,37)
	through(18,61,Vector2i.LEFT,37,14,4)
	seek(15,22)
	through(15,4,Vector2i.UP,0,28,70)
	through(45,79,Vector2i.DOWN,38,11,2)
	if not late:
		seek(15,12)
		if world._npc_at(Vector2i(14,12)).get("local_id","")!="u1_port":report("missing Bianca")
	seek(15,22)
	if not late:
		game._flags().u1_port=true
		world.refresh_story_actors(game._flags())
		for xy in [Vector2i(14,12),Vector2i(13,12),Vector2i(13,11)]:
			if not world._npc_at(xy).is_empty():report("meeting did not end")
		seek(14,12)
	through(16,2,Vector2i.UP,0,53,77)
	through(73,66,Vector2i.RIGHT,39,10,4)
	seek(17,16)
	through(16,4,Vector2i.UP,0,77,60)
	through(77,33,Vector2i.RIGHT,40,2,12)
	seek(11,18)
	if late:seek(19,17)
	through(2,9,Vector2i.LEFT,0,75,29)
	through(69,56,Vector2i.LEFT,34,9,62)
	through(9,17,Vector2i.UP,30,41,29)
	through(18,1,Vector2i.UP,32,12,62)
	seek(13,17)
	through(12,62,Vector2i.DOWN,30,18,1)
	through(9,31,Vector2i.DOWN,31,9,17)
	seek(24,48)
	through(9,62,Vector2i.DOWN,0,31,37)
	through(28,57,Vector2i.RIGHT,35,16,62)
	through(15,30,Vector2i.UP,30,16,34)
	through(29,33,Vector2i.DOWN,33,12,17)
	through(12,62,Vector2i.DOWN,0,51,71)
	through(47,69,Vector2i.UP,33,16,62)
	through(12,17,Vector2i.UP,30,29,33)
	through(16,34,Vector2i.DOWN,35,15,30)
	through(13,62,Vector2i.DOWN,0,29,61)
	through(30,38,Vector2i.RIGHT,31,9,62)
	through(9,17,Vector2i.UP,30,9,31)
	through(41,29,Vector2i.DOWN,34,9,17)
	through(15,62,Vector2i.DOWN,0,66,57)
	seek(20,32)

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	world=game.world
	tour("bw")
	if issues.is_empty():tour("b2")
	Save.clear_test_slot()
	if transitions!=56:report("incomplete circuit")
	print("UNOVA HARBOUR ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps," warps=",transitions)
	quit(0 if issues.is_empty() else 1)
