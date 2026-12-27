extends "res://tools/test_unova_districts.gd"
## Check each direction on the market frontage, use the counters from the
## public side, collect the separated west-wing item and check persistence.
var collections:=0
var talks:=0
var wayfinders:=0

func direction_at(x:int,y:int,face:String,fragment:String)->void:
	if not seek(x,y):return
	world.facing=face
	world.step_interact()
	if not str(world.last_obj.get("text","")).contains(fragment):report("missing directions "+fragment)
	else:wayfinders+=1

func purchase(what:String,second:bool)->void:
	seek(2,15)
	if not issues.is_empty():return
	var pickup:Dictionary=world.object_at(Vector2i(2,16))
	if second:
		if not pickup.is_empty() or game._bag_count(what)!=1:report("repeat item "+what)
		return
	if pickup.is_empty() or game._bag_count(what)!=0:
		report("no new item "+what)
		return
	world.facing="down"
	game._on_action()
	game._close_all_dialogs()
	if not game._flags().get(pickup.flag,false) or game._bag_count(what)!=1:report("not collected "+what)
	if not Save.load_game().get("flags",{}).get(pickup.flag,false):report("pickup not persisted")
	collections+=1

func counter(x:int,y:int,face:String,expected:String,store:bool)->void:
	seek(x,y)
	if not issues.is_empty():return
	world.facing=face
	world.step_interact()
	if world.last_event!="talk:"+expected or world.last_npc.get("shop",false)!=store:
		report("counter "+expected+" got "+world.last_event)
	elif store and world.last_npc.get("facing","")!=("up" if face=="down" else "right"):
		report("shopkeeper turns away")
	else:talks+=1

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	var door:=33 if late else 32
	game._flags().merge({"u1_started":true,"u1_bridge":true,"u1_ghetsis":late,"u1_memory":false,
		"u2_started":late,"u2_charles":late,"u2_badge_5":false,"u2_champion":false},true)
	db.set_unova_era(era)
	world.taken=game._flags()
	current="unova_driftveil"
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(85,47))
	world.finish_walk()
	world.running=true
	var hall:=era+"_zone_105"
	seek(22,37)
	await field_view(era+"-west")
	seek(28 if late else 27,30)
	await field_view(era+"-crossing")
	seek(14,42)
	leave(Vector2i.UP,hall,8,17)
	counter(13,10,"down","店员",true)
	counter(7,9,"left","店员",true)
	counter(7,5,"left","花摊摊主",false)
	direction_at(7,8,"left","薰香")
	direction_at(11,7,"right","草药")
	seek(8,1)
	leave(Vector2i.UP,"driftveil",14,door-1)
	seek(14,door-1)
	leave(Vector2i.DOWN,hall,8,1)
	seek(17,8)
	leave(Vector2i.RIGHT,"driftveil",19,37)
	seek(19,37)
	leave(Vector2i.LEFT,hall,17,8)
	seek(8,17)
	leave(Vector2i.DOWN,"driftveil",14,42)
	var item:String=load("res://core/unova_field.gd").machine_name(game,63,false) if late else "大珍珠"
	for second in [false,true]:
		seek(9,37)
		leave(Vector2i.RIGHT,hall,1,8)
		direction_at(2,9,"right","西门")
		if world.step(Vector2i.RIGHT):report("through delivery wall")
		purchase(item,second)
		seek(1,8)
		leave(Vector2i.LEFT,"driftveil",9,37)
	if not late or not issues.is_empty():return
	seek(16,58)
	leave(Vector2i.DOWN,"b2_zone_106",3,2)
	seek(3,13)
	if not issues.is_empty():return
	if not world.step(Vector2i.DOWN):report("no tournament gate")
	world.tick_walk(1.)
	if world.map_data.id!=current:report("tournament allowed too soon")
	else:denied+=1
	game._close_all_dialogs()
	seek(3,13)
	game._flags().u2_badge_5=true
	leave(Vector2i.DOWN,"pwt",16,9)
	seek(16,9)
	leave(Vector2i.UP,"b2_zone_106",3,13)
	seek(3,2)
	leave(Vector2i.UP,"driftveil",16,58)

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
	await tour("bw")
	if issues.is_empty():await tour("b2")
	Save.clear_test_slot()
	if transitions!=24 or talks!=6 or collections!=2 or denied!=1 or wayfinders!=8:report("incomplete circuit")
	print("UNOVA MARKET ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps,
		" warps=",transitions," counters=",talks," pickups=",collections," gate=",denied," signs=",wayfinders)
	quit(0 if issues.is_empty() else 1)
