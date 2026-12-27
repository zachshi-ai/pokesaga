extends "res://tools/test_unova_districts.gd"
## Reach the airport on foot. First flight via the story, subsequent
## flights via the same two marked aprons. No badge skip by direct step.

var wind_frames:=0

func wind_marker()->void:
	if not seek(12,10):return
	world.facing="right"
	world.step_interact()
	if not str(world.last_obj.get("text","")).contains("风向袋"):
		report("no windsock on apron");return
	var field=world._tile_nodes[0]
	field._process(0.)
	for sprite in field.animated:
		if sprite.position!=Vector2(208,128) or sprite.texture.get_size()!=Vector2(48,48):continue
		var phases:={}
		for i in 8:
			phases[sprite.texture.resource_path]=true
			field._process(.125)
		wind_frames=phases.size()
	if wind_frames!=8:report("windsock frame count")
	if not seek(12,23):return
	for d in [Vector2i.RIGHT,Vector2i.LEFT]:
		for j in 2:
			if not world.step(d):report("taxiway behind crates");return
			world.tick_walk(1.)

func talk_at(x:int,y:int,face:String,key:String)->void:
	if not seek(x,y):return
	world.facing=face
	game._on_action()
	game._close_all_dialogs()
	if not game._flags().get(key,false):report("no "+key)
	else:events+=1

func locked()->void:
	if not seek(32,47):return
	if not world.step(Vector2i.DOWN):report("no gate")
	world.tick_walk(1.)
	if world.map_data.id!=current or game._flags().get("u2_flight",false):report("early boarding")
	else:denied+=1
	game._close_all_dialogs()
	seek(32,47)

func runway()->void:
	era="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_memory":false,
		"u2_started":true,"u2_charles":true,"u2_badge_5":true,"u2_frigate_port":true,
		"u2_surf":true,"u2_professor":false,"u2_badge_6":false,"u2_flight":false},true)
	db.set_unova_era(era)
	world.taken=game._flags()
	current="unova_mistralton"
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(39,54))
	world.finish_walk()
	world.running=true
	locked()
	seek(39,42)
	await field_view("north")
	talk_at(26,42,"up","u2_professor")
	seek(14,13)
	game._flags().u2_badge_6=true
	world.refresh_story_actors(game._flags())
	for xy in [Vector2i(30,46),Vector2i(31,46),Vector2i(33,46)]:
		if not str(world._npc_at(xy).get("local_id","")).begins_with("u2_flight"):report("no crew "+str(xy))
	if not world._npc_at(Vector2i(25,41)).is_empty():report("pilot still at terminal")
	locked()
	talk_at(31,47,"up","u2_flight")
	current=world.map_data.id
	if current!="unova_lentimas" or world.player_pos!=Vector2i(6,18):report("flight failed "+str(world.player_pos))
	await field_view("arrival")
	wind_marker()
	seek(18,17)
	await field_view("junction")
	seek(31,18)
	seek(6,18)
	leave(Vector2i.UP,"mistralton",32,47)
	if not world._npc_at(Vector2i(31,46)).is_empty():report("pilot did not leave")
	seek(44,49)
	await field_view("terminal")
	seek(32,47)
	leave(Vector2i.DOWN,"lentimas",6,18)
	leave(Vector2i.UP,"mistralton",32,47)
	seek(53,32)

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
	await runway()
	Save.clear_test_slot()
	if transitions!=3 or events!=2 or denied!=2:report("incomplete circuit")
	print("UNOVA APRON ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps,
		" events=",events," repeats=",transitions," denied=",denied," wind_frames=",wind_frames)
	quit(0 if issues.is_empty() else 1)
