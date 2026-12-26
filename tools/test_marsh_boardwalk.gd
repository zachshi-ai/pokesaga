extends "res://tools/test_sinnoh_shores.gd"
## Walk through the actual input controller, retaining encounter rolls,
## the entrance fee, pedometer, native crossings and ball budget.
var safari:=0
var permit_steps:=0

func press_step(direction:Vector2i)->bool:
	game._move(DIR[direction])
	if world.walking and world.pending_warp.is_empty():permit_steps+=1
	if world.wild_tile_here() or game.panel_open>0:report("encounter on planks "+str(world.player_pos))
	return world.walking

func in_reeds(d:Vector2i)->void:
	var p:Vector2i=world.player_pos
	game._move(DIR[d])
	permit_steps+=1
	world.tick_walk(1.)
	if world.player_pos!=p+d:report("reed access "+str(p+d))
	var ui=game.menu_layer.get_node_or_null("SinnohSafariEncounter")
	if is_instance_valid(ui) and not ui.is_queued_for_deletion():
		if not world.wild_tile_here() or game.active_battle!=null:report("unexpected battle")
		ui.action_chosen.emit("run")
		safari+=1
		await process_frame

func visit(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	var a:=Vector2i(x,y)
	var before:=safari
	for i in 26:
		await in_reeds(d if i%2==0 else -d)
		if not issues.is_empty():return
		if safari>before:break
	if safari==before:report("no Safari encounters "+str(a))
	while world.player_pos!=a and issues.is_empty():
		await in_reeds(-d)
	if world.wild_tile_here() or game.panel_open!=0:report("no return from reeds")

func purchase(start:=true)->void:
	if start:
		begin("pastoria_city_observatory_gate_1f",Vector2i(5,10))
		game.save_data.money=800
	game.rng.seed=17541
	for key in ["left","up","up","up","up"]:
		game._move(key)
		world.tick_walk(1.)
	if world.player_pos!=Vector2i(4,6):report("ticket line")
	world.facing="left"
	game._on_action()
	if game.menu_layer.get_child_count()==0:
		report("no ticket window")
		return
	var ui=game.menu_layer.get_child(-1)
	for button in ui.find_children("*","Button",true,false):
		if str(button.text).contains("开始游猎"):
			button.pressed.emit()
			break
	game._close_all_dialogs()
	current=world.map_data.id
	if current!="sinnoh_great_marsh_6" or game.save_data.money!=300 or not game.save_data.has("s_marsh") or world.player_pos!=Vector2i(4,20):
		report("did not enter by cashier "+str(world.player_pos))
		return
	world.finish_walk()

func walk_park()->void:
	purchase()
	seek(0,20)
	crossing(Vector2i.LEFT,"marsh",31,20)
	await visit(12,4,Vector2i.LEFT)
	seek(16,0)
	crossing(Vector2i.UP,"great_marsh_3",16,31)
	await visit(23,12,Vector2i.RIGHT)
	seek(24,0)
	crossing(Vector2i.UP,"great_marsh_1",24,31)
	await visit(20,5,Vector2i.LEFT)
	seek(31,0)
	crossing(Vector2i.RIGHT,"great_marsh_2",0,0)
	await visit(17,23,Vector2i.RIGHT)
	seek(16,31)
	crossing(Vector2i.DOWN,"great_marsh_4",16,0)
	await visit(16,5,Vector2i.LEFT)
	seek(0,23)
	crossing(Vector2i.LEFT,"great_marsh_3",31,23)
	crossing(Vector2i.RIGHT,"great_marsh_4",0,23)
	seek(16,31)
	crossing(Vector2i.DOWN,"great_marsh_6",16,0)
	await visit(12,5,Vector2i.LEFT)
	seek(4,22)
	if not issues.is_empty():return
	if game.save_data.s_marsh.steps!=500-permit_steps or game.save_data.s_marsh.balls!=30:report("counter "+str(game.save_data.s_marsh))
	crossing(Vector2i.DOWN,"pastoria_city_observatory_gate_1f",5,2)
	if game.save_data.has("s_marsh") or Save.load_game().has("s_marsh"):report("permit retained after exiting")
	game._move("up")
	world.tick_walk(1.)
	if Side.source(game)!="PASTORIA_CITY_OBSERVATORY_GATE_1F":report("unpaid re-entry")
	game._close_all_dialogs()

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	game._flags().merge({"s_started":true,"s_dex_recovered":true},true)
	world=game.world
	world.taken=game._flags()
	era="sinnoh"
	await walk_park()
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	# A graphical recording can finish before the audio mix thread has
	# released the gate chime. Let it free the final playback buffers.
	if DisplayServer.get_name()!="headless":
		for i in 10:
			OS.delay_msec(16)
			await process_frame
	print("MARSH BOARDWALK ","PASS" if issues.is_empty() else "FAIL"," steps=",permit_steps," wild=",safari," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
