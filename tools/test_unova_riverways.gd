extends "res://tools/test_unova_tides.gd"
## Try a side exit in every arch on BOTH levels, reach both river islands
## by Surf, visit all the homes, lunch counter and the later basement.
var visited:=0
var levels:=0

func layer(x:int,low:bool,river:bool)->void:
	if not seek(x,31,river):return
	if world.below_deck()!=low or world.surfing!=river:report("wrong layer at "+str(x))
	resume()
	if world.below_deck()!=low or world.surfing!=river:report("layer reset at "+str(x))
	else:levels+=1

func shallow(x:int,sea:bool)->void:
	if not seek(x,27,sea):return
	for i in range(8):
		if not world.step(Vector2i.DOWN):
			report("closed mouth "+str(world.player_pos))
			return
		world.tick_walk(1.)
		if world.can_step(Vector2i.LEFT) or world.step(Vector2i.LEFT):
			report("jumped onto bridge from "+str(world.player_pos))
			return
		denied+=1
		steps+=1
		if i==3:layer(x,true,sea)
	seek(x,37,sea)

func find_pickup(x:int,y:int)->void:
	if not seek(x,y,true):return
	var obj:Dictionary=world.object_at(world.player_pos)
	if not obj.has("unova_item"):report("no pickup at "+str(world.player_pos));return
	act("up")
	if not game._flags().get(obj.flag,false):report("lost item "+str(obj.flag))
	else:collected+=1

func visit_homes()->void:
	for pair in [[17,256],[24,257],[31,259],[72,258],[79,260],[86,261]]:
		if not seek(pair[0],27):return
		leave(Vector2i.UP,zone(pair[1]),5,8)
		seek(5,7)
		seek(5,8)
		leave(Vector2i.DOWN,"village",pair[0],27)
		visited+=1
	seek(96,31)
	leave(Vector2i.RIGHT,zone(369),2,4)
	seek(2,5)
	leave(Vector2i.LEFT,"village",96,31)

func crossing_test()->void:
	if not issues.is_empty():return
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_memory":false,
		"u2_started":late,"u2_undella":late,"u2_flight":late,"u1_hm_3":true,"u2_hm_3":late},true)
	db.set_unova_era(era)
	load_walk(zone(366),Vector2i(14,5))
	leave(Vector2i.RIGHT,"village",7,31)
	await preload("walk_photo.gd").save(self,era+"-west")
	visit_homes()
	for x in [66,55,41,37]:
		layer(x,false,false)
		seek(x,28)
		await preload("walk_photo.gd").save(self,era+"-upper-"+str(x))
		if not issues.is_empty():return
		if world.can_step(Vector2i.UP):report("jumped off bridge")
		else:denied+=1
		seek(x,35)
		if world.can_step(Vector2i.DOWN):report("jumped off bridge")
		else:denied+=1
	seek(10,31)
	seek(10,14)
	seek(37,24)
	await preload("walk_photo.gd").save(self,era+"-lower")
	shallow(37,false)
	if late:
		seek(35,39)
		leave(Vector2i.LEFT,zone(605),15,9)
		seek(10,9)
		seek(15,9)
		leave(Vector2i.RIGHT,"village",35,39)
	seek(10,39)
	seek(10,13)
	seek(37,23)
	find_pickup(44,12)
	shallow(41,true)
	if late:find_pickup(47,44)
	else:find_pickup(48,43)
	seek(55,24,true)
	shallow(55,true)
	seek(67,43,true)
	seek(66,16)
	shallow(66,false)
	if not late:
		seek(81,47)
		leave(Vector2i.UP,zone(262),4,4)
		leave(Vector2i.DOWN,"village",81,47)
	seek(96,31)
	seek(7,31)
	leave(Vector2i.LEFT,zone(366),14,4)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57])]
	world=game.world
	for version in ["bw","b2"]:
		era=version
		await crossing_test()
	Save.clear_test_slot()
	if visited!=12 or denied!=80 or levels!=16 or collected!=4 or restores!=16:report("incomplete crossing")
	print("UNOVA RIVERWAYS ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps,
		" transfers=",transitions," houses=",visited," items=",collected," ledges=",denied,
		" levels=",levels," saves=",restores)
	quit(0 if issues.is_empty() else 1)
