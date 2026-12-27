extends "res://tools/test_unova_districts.gd"
## Walk the two passageways and the older road. Check each remaining
## address in the middle of the raid as well as during peacetime.
var phases:=0
var meetings:=0
var saves:=0

func actor(x:int,y:int,name:String)->void:
	if not issues.is_empty():return
	var row:Dictionary=world._npc_at(Vector2i(x,y))
	if row.get("name","")!=name:report("unexpected actor %s %s -> %s"%[Vector2i(x,y),row.get("name","empty"),name])
	else:meetings+=1

func scene(flag:String,frozen:bool)->void:
	if not issues.is_empty():return
	game._flags()[flag]=true
	world.refresh_story_actors(game._flags())
	if (world.terrain_phase=="frozen")!=frozen:report("wrong phase at "+flag)
	var viewed:={}
	for n in world.npcs:
		var pos:=vec(n.at)
		if viewed.has(pos):report("two actors "+str(pos))
		viewed[pos]=n.name
		if not world.warp_at(pos).is_empty():report("standing on door "+str(pos))
		if world.emerald_collision[pos.y][pos.x]!=0:report("inside wall "+str(pos))
	phases+=1

func room_at(x:int,y:int,zone:int)->void:
	seek(x,y)
	leave(Vector2i.UP,era+"_zone_"+str(zone),8,13)
	leave(Vector2i.DOWN,"opelucid",x,y)

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_light_stone":true,"u1_ghetsis":late,"u1_memory":false,
		"u2_started":late,"u2_zinzolin":late,"u2_lacunosa":late,"u2_badge_7":late},true)
	db.set_unova_era(era)
	world.taken=game._flags()
	current="unova_opelucid"
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(1,46))
	world.finish_walk()
	world.running=true
	if not late:
		actor(25,47,"")
		scene("u1_bridge_ghetsis",false)
		actor(25,47,"夏卡")
		actor(25,48,"艾莉丝")
		actor(19,45,"等离子队队员")
		seek(21,47)
		seek(26,47)
		await field_view("speech")
	seek(34,32)
	leave(Vector2i.UP,"opelucid_house",8,13)
	if not issues.is_empty():return
	var lesson:="u2_splicers" if late else "u1_dragons"
	if not world.npcs.any(func(n):return n.get("role","")==lesson):report("missing house meeting")
	game._flags()[lesson]=true
	leave(Vector2i.DOWN,"opelucid",34,32)
	scene(lesson,late)
	actor(25,47,"")
	actor(25,48,"")
	if late:
		actor(40,46,"等离子队队员")
		actor(20,18,"维奥")
		actor(22,18,"夏卡")
		if not game._manual_save():report("failed save")
		game._restore_from_save()
		if world.player_pos!=Vector2i(34,32) or world.terrain_phase!="frozen":report("lost ice")
		else:saves+=1
		actor(20,18,"维奥")
	seek(26,35)
	seek(10,27)
	room_at(14,37,127)
	seek(21,17)
	leave(Vector2i.UP,era+"_gym_opelucid",22 if late else 31,54)
	leave(Vector2i.DOWN,"opelucid",21,17)
	if not late:
		scene("u1_badge_8",false)
		actor(23,18,"红豆杉博士")
	room_at(31,17,134)
	room_at(40,17,125)
	if late:
		seek(47,11)
		actor(58,47,"")
	else:
		scene("u1_master_ball",false)
		actor(23,18,"")
		seek(46,7)
		leave(Vector2i.UP,"bw_zone_132",4,13)
		leave(Vector2i.DOWN,"opelucid",46,7)
	room_at(41,27,129)
	seek(54,33)
	await field_view(era+"-roses")
	seek(42,35)
	seek(34,32)
	seek(41,45)
	await field_view(era+"-clinic")
	seek(62,46)
	leave(Vector2i.RIGHT,era+"_zone_133",2,4)
	leave(Vector2i.LEFT,"opelucid",62,46)
	if late:
		scene("u2_freeze",true)
		actor(40,46,"")
		actor(20,18,"")
		actor(22,18,"")
		actor(58,47,"黑暗铁三角")
		actor(56,46,"黑连")
		seek(57,47)
		await field_view("frozen")
		scene("u2_shadow",true)
		actor(58,47,"")
		actor(52,48,"旅行者")
		seek(21,47)
		scene("u2_ghetsis",false)
		actor(52,48,"")
	seek(1,46)
	leave(Vector2i.LEFT,era+"_zone_131",14,4)
	leave(Vector2i.RIGHT,"opelucid",1,46)
	seek(34,35)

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
	if transitions!=34 or phases!=8 or saves!=1:report("incomplete circuit")
	print("UNOVA PLAZA ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps,
		" warps=",transitions," phases=",phases," actor checks=",meetings," saves=",saves)
	quit(0 if issues.is_empty() else 1)
