extends "res://tools/test_sinnoh_elevators.gd"
## Visit the two branches of the ground floor and use the other
## connecting pair to go back. Confirm screens also work from the sides.
const COM:="global_terminal_"
const LAB:="poketch_co_"
const MARSH:="pastoria_city_observatory_gate_"

func check_screen(x:int,y:int,dir:="up")->void:
	if not use_at(x,y,dir):return
	if feature.is_empty():report("screen behind "+speaker+" at "+str(world.player_pos))
	if not game._dialogs.is_empty():expect_message()
	elif game.panel_open:
		var ui=game.menu_layer.get_child(-1)
		if ui.has_method("handle_back"):ui.handle_back()
		elif ui.has_signal("closed"):ui.closed.emit();ui.queue_free()
		else:report("unexpected viewer "+feature)
		if game.panel_open:report("panel did not close "+feature)
		computers+=1
	else:expect_message()

func terminal()->void:
	load_start(COM+"1f",13,18)
	check_screen(9,11)
	check_screen(10,11)
	check_screen(11,4)
	check_screen(18,3)
	for y in [9,10,14,15]:
		check_screen(17,y,"right")
		check_screen(22,y,"left")
	leave(16,5,Vector2i.UP,COM+"2f",16,5)
	check_screen(11,4)
	for y in [7,8,13,14]:
		check_screen(5,y,"right")
		check_screen(10,y,"left")
	for y in [4,14]:check_screen(15,y)
	leave(16,16,Vector2i.UP,COM+"3f",13,14)
	check_screen(8,4)
	for y in [10,11]:
		check_screen(4,y,"right")
		check_screen(9,y,"left")
	for y in [3,13]:check_screen(12,y)
	leave(13,5,Vector2i.UP,COM+"1f",20,4)
	leave(20,5,Vector2i.UP,COM+"3f",13,4)
	leave(13,15,Vector2i.UP,COM+"2f",16,15)
	leave(16,6,Vector2i.UP,COM+"1f",16,4)
	seek(13,18)

func workshop()->void:
	load_start(LAB+"1f",3,12)
	leave(6,3,Vector2i.RIGHT,LAB+"2f",15,3)
	leave(6,3,Vector2i.RIGHT,LAB+"3f",15,3)
	check_screen(2,4,"left")
	for x in [1,9,15]:check_screen(x,12)
	leave(15,3,Vector2i.LEFT,LAB+"2f",6,3)
	leave(15,3,Vector2i.LEFT,LAB+"1f",6,3)
	if use_at(18,6):expect_message()
	seek(16,12)

func tours()->void:
	load_start("mining_museum",5,13)
	for x in range(10,16):check_screen(x,4)
	for y in [8,11,14]:
		for x in [18,19,20]:check_screen(x,y)
		if y!=8:
			for x in [14,15]:check_screen(x,y)
	if use_at(6,5):expect_message()
	seek(5,13)
	load_start("trainers_school",7,11)
	check_screen(5,3)
	check_screen(6,3)
	load_start("cycle_shop",7,11)
	for x in range(10,14):check_screen(x,4)
	load_start("pokemon_day_care",9,11)
	check_screen(4,4)
	check_screen(11,8)
	load_start(MARSH+"1f",5,11)
	if use_at(4,7,"left"):expect_message()
	leave(10,8,Vector2i.LEFT,MARSH+"2f",7,8)
	for x in [2,6,10]:
		if use_at(x,4):push("不用")
	leave(7,8,Vector2i.RIGHT,MARSH+"1f",10,8)
	seek(5,11)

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
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_waterfall":true,"s_bike":true,"s_surf":true},true)
	for i in range(1,9):
		game._flags()["s_badge_"+str(i)]=true
		game._flags()["s_hm_"+str(i)]=true
	game._give_item("自行车",1,"key")
	game._flags().merge(load("res://core/platinum_door_audit.gd").completed_field(),true)
	terminal()
	await process_frame
	workshop()
	tours()
	if issues.is_empty() and (transitions!=12 or displays<50):report("incomplete visits")
	print("SINNOH EXHIBITS ","PASS" if issues.is_empty() else "FAIL"," crossings=",transitions," calls=",calls," answers=",displays," computers=",computers," steps=",steps)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
