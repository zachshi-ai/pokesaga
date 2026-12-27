extends "res://tools/test_unova_soundings.gd"
## Crossing the full length, including a save in the middle, unlocks return travel.
const Tube = preload("res://core/unova_tunnel.gd")
var rides:=0

func desk(south:bool,ride:bool=false)->void:
	if south:seek(8,12)
	else:seek(6,8)
	if not issues.is_empty():return
	world.facing="right" if south else "down"
	var start:Vector2i=world.player_pos
	game._on_action()
	if ride:
		press("步行参观","海洋隧道接驳车")
		if world.player_pos!=start or current!=world.map_data.id:report("cancel moved player")
		game._on_action()
		press("前往青海波站" if south else "前往涟漪站","海洋隧道接驳车")
		current=world.map_data.id
		if current!=(Tube.NORTH if south else Tube.SOUTH) or world.player_pos!=(Vector2i(6,6) if south else Vector2i(7,12)):report("wrong shuttle stop")
		else:rides+=1
	elif game._dialogs.is_empty() or world.map_data.id!=current or game._flags().get("u2_tube_open",false):
		report("early shuttle")
	else:denied+=1
	game._close_all_dialogs()

func visit_tube()->void:
	era="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_memory":false,
		"u2_started":true,"u2_champion":false,"u2_flight":true,"u2_undella":true,
		"u2_shadow":false},true)
	db.set_unova_era(era)
	world.taken=game._flags()
	current="unova_undella"
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(34,13))
	world.finish_walk()
	world.running=true
	seek(32,11)
	leave(Vector2i.UP,zone(414),5,16)
	desk(true)
	seek(26,1)
	if not issues.is_empty():return
	if not world.step(Vector2i.UP):report("no locked threshold")
	world.tick_walk(1.)
	if world.map_data.id!=current or game._flags().has("u2_tube_from"):report("chapter bypass")
	else:denied+=1
	game._close_all_dialogs()
	game._flags().u2_shadow=true
	seek(26,1)
	leave(Vector2i.UP,"marine_tube",17,191)
	await preload("walk_photo.gd").save(self,"south-door")
	leave(Vector2i.DOWN,zone(414),26,1)
	desk(true)
	seek(26,1)
	leave(Vector2i.UP,"marine_tube",17,191)
	await preload("walk_photo.gd").save(self,"south-door")
	seek(10,173)
	await preload("walk_photo.gd").save(self,"south-reef")
	seek(15,101)
	await preload("walk_photo.gd").save(self,"columns")
	resume()
	seek(20,75)
	await preload("walk_photo.gd").save(self,"shoal")
	seek(19,9)
	await preload("walk_photo.gd").save(self,"north-exit")
	leave(Vector2i.UP,zone(471),21,19)
	if not game._flags().get("u2_tube_open",false):report("no unlock")
	resume()
	seek(2,5)
	leave(Vector2i.LEFT,"humilau",22,51)
	seek(7,50)
	await preload("walk_photo.gd").save(self,"island")
	seek(26,42)
	await preload("walk_photo.gd").save(self,"north")
	seek(26,28)
	await preload("walk_photo.gd").save(self,"jetty")
	seek(22,51)
	leave(Vector2i.RIGHT,zone(471),2,5)
	seek(21,19)
	leave(Vector2i.DOWN,"marine_tube",19,9)
	seek(17,191)
	leave(Vector2i.DOWN,zone(414),26,1)
	desk(true,true)
	desk(false,true)
	seek(5,16)
	leave(Vector2i.DOWN,"undella",32,11)
	resume()

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	world=game.world
	await visit_tube()
	Save.clear_test_slot()
	if denied!=3 or rides!=2 or restores!=3:report("incomplete trip")
	print("UNOVA TUBE ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps,
		" thresholds=",transitions," refused=",denied," shuttles=",rides," saves=",restores)
	quit(0 if issues.is_empty() else 1)
