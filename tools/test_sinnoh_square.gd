extends "res://tools/test_sinnoh_towns.gd"
## Enter from the western gate, choose the crossing lane and watch both
## actors on every field tick. Check the lobby, the theatre and the east gate.
var meetings:=0
var performance_ticks:=0
var stamp:=0
const WEST:="route_208_gate_to_hearthome_city"
const EAST:="route_209_gate_to_hearthome_city"
const SOUTH:="route_212_gate_to_hearthome_city"

func follow_pair(pos:Vector2i,arrive:bool)->void:
	if not issues.is_empty():return
	var last:=Vector2i(22,53) if arrive else pos+R
	var a:int=world.npcs.find_custom(func(n):return n.get("local_id")=="LOCALID_BUNEARY")
	var b:int=world.npcs.find_custom(func(n):return n.get("local_id")=="LOCALID_KEIRA")
	if a<0 or b<0:report("missing cast");return
	for tick in 320:
		if not game._escort_active:break
		for i in [a,b]:
			var sprite:Sprite2D=world._npc_nodes[2*i+1]
			if sprite.get_meta("sinnoh_identity","")!=("buneary" if i==a else "idol"):
				report("actor identity");return
		var p:=vec(world.npcs[a].at)
		var q:=vec(world.npcs[b].at)
		if pos!=world.player_pos or p==pos or q!=p+2*R or last.distance_to(p)>1.01:
			report("misplaced pair "+str([pos,p,q,last]));return
		if not game.panel_open or world.blocked_by_terrain(p) or world.blocked_by_terrain(q):
			report("failed escort "+str([p,q]));return
		for row in world.npcs:
			if row.get("local_id") in ["LOCALID_BUNEARY","LOCALID_KEIRA"]:continue
			if vec(row.at) in [p,q]:report("crowd overlap "+str(row.at));return
		last=p
		performance_ticks+=1
		await process_frame
	if game._escort_active or last!=(pos+R if arrive else Vector2i(26,54)):report("missed stop "+str(last))

func meeting(row:int)->void:
	if not issues.is_empty():return
	var f:Dictionary=game._flags()
	f.erase("s_keira")
	load_start(WEST,10,7)
	crossing(R,"hearthome",6,54)
	present(22,53,"BUNEARY")
	present(24,53,"KEIRA")
	if not approach(12,row):return
	game.held_dir="right"
	game.run_held=true
	game._move("right")
	world.tick_walk(1.)
	var pos:=Vector2i(13,row)
	await follow_pair(pos,true)
	if not issues.is_empty():return
	if game.run_held or game.held_dir!="" or f.has("s_keira") or game._dialogs.is_empty():
		report("bad handoff at "+str(row));return
	game._close_all_dialogs()
	await follow_pair(pos,false)
	if not issues.is_empty():return
	if not f.get("s_keira",false) or not Save.load_game().flags.get("s_keira",false):
		report("missing departure");return
	for n in world.npcs:
		if n.get("local_id") in ["LOCALID_BUNEARY","LOCALID_KEIRA"]:report("missed departure")
	for dir in ["left","right"]:
		game._move(dir)
		world.tick_walk(1.)
		if game._escort_active or game.panel_open:report("encounter repeated");return
	if world.player_pos!=pos:report("moved after encounter");return
	meetings+=1

func fountain_check()->void:
	if not seek(39,51):return
	var field=null
	for node in world.get_children():
		if node.get_script()==preload("res://core/emerald_field.gd") and not node.is_queued_for_deletion():field=node
	if not field:report("missing square");return
	field._process(0.)
	if field.animated.size()!=3:report("missing jets "+str(field.animated.size()));return
	var cycles:={}
	for i in 8:
		var now:={}
		field._process(.125)
		for jet in field.animated:
			var x:=int(jet.position.x)/16+2
			if x not in [21,29,49] or jet.position.y!=715.:report("floating bowl "+str(jet.position));return
			cycles.get_or_add(x,{})[jet.texture.resource_path]=true
			now[jet.texture.resource_path]=true
		if now.size()!=3:report("lockstep jets");return
	for cycle in cycles.values():
		if cycle.size()!=8:report("frozen well");return
		stamp+=8

