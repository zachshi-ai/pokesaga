extends "res://tools/test_unova_highlands.gd"
## Walk the ridge, farm and stream in one trip. The longer journey test
## battles the rival. Here the two stage flags isolate cast positions.
const Seasons=preload("res://core/unova_seasons.gd")
var marks:=0
var seasons:=0
var gates:=0
var actors:=0

func seasons_at(field:String)->void:
	var original:Dictionary=db.load_map("unova","unova_"+field)
	for month in range(1,13):
		var m:=Seasons.apply(original,month)
		var fall:=month in [3,7,11]
		if m.hoenn_art.has("autumn_layers")!=fall or m.physics!=original.physics:
			report("bad autumn "+str(month));return
		if fall and not ResourceLoader.exists(m.hoenn_art.autumn_layers[0][0]):report("missing foliage");return
		if field=="20":
			world.taken=game._flags()
			world.load_map(m)
			world.refresh_story_actors(game._flags())
			for loc in [Vector2i(21,59),Vector2i(36,49),Vector2i(43,54),Vector2i(46,51)]:
				var person:Dictionary=world._npc_at(loc)
				if person.has("unova_trainer")!=fall:report("trainer at "+str(loc)+" in "+str(month)+" "+str(person).left(75));return
				marks+=1
		seasons+=1
	if original.hoenn_art.has("autumn_layers") or original.has("field_season"):report("cached calendar")

func person(x:int,y:int,id:String)->void:
	if not issues.is_empty():return
	var found:Dictionary=world._npc_at(Vector2i(x,y))
	if found.get("local_id","")!=id:report("expected "+id+" at "+str(Vector2i(x,y))+" got "+str(found).left(80));return
	actors+=1

func progress(flag:String)->void:
	if not issues.is_empty():return
	game._flags()[flag]=true
	world.refresh_story_actors(game._flags())
	if world.npcs.any(func(n):return n.get("local_id","")==flag):report(flag+" still present")

func homestead(x:int,room:String)->void:
	if not seek(x,21):return
	leave(Vector2i.UP,room,7,8)
	read_at(4 if x==18 else 7,3,"up")
	read_at(1 if x==18 else 13,3,"up")
	resume()
	seek(6 if x==18 else 8,8)
	leave(Vector2i.DOWN,"floccesy",x,21)
	visits+=1

func locked(d:Vector2i)->void:
	if not issues.is_empty():return
	var here:Vector2i=world.player_pos
	if not world.step(d):report("gate not touched");return
	world.tick_walk(1.)
	if world.map_data.id!=current or game._dialogs.is_empty() or world.player_pos!=here:
		report("crossed closed road at "+str(here)+" standing "+str(world.player_pos)+" "+str(world.map_data.id)+" messages "+str(game._dialogs.size()));return
	game._close_all_dialogs()
	gates+=1

func ridge()->void:
	load_walk("19",Vector2i(20,30))
	person(21,24,"u2_catch")
	seek(21,25)
	progress("u2_catch")
	seek(63,23)
	arrival(Vector2i.RIGHT,"floccesy",0,55,false)
	read_at(14,43,"up")
	await preload("walk_photo.gd").save(self,"lavender")
	var fan=world.find_child("UnovaMarks",true,false)
	if not fan or fan.host!=world or not fan.is_visible_in_tree() or fan.mode!="windmill" or fan.turbines.size()!=1:
		report("missing mill sails")
		return
	var initial:int=fan.phase
	fan._process(.34)
	if fan.phase==initial:report("stationary mill")
	await preload("walk_photo.gd").save(self,"sails")
	read_at(23,36,"up")
	await preload("walk_photo.gd").save(self,"rack")
	seek(17,37)
	await preload("walk_photo.gd").save(self,"turnout")
	homestead(18,"windmill_home")
	homestead(24,"trail_hut")
	seek(31,22)
	locked(Vector2i.RIGHT)
	seek(31,0)
	locked(Vector2i.RIGHT)
	progress("u2_alder_visit")
	for y in [0,1,21,22,23]:
		seek(31,y)
		arrival(Vector2i.RIGHT,"20",0,y,false)
		arrival(Vector2i.LEFT,"floccesy",31,y,false)
	seek(31,22)
	arrival(Vector2i.RIGHT,"20",0,22,false)
	cross(16,22,false)
	seek(56,10)
	leave(Vector2i.RIGHT,zone(447),2,4)
	seek(14,4)
	locked(Vector2i.RIGHT)
	seek(2,4)
	leave(Vector2i.LEFT,"20",56,10)
	cross(21,5,false)
	seek(14,0)
	arrival(Vector2i.UP,"ranch",14,31,false)
	if not seek(17,25):return
	read_at(17,25,"up")
	if not seek(18,26):return
	if world.can_step(Vector2i.RIGHT) or world.surfing:report("ranch water on foot");return
	await preload("walk_photo.gd").save(self,"west-landing")
	seek(13,22)
	leave(Vector2i.UP,zone(445),45,53)

