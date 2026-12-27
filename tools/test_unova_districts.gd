extends "res://tools/test_stark_approach.gd"
## Two time periods. Move normally with live NPCs, try both locked lanes,
## visit each address, heal, register at the tree and resume at the tower.
var healed:=0
var denied:=0
var service:=0
var lodge_panels:=0

func field_view(tag:String)->void:
	var args:=OS.get_cmdline_user_args()
	if args.is_empty() or not issues.is_empty() or DisplayServer.get_name()=="headless":return
	game._refresh_hud()
	DirAccess.make_dir_recursive_absolute(args[0])
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	if root.get_texture().get_image().save_png(args[0].path_join(tag+".png"))!=OK:
		report("field image "+tag)

func lodge_plaque(x:int,y:int)->void:
	if not seek(x,y):return
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("missing lodge panel at "+str(world.player_pos))
	else:lodge_panels+=1
	game._close_all_dialogs()

func leave(d:Vector2i,to:String,x:int,y:int)->void:
	if not issues.is_empty():return
	if not world.step(d):
		report("no transfer from "+str(world.player_pos)+" to "+to)
		return
	world.tick_walk(1.)
	if world.walking:world.tick_walk(1.)
	current=world.map_data.id
	transitions+=1
	if current!="unova_"+to or world.player_pos!=Vector2i(x,y):
		report("landed "+str(world.player_pos)+" wanted "+to+" "+str(Vector2i(x,y)))
	if not world.warp_at(world.player_pos).is_empty():report("landing on threshold")
	game._close_all_dialogs()

func press(label:String,head:String)->void:
	if not issues.is_empty():return
	for layer in game.menu_layer.get_children():
		if not layer.visible or layer.is_queued_for_deletion():continue
		for title in layer.find_children("*","Label",true,false):
			if title.text.begins_with(head):
				for b in layer.find_children("*","Button",true,false):
					if b.is_visible_in_tree() and b.text==label:
						b.pressed.emit()
						return
	report("missing "+head+" / "+label)

func visit(street:String,x:int,y:int,door:int,fx:int,fy:int)->void:
	seek(x,y)
	await field_view(era+"-"+street+"-"+str(door))
	if door==479 and not preload("walk_photo.gd").fits(world,22):report("tower cut")
	if door==478 and not preload("walk_photo.gd").fits(world,90):report("tree cut")
	leave(Vector2i.UP,era+"_zone_"+str(door),fx,fy)
	if not issues.is_empty():return
	match door:
		1,425:
			seek(7,12)
			game.save_data.party[0].hp=1
			world.facing="up"
			game._on_action()
			if not game._dialogs.is_empty() and game._dialogs[-1].ask_mode:
				game._dialogs[-1].advance()
				game._dialogs[-1].btn_yes.pressed.emit()
			game._close_all_dialogs()
			if game.save_data.party[0].hp<=1:report("no nurse")
			else:healed+=1
		2,3,4:seek(7,6)
		5:
			seek(8,16)
			seek(18,9)
			seek(18,16)
		426:
			lodge_plaque(2,7)
			seek(6,4)
			lodge_plaque(10,6)
		478:
			lodge_plaque(11,6)
			lodge_plaque(2,13)
			seek(6,12)
			if not world._npc_at(Vector2i(5,12)).is_empty():report("reception opened too soon")
			game._flags().us_b2_alder=true
			world.refresh_story_actors(game._flags())
			if world._npc_at(Vector2i(5,12)).get("unova_side","")!="b2_hollow":report("no tree receptionist")
			world.facing="left"
			game._on_action()
			press("进入第 1 区","白色树洞")
			press("暂时休息","白色树洞")
			if not Save.load_game().has("unova_facility_b2_tower"):report("no challenge on disk")
			service+=1
		479:
			lodge_plaque(2,12)
			lodge_plaque(11,6)
			seek(5,11)
			if world._npc_at(Vector2i(4,11)).get("unova_side","")!="b2_tower":report("no tower receptionist")
			world.facing="left"
			game._on_action()
			press("暂时休息","黑色摩天楼")
			if game.save_data.get("unova_facility_b2_tower",{}).get("area",0)!=1:report("progress lost")
			service+=1
	seek(fx,fy)
	leave(Vector2i.DOWN,street,x,y)

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":late,"u1_memory":false,
		"u2_started":late,"u2_champion":false,"us_b2_alder":false},true)
	db.set_unova_era(era)
	world.taken=game._flags()
	current="unova_"+era+"_zone_379"
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(2,5))
	world.finish_walk()
	world.running=true
	for lane in [5,6]:
		seek(14,lane)
		if not issues.is_empty():return
		if not world.step(Vector2i.RIGHT):report("cannot test closed lane")
		world.tick_walk(1.)
		if world.map_data.id!=current:report("chapter skipped")
		else:denied+=1
		game._close_all_dialogs()
	game._flags()["u2_champion" if late else "u1_ghetsis"]=true
	seek(14,6)
	leave(Vector2i.RIGHT,"white_forest",9,49 if late else 50)
	await visit("white_forest",18 if late else 19,47,426,6,8)
	if late:await visit("white_forest",28,20,478,7,13)
	await visit("white_forest",45 if late else 43,37,425,6,18)
	seek(52 if late else 50,10)
	leave(Vector2i.UP,era+"_zone_375",6,13)
	seek(5,13)
	leave(Vector2i.DOWN,"black_city",50,10)
	if late:
		await visit("black_city",27,18,479,7,13)
		await visit("black_city",42,38,1,6,18)
		await visit("black_city",42,47,2,7,11)
		await visit("black_city",27,43,5,13,23)
	else:
		await visit("black_city",43,37,1,6,18)
		await visit("black_city",35,46,4,7,11)
		await visit("black_city",27,39,5,13,23)
		await visit("black_city",19,46,3,7,11)
		await visit("black_city",11,38,2,7,11)
	seek(10,50)
	leave(Vector2i.LEFT,era+"_zone_379",14,5)
	seek(2,5)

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
	if transitions!=36 or healed!=4 or denied!=4 or service!=2 or lodge_panels!=8:report("incomplete circuit")
	print("UNOVA DISTRICTS ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps," warps=",transitions," nurses=",healed," locked=",denied," services=",service," lodge_panels=",lodge_panels)
	quit(0 if issues.is_empty() else 1)