func entrances()->void:
	if not issues.is_empty():return
	game._persist()
	game._restore_from_save()
	world.finish_walk()
	game._close_all_dialogs()
	var f:Dictionary=game._flags()
	if world.player_pos!=Vector2i(13,57) or not f.get("s_keira",false):report("lost crossing");return
	for x in [22,24]:present(x,53,"")
	for y in [54,55]:
		leave(6,y,L,WEST,10,7)
		leave(10,7,R,"hearthome",6,54)
	for x in [10,11]:
		leave(x,57,D,SOUTH,5,2)
		present(5,12,"REPORTER")
		if not seek(5,11):return
		if world.can_step(D):report("walked through press")
		leave(5,2,U,"hearthome",10,57)
	for y in [54,55]:
		present(57,y,"POKEFAN_M_2" if y==54 else "HIKER_2")
		check_person(56,y,"right","PokefanM2" if y==54 else "Hiker2")
		if world.can_step(R):report("east gate open")
	fountain_check()
	present(51,26,"GYM_GUIDE")
	check_person(51,27,"up","GymGuide")
	if world.can_step(U):report("gym open")
	building(38,26,"hearthome_city_northeast_house_1f",10,12)
	building(22,26,"hearthome_city_northwest_house",5,8)
	building(17,26,"hearthome_city_pokecenter_1f",8,12)
	building(12,37,"foreign_building",8,20)
	building(24,39,"poffin_house",8,13)
	building(29,39,"hearthome_city_mart",3,11)
	building(40,39,"hearthome_city_pokemon_fan_club",6,17)
	building(46,39,"hearthome_city_southeast_house_1f",10,12)
	if not approach(36,36):return
	check_person(36,36,"left","Artist")
	if not approach(35,33):return
	for x in [10,11,52,53]:
		var name:="hearthome_city_"+("west" if x<20 else "east")+"_gate_to_amity_square"
		leave(x,11,U,name,5,12)
		leave(5,12,D,"hearthome",10 if x<20 else 52,11)
	take(22,10,U,"BIG_MUSHROOM",true)
	leave(31,20,U,"contest_hall_lobby",16,13)
	if not f.get("s_contest",false) or game._bag_count("礼服")!=1:report("contest intro");return
	for x in [16,17]:present(x,10,"")
	present(22,9,"FANTINA")
	if not approach(22,10) or not use_at(22,10):return
	check_scene("s_fantina_ready")
	present(22,9,"")
	if not approach(16,13):return
	leave(16,13,D,"hearthome",31,20)
	present(51,26,"")
	building(51,26,HALL,4,8)
	if not issues.is_empty():return
	f.s_badge_3=true
	world.refresh_story_actors(f)
	for y in [54,55]:
		present(57,y,"")
		leave(57,y,R,EAST,1,7)
		leave(1,7,L,"hearthome",56,54)
	leave(57,55,R,EAST,1,7)
	if not seek(4,7):return
	game._move("right")
	world.tick_walk(1.)
	check_scene("s_rival_209",true)
	present(8,7,"")
	leave(10,7,R,"209",0,54)
	leave(0,54,L,EAST,10,7)
	leave(1,7,L,"hearthome",56,54)
	f.s_rival_pastoria=true
	leave(10,57,D,SOUTH,5,2)
	present(5,12,"")
	present(4,12,"")
	leave(5,12,D,"212",10,0)
	leave(10,0,U,SOUTH,6,12)
	leave(5,2,U,"hearthome",10,57)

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
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_started":true,"s_coronet_cyrus":true,"s_badge_2":true,"s_forest_exit":true,"s_bike":true},true)
	for row in range(53,58):await meeting(row)
	entrances()
	print("SINNOH SQUARE ","PASS" if issues.is_empty() else "FAIL"," entries=",meetings," ticks=",performance_ticks," water=",stamp,
		" buildings=",buildings," crossings=",transitions," signs=",posted," people=",spoken," finds=",finds,
		" steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(0 if issues.is_empty() else 1)