func pasture()->void:
	if not issues.is_empty():return
	if vec(world.map_data.spawn)!=Vector2i(45,47):report("arrival beyond gate");return
	if not seek(45,47):return
	read_at(34,52,"up")
	person(25,44,"u2_ranch_rival")
	var sheep:=0
	for npc in world.npcs:
		if npc.get("name","")=="咩利羊":sheep+=1
	if sheep!=5:report("lost flock "+str(sheep));return
	seek(25,45)
	progress("u2_ranch_rival")
	person(23,44,"u2_ranch_rival_23_44")
	person(52,20,"u2_herdier")
	person(51,21,"u2_herdier_guest1")
	person(50,23,"u2_herdier_guest2")
	read_at(20,40,"up")
	seek(52,21)
	resume()
	progress("u2_herdier")
	person(47,51,"u2_herdier_47_51")
	person(48,51,"u2_herdier_48_51")
	person(23,44,"")
	seek(39,38)
	leave(Vector2i.UP,"ranch_lodge",7,8)
	read_at(2,3,"up")
	read_at(11,3,"up")
	if not seek(9,5):return
	var center:Dictionary=game.save_data.get("last_pokemon_center",{}).duplicate(true)
	game.save_data.party[0].hp=1
	world.facing="up"
	game._on_action()
	press("继续赶路","在牧场里休息")
	if game.save_data.party[0].hp!=1:report("healed before confirmation")
	game._on_action()
	press("和伙伴休息","在牧场里休息")
	game._close_all_dialogs()
	resume()
	var mon:Dictionary=game.save_data.party[0]
	if mon.hp!=mon.max_hp or game.save_data.get("last_pokemon_center",{})!=center:report("changed last center")
	seek(7,8)
	leave(Vector2i.DOWN,zone(445),39,38)
	seek(45,53)
	leave(Vector2i.DOWN,"ranch",13,22)
	visits+=1

func brook()->void:
	if not issues.is_empty():return
	game._flags().merge({"u2_badge_1":true,"u2_surf":true,"u2_hm_3":true,"u2_hm_5":true},true)
	if not seek(21,26,true):return
	if not world.surfing:report("stream on foot");return
	await preload("walk_photo.gd").save(self,"creek")
	if not seek(24,26,true):return
	if world.surfing:report("east landing");return
	if not seek(25,25):return
	if world._npc_at(Vector2i(26,25)).get("name")!="放牧人":report("missing shepherd");return
	act("right")
	resume()
	await preload("walk_photo.gd").save(self,"shepherd")
	if not seek(18,26,true):return
	if world.surfing:report("west landing");return
	seek(21,31,true)
	arrival(Vector2i.DOWN,"20",21,0,true)
	cross(21,5,true)
	seek(16,20,true)
	cross(16,22,true)
	seek(9,54,true)
	leave(Vector2i.UP,zone(517),18,29)
	resume()
	leave(Vector2i.DOWN,"20",9,54)
	cascade(32,41,37)
	seek(49,35,true)
	seek(53,36,true)
	seek(32,37,true)
	downstream(41)
	seek(33,45,true)
	take_loot(45,53)
	take_loot(47,54)
	take_loot(25,60)
	seek(33,45)
	seek(16,24,true)
	cross(16,22,true)
	seek(21,7,true)
	cross(21,5,true)
	seek(21,0,true)
	arrival(Vector2i.UP,"ranch",21,31,true)
	seek(14,31,true)
	arrival(Vector2i.DOWN,"20",14,0,false)
	take_loot(15,10)
	seek(0,1)
	arrival(Vector2i.LEFT,"floccesy",31,1,false)
	resume()

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	world=game.world
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_maps":true},true)
	for mid in ["19","floccesy","ranch",zone(445),"20"]:seasons_at(mid)
	await ridge()
	pasture()
	await brook()
	Save.clear_test_slot()
	if decks!=2 or crossings!=4 or gates!=3 or actors!=9 or visits!=3 or marks!=48 or climbs!=1 or denied!=2:
		report("short trip")
	print("UNOVA PASTURES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" actors=",actors," autumn=",marks," months=",seasons," homes=",visits," decks=",decks," channels=",crossings,
		" supplies=",gathered," locks=",gates," climbs=",climbs," saves=",restores," signs=",signs)
	quit(0 if issues.is_empty() else 1)
