extends "res://tools/test_sinnoh_mines.gd"
const House=preload("res://core/platinum_chateau.gd")
const HALL="old_chateau"
const WING="old_chateau_corridor"
var clues:=0
var traces:=0
var profiles:=0

func inspect(x:int,y:int,dir:Vector2i)->void:
	if not seek(x,y):return
	world.facing=DIR[dir]
	game._on_action()
	if game._dialogs.is_empty() or is_instance_valid(game.active_battle):report("no quiet response at "+str(Vector2i(x,y)+dir))
	game._close_all_dialogs()
	clues+=1

func scenery():
	for n in world.find_children("OldHouse","Node2D",true,false):
		if not n.get_parent().is_queued_for_deletion():return n
	return null

func glimmer(visible:bool)->void:
	if not issues.is_empty():return
	var wing=scenery()
	if not wing or not wing.reflection or wing.reflection.visible!=visible:report("pickup in adjacent room")
	profiles+=1

func phantom(x:int,y:int)->void:
	if not seek(x,y):return
	var wing=scenery()
	if not wing or not is_instance_valid(wing.echo):
		report("missing apparition")
		return
	var before:Vector2=wing.echo.position
	wing._process(0.5)
	wing._process(0.9)
	if not is_instance_valid(wing.echo) or wing.echo.position.distance_to(before)<9.0:report("frozen figure")
	wing._process(3.5)
	if is_instance_valid(wing.echo):report("figure did not leave")
	world._rebuild()
	if is_instance_valid(scenery().echo):report("rebuild recalled apparition")
	traces+=1

func television()->void:
	House.clock=func():return 19
	inspect(11,4,U)
	if not seek(12,4):return
	House.clock=func():return 20
	world.facing="up"
	game._on_action()
	var ui=game.menu_layer.get_child(-1)
	for b in ui.find_children("*","Button",true,false):
		if b.text.contains("拍一下"):
			b.pressed.emit()
			break
	var battle=game.active_battle
	if not is_instance_valid(battle) or battle.battle.cur_b().species_id!=479 or battle.battle.cur_b().level!=20:
		report("TV encounter absent")
		return
	for i in 800:
		if not is_instance_valid(game.active_battle):break
		if battle.state=="menu":battle._on_command_kind("flee")
		else:battle._process(1.0)
	game._close_all_dialogs()
	inspect(11,4,U)
	if not game._flags().has("s_rotom_day"):report("repeat encounter")

func room(x:int,door:int,kind:String)->void:
	leave(x,2,U,"old_chateau_back_"+kind+"_room",door,7)
	if not issues.is_empty():return
	match kind:
		"middle_west":
			glimmer(not game._flags().get("s_pick_VisibleItems_OldChateauBackWestRoom_DreadPlate",false))
			if not game._flags().has("s_rotom_day"):television()
		"west":take(3,5,U,"DREAD_PLATE")
		"middle":
			seek(9,4)
			seek(15,4)
		"middle_east":
			var seen:bool=not game._flags().get("s_pick_VisibleItems_OldChateauBackEastRoom_TM90",false)
			glimmer(seen)
			if seen:phantom(13,6)
			elif scenery().echo:report("spirit on quiet visit")
			for col in [12,14]:
				seek(col,4)
				scenery()._process(0.1)
				if scenery().gaze!=col-13:report("portrait directions")
		"east":take(10,5,U,"TM90")
	leave(door,7,D,WING,x,2)

func tour()->void:
	load_start("forest",74,16)
	crossing(U,HALL,9,15)
	inspect(7,7,U)
	leave(9,5,U,"old_chateau_dining_area",19,11)
	phantom(19,9)
	take(5,4,U,"RARE_CANDY")
	take(2,10,D,"HONEY",true)
	take(36,6,R,"BIG_PEARL")
	leave(19,11,D,HALL,9,5)
	leave(1,6,L,"old_chateau_side_rooms",7,5)
	take(4,5,D,"OLD_GATEAU")
	leave(7,5,R,HALL,1,6)
	seek(9,4)
	if not issues.is_empty():return
	if world.can_step(D):report("walked through upper railing")
	leave(17,6,R,"old_chateau_side_rooms",24,5)
	inspect(29,8,R)
	leave(24,5,L,HALL,17,6)
	leave(9,2,U,WING,19,5)
	room(11,11,"middle_west")
	room(4,4,"west")
	room(11,11,"middle_west")
	room(19,12,"middle")
	room(27,13,"middle_east")
	room(34,10,"east")
	House.sighting=func():return false
	room(27,13,"middle_east")
	leave(19,5,D,HALL,9,2)
	leave(9,15,D,"forest",74,16)

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,69,[52])])
	game._flags().s_mars_wind=true
	game._flags().s_forest_exit=true
	House.sighting=func():return true
	tour()
	House.sighting=Callable()
	House.clock=Callable()
	if traces!=2 or profiles!=4 or finds!=6 or clues!=4 or transitions!=24:report("unfinished")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("OLD HOUSE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," apparitions=",traces," sights=",profiles,
		" clues=",clues," items=",finds," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
