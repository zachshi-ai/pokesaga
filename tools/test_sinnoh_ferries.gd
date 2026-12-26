extends "res://tools/test_sinnoh_shores.gd"
## Exercise the boarding menu, native passenger coordinates and
## the route from each pier. Do not use a map's default spawn to disembark.
var boats:=0

func landing(mid:String,x:int,y:int)->void:
	current=world.map_data.id
	world.finish_walk()
	if current!="sinnoh_"+mid or world.player_pos!=Vector2i(x,y) or world.is_blocked(world.player_pos) or world.surfing:
		report("wrong landing "+str(world.player_pos)+" -> "+mid+" "+str(Vector2i(x,y)))
		return
	game._close_all_dialogs()

func sail(dir:Vector2i,label:String,mid:String,x:int,y:int)->void:
	if not issues.is_empty():return
	world.facing=DIR[dir]
	game._on_action()
	var ui=game.menu_layer.get_child(-1)
	for button in ui.find_children("*","Button",true,false):
		if str(button.text).contains(label) and not button.disabled:
			button.pressed.emit()
			landing(mid,x,y)
			boats+=1
			return
	report("no boarding "+label+" from "+str(world.player_pos))

func western_ports()->void:
	begin("canalave",Vector2i(26,19))
	seek(13,47)
	sail(Vector2i.UP,"钢铁岛","iron_island",4,22)
	seek(15,20)
	seek(4,22)
	sail(Vector2i.LEFT,"水脉市","canalave",13,47)
	if not issues.is_empty():return
	game._flags().s_sailor_son=true
	sail(Vector2i.UP,"满月岛","fullmoon_island",7,21)
	seek(21,12)
	crossing(Vector2i.UP,"fullmoon_island_forest",16,21)
	if not seek(16,16):return
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	if not game._flags().get("s_cresselia_roaming",false):report("no roaming event")
	game._on_action()
	game._close_all_dialogs()
	if not Side.has(game,Side.item_name("LUNAR_WING")):report("feather missing")
	seek(16,21)
	crossing(Vector2i.DOWN,"fullmoon_island",21,12)
	seek(7,21)
	sail(Vector2i.RIGHT,"水脉市","canalave",13,47)
	seek(5,15)

func dream()->void:
	if not issues.is_empty():return
	game._flags().s_member_card=true
	game._flags().s_son_cured=true
	Side.go(game,"CANALAVE_CITY_HARBOR_INN",[7,4])
	landing("canalave_city_harbor_inn",7,4)
	if not issues.is_empty():return
	Side.step(game)
	game._close_all_dialogs()
	landing("newmoon_island",24,21)
	if not world._npc_at(Vector2i(23,21)).is_empty():report("sailor arrived during dream")
	seek(10,12)
	crossing(Vector2i.UP,"newmoon_island_forest",17,21)
	seek(16,14)
	if world._npc_at(Vector2i(16,13)).is_empty():report("no encounter at pool")
	game._flags().s_darkrai_left=true
	seek(17,21)
	crossing(Vector2i.DOWN,"newmoon_island",10,12)
	seek(24,21)
	sail(Vector2i.LEFT,"水脉市","canalave",13,47)

func northern_ports()->void:
	if not issues.is_empty():return
	begin("snowpoint",Vector2i(14,47))
	seek(4,54)
	sail(Vector2i.DOWN,"对战区","fight",12,19)
	seek(39,14)
	seek(12,19)
	sail(Vector2i.LEFT,"雪峰市","snowpoint",4,54)
	seek(14,47)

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
	for ev in JSON.parse_string(FileAccess.get_file_as_string("res://content/sinnoh_campaign.json")).events:
		game._flags()[ev.id]=true
	game._flags().merge({"s_started":true,"s_champion":true,"s_national_dex":true,"s_fight_area_tag":true},true)
	world=game.world
	world.taken=game._flags()
	era="sinnoh"
	western_ports()
	dream()
	northern_ports()
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("SINNOH FERRIES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," boats=",boats," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
