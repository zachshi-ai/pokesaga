extends "res://tools/test_unova_highlands.gd"
## Enter every registered field station from its street, face the real
## counters and displays and return on all three lanes of the doormat.
const STANDARD:=[1,8,20,41,65,99,109,115,122,146,398,407,413,425]
const EXTRA:=[435,443,454,460,472,602]
var sold_at:=0
var stored_at:=0
var displays:=0
var centers:=0

func open_service(x:int,y:int,d:String,scene:String)->void:
	if not seek(x,y):return
	world.facing=d
	game._on_action()
	var window
	for n in game.menu_layer.get_children():
		if n.get_script()==load("res://scenes/"+scene+".gd") and not n.is_queued_for_deletion():window=n
	if not window or game.panel_open!=1:
		report("service missing "+scene+" at "+str(world.player_pos)+" "+str(world.last_event))
		return
	match scene:
		"pc_ui":
			if window.party.size()!=game.save_data.party.size():report("wrong party")
			window.handle_back()
			stored_at+=1
		"shop_ui":
			if window.goods.is_empty():report("empty shelves");return
			for n in window.find_children("*","Button",true,false):
				if n.text=="返回" and n.is_visible_in_tree():n.pressed.emit()
			sold_at+=1
		"world_atlas":
			for i in 4:
				if game.panel_open>0:window.handle_back()
			displays+=1
	if game.panel_open!=0:report("could not close "+scene)

func station(index:int)->void:
	var target:=zone(index)
	var room:Dictionary=db.load_map("unova","unova_"+target)
	var ret:Dictionary=room.warps[0].to
	var land:Vector2i=vec(ret.at)
	var exterior:String=ret.map.trim_prefix("unova_")
	load_walk(exterior,land)
	var doors:Array=world.map_data.warps.filter(func(w):return w.to.map==room.id)
	if doors.size()!=1:report("missing door "+target);return
	var dir:Vector2i=vec(doors[0].at)-land
	var inside:Vector2i=vec(doors[0].to.at)
	for lane in [6,7,8]:
		if not issues.is_empty():return
		leave(dir,target,inside.x,inside.y)
		var center:Dictionary=game.save_data.get("last_pokemon_center",{})
		if center.get("map","")!=room.id or vec(center.at)!=Vector2i(7,12):report("unregistered clinic");return
		if lane==6:
			if not seek(7,12):return
			game.save_data.party[0].hp=1
			world.facing="up"
			game._on_action()
			if not game._dialogs.is_empty() and game._dialogs[-1].ask_mode:
				game._dialogs[-1].advance()
				game._dialogs[-1].btn_yes.pressed.emit()
			game._close_all_dialogs()
			if game.save_data.party[0].hp<=1:report("no heal");return
			healed+=1
			open_service(3,11,"up","pc_ui")
			if index not in [146,602]:
				seek(2,7)
				read_at(4,5,"up")
				seek(10,6)
				seek(12,8)
			open_service(11,11,"up","world_atlas")
			if not world.is_counter(Vector2i(7,11)) or world.is_counter(Vector2i(10,16)) or world.is_counter(Vector2i(10,18)):
				report("counter marked on a public aisle");return
			open_service(10,16,"right","shop_ui")
			open_service(10,18,"right","shop_ui")
			resume()
		if not seek(lane,18):return
		leave(Vector2i.DOWN,exterior,land.x,land.y)
	centers+=1

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,70])]
	world=game.world
	var campaign=load("res://core/unova_campaign.gd")
	for branch in ["bw","b2"]:
		era=branch
		db.set_unova_era(era)
		var late:=era=="b2"
		var flags:Dictionary=game._flags()
		for check in campaign.data().gates["2" if late else "1"].values():
			for id in check.get("require",[]):flags[id]=true
		flags.merge({"u1_started":true,"u1_ghetsis":true,"u2_started":late,"u2_champion":late,"u1_memory":false},true)
		for index in STANDARD+(EXTRA if late else []):
			if not issues.is_empty():break
			station(index)
			await process_frame
	Save.clear_test_slot()
	if centers!=34 or stored_at!=34 or healed!=34 or displays!=34 or sold_at!=68 or signs!=31 or restores!=34:report("short visit")
	print("UNOVA CENTERS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions," stations=",centers,
		" shops=",sold_at," PC=",stored_at," maps=",displays," nurse=",healed," details=",signs," saves=",restores)
	quit(0 if issues.is_empty() else 1)
