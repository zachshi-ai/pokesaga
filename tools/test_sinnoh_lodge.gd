extends "res://tools/test_sinnoh_theatre.gd"
## A full house. Every guest rotation must leave the table, entrance,
## keyboard, bedside and both aisles usable with all purchases present.
const Lodge=preload("res://core/sinnoh_villa.gd")
var visitors:=0
var sets:=0
var orders:=0
var sleeps:=0
var inspections:=0

func check_models()->void:
	if not issues.is_empty():return
	var layer=world.get_node_or_null("VillaFurniture")
	if not layer or layer.get_child_count()!=24:report("missing furniture");return
	for prop in layer.get_children():
		if prop.texture==null or not prop.visible:report("invisible "+str(prop.get_meta("delivery")))
	for key in Lodge.stock(game):
		for row in world.map_data.villa_plan[key]:
			var b:Array=row.bounds
			if b.is_empty():continue
			for x in range(int(b[0]),int(b[2])+1):
				for y in range(int(b[1]),int(b[3])+1):
					if not world.blocked_by_terrain(Vector2i(x,y)):report("walk through "+key)
					inspections+=1

func welcome(i:int)->void:
	if not issues.is_empty():return
	game._flags().s_villa_guest=i
	game._flags().s_villa_inside=true
	world.refresh_story_actors(game._flags())
	check_models()
	var names:=Lodge.guest(game._flags())
	var present_now:=[]
	for n in world.npcs:
		var who:String=n.local_id.trim_prefix("LOCALID_")
		if who not in Lodge.NAMES:continue
		if who not in names:report("unexpected guest "+who);return
		var p:=Gym.point(n.at)
		if world.blocked_by_terrain(p):report("guest in furniture "+who);return
		var reached:=false
		for dir in [U,L,R,D]:
			var stop:Vector2i=p-dir
			if world.is_blocked(stop) or stop==Vector2i(11,11):continue
			if not seek(stop.x,stop.y):return
			world.facing=DIR[dir];world.last_npc={}
			world.step_interact()
			if world.last_npc.get("local_id")!=n.local_id:continue
			reached=true
			world.last_event=""
			visitors+=1
			present_now.append(who)
			break
		if not reached:report("could not speak to "+who)
	if present_now.size()!=names.size():report("incorrect rotation "+str([i,names,present_now]));return
	for point in [Vector2i(10,6),Vector2i(10,7),Vector2i(14,7),Vector2i(12,9),Vector2i(11,10)]:
		if not seek(point.x,point.y):return
	sets+=1

func action_check()->void:
	if not issues.is_empty():return
	for order in [[10,7,"right"],[14,7,"left"],[12,9,"up"]]:
		if not use_at(order[0],order[1],order[2]):return
		if not push("小沙发"):return
		expect_message()
		orders+=1
		await process_frame
	if not use_at(3,8,"left"):return
	if not game.panel_open:report("storage desk");return
	var terminal=game.menu_layer.get_child(-1)
	if not terminal.has_signal("closed"):report("PC never opened");return
	terminal.closed.emit();terminal.queue_free()
	computers+=1
	for choice in [false,true]:
		game.save_data.party[0].hp=1
		if not use_at(19,9):return
		if game._dialogs.is_empty() or not game._dialogs[-1].ask_mode:report("bed unavailable");return
		game._dialogs[-1]._pick(choice)
		game._close_all_dialogs()
		var lead:Dictionary=game.save_data.party[0]
		if lead.hp!=(lead.max_hp if choice else 1):report("bed effect")
		sleeps+=1
	if not seek(10,7):return
	game._persist()
	game._restore_from_save()
	game._close_all_dialogs()
	world.finish_walk()
	check_models()
	if world.player_pos!=Vector2i(10,7):report("wrong reload")
	leave(11,11,D,"resort",22,22)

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
	game._flags().merge({"s_mine":true,"s_poketch":true,"s_coronet_cyrus":true,"s_fantina_ready":true},true)
	game._flags().merge({"s_champion":true,"s_national_dex":true,"s_villa_order":true,"s_villa_deed":true,
		"s_villa_day":Time.get_date_string_from_system(),"s_villa_guest":-1},true)
	for key in Lodge.data():Lodge.stock(game)[key]=true
	load_start("resort",22,22)
	crossing(U,"villa",11,11)
	for i in Lodge.VISITORS.size():welcome(i)
	await action_check()
	if issues.is_empty() and [visitors,sets,sleeps,orders,computers]!=[17,15,2,3,1]:report("short visit")
	print("FURNISHED VILLA ","PASS" if issues.is_empty() else "FAIL"," entrances=",transitions," visits=",sets," guests=",visitors,
		" footprints=",inspections," orders=",orders," PC=",computers," rest=",sleeps," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
