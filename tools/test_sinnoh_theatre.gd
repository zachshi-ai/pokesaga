extends "res://tools/test_sinnoh_hq.gd"

const Gym=preload("res://core/platinum_gym.gd")
const STAGE:="hearthome_city_gym_leader_room"
const HALL:="hearthome_city_gym_entrance_room"
const STUDIO:="hearthome_city_gym_trainer_room_"
var clues_seen:=0
var mistakes:=0
var matched:=0
var restored:=0

func marks()->Dictionary:
	var markers:={}
	for floor_node in world.get_children():
		if floor_node.is_queued_for_deletion() or floor_node.get_script()!=preload("res://core/emerald_field.gd"):continue
		for piece in floor_node.get_children():
			if not piece.has_meta("gym_mark"):continue
			if piece.texture==null or not piece.visible:report("invisible puzzle marker")
			markers[piece.get_meta("gym_mark")]=Vector2i(piece.position)
	return markers

func read_mark()->void:
	if not issues.is_empty():return
	var state:Dictionary=Gym.state(world)
	var g:Dictionary=world.map_data.platinum_gym
	var expect:="clue_"+str(g.doors[int(state.choice)][2])
	if marks().get(expect,Vector2i(-1,-1))!=vec(state.clue)*16:report("marker detached from clue "+expect)

func each_clue(level:int)->void:
	if not issues.is_empty():return
	var room:=STUDIO+str(level)
	load_start(room,8 if level==1 else 14,10 if level==1 else 22)
	var g:Dictionary=world.map_data.platinum_gym
	var state:Dictionary=Gym.state(world)
	var num:=0
	for pt in g.clues:
		for npc in world.npcs:
			if vec(npc.at)-vec(pt) in [Vector2i.ZERO,D]:report("hidden under trainer "+str(pt))
		state.choice=num%g.doors.size()
		state.clue=pt
		world._rebuild()
		read_mark()
		if not seek(pt[0],pt[1]):return
		clues_seen+=1
		num+=1
		if num%8==0:await process_frame
	var invalid:Array=world.npcs[0].at
	state.clue=invalid
	world._rebuild()
	if state.clue==invalid:report("legacy clue not recovered")
	var prior:=vec(state.clue)
	var key:=int(state.choice)
	var pos:Vector2i=world.player_pos
	game._persist()
	game._restore_from_save()
	world.finish_walk()
	game._close_all_dialogs()
	if world.map_data.id!=current or world.player_pos!=pos or vec(Gym.state(world).clue)!=prior or int(Gym.state(world).choice)!=key:report("clue lost across a save")
	read_mark()
	restored+=1

func portals(level:int)->void:
	if not issues.is_empty():return
	var room:=STUDIO+str(level)
	var x:=8 if level==1 else 14
	var y:=10 if level==1 else 22
	var choices:Array=db.load_map("sinnoh","sinnoh_"+room).platinum_gym.doors
	for i in choices.size():
		for j in choices.size():
			load_start(room,x,y)
			if not issues.is_empty():return
			Gym.state(world).choice=i
			world._rebuild()
			read_mark()
			if j!=i:
				leave(choices[j][0],3,U,HALL,4,7)
				mistakes+=1
			elif level==1:
				leave(choices[j][0],3,U,STUDIO+"2",14,22)
				matched+=1
			else:
				leave(choices[j][0],3,U,STAGE,4,13)
				matched+=1
			await process_frame

func show()->void:
	load_start("hearthome",51,26)
	crossing(U,HALL,4,8)
	leave(10,3,R,STAGE,14,3)
	present(8,9,"BOLLARD_2")
	present(8,10,"BOLLARD_1")
	if not use_at(9,10,"left"):return
	expect_message()
	if world.can_step(L):report("bypassed symbol doors")
	leave(14,4,U,HALL,11,3)
	leave(4,3,U,STUDIO+"1",8,10)
	for n in [1,2]:
		if not issues.is_empty():return
		var state:Dictionary=Gym.state(world)
		var x:int=world.map_data.platinum_gym.doors[int(state.choice)][0]
		if n==1:leave(x,3,U,STUDIO+"2",14,22)
		else:leave(x,3,U,STAGE,4,13)
	if not use_at(4,11):return
	check_scene("s_badge_3",true)
	for y in [9,10]:present(8,y,"")
	leave(14,4,U,HALL,11,3)
	leave(4,8,D,"hearthome",51,26)

func stone()->void:
	load_start("oreburgh",26,21)
	crossing(U,"oreburgh_city_gym",5,24)
	if not use_at(5,4):return
	check_scene("s_badge_1",true)
	for x in [1,10]:seek(x,7)
	leave(5,24,D,"oreburgh",26,21)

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
	stone()
	for level in [1,2]:
		await each_clue(level)
		await portals(level)
	show()
	await finish_tests()

func finish_tests()->void:
	if issues.is_empty() and [bosses,restored,matched,mistakes,clues_seen]!=[2,2,8,26,236]:report("incomplete")
	print("SINNOH THEATRE ","PASS" if issues.is_empty() else "FAIL"," crossings=",transitions," clues=",clues_seen,
		" matches=",matched," wrong=",mistakes," restores=",restored," bosses=",bosses," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
