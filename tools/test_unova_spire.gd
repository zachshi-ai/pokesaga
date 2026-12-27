extends "res://tools/test_unova_trails.gd"
## Approach from town, go across the bridge and up seven floors, then
## return to town. Use real stairs with both chapters' active characters.
const Seasons=preload("res://core/unova_seasons.gd")
var laps:=0
var chapters:=0
var drills:=0
var checks:=0
var months:=0

func phase(key:String,shown:bool)->void:
	if not issues.is_empty():return
	var found:bool=world.npcs.any(func(person):return person.get("local_id","")==key)
	if found!=shown:report("actor "+key+" during "+current);return
	chapters+=1

func cleared(key:String)->void:
	game._flags()[key]=true
	world.refresh_story_actors(game._flags())
	phase(key,false)

func weather(mid:String)->void:
	var original:Dictionary=db.load_map("unova","unova_"+mid)
	for month in range(1,13):
		var weather_map:=Seasons.apply(original,month)
		var winter:=month in [4,8,12]
		if weather_map.hoenn_art.has("snow_layers")!=winter:report("snow "+str(month))
		if weather_map.physics.collision!=original.physics.collision:report("terrain drift")
		if winter and not ResourceLoader.exists(weather_map.hoenn_art.snow_layers[0][0]):report("snow missing")
		months+=1

func shores(late:bool)->void:
	seek(26,47)
	seek(29,43,true)
	resume()
	seek(33,24,true)
	if not late:
		var at:Dictionary=world.object_at(world.player_pos)
		if at.get("unova_item")!="HEART_SCALE":report("islet");return
		act("up")
		if not game._flags().get(at.flag,false):report("islet not collected")
		gathered+=1
	seek(34,40,true)
	seek(43,31)
	take_loot(43,31)
	for here in [Vector2i(38,40),Vector2i(44,26)]:
		var trainer:Dictionary=world._npc_at(here)
		if trainer.has("unova_trainer")==late:report("shore trainers "+str(here)+" "+str(trainer).left(60));return
		checks+=1
	seek(35,40)
	seek(33,37,true)
	seek(30,14,true)
	seek(12,14,true)
	seek(11,40,true)
	seek(19,47,true)
	if not issues.is_empty():return
	laps+=1

func stair(x:int,y:int,d:Vector2i,i:int,a:int,b:int)->void:
	if not seek(x,y):return
	leave(d,zone(i),a,b)
	if not issues.is_empty():return
	if i in [208,211,213]:resume()

func ascend(late:bool)->void:
	seek(21,37)
	await field_view(era+"-foundation")
	stair(21,35,Vector2i.UP,207,14,29)
	stair(25,1,Vector2i.UP,208,15,25)
	take_loot(22,8)
	if not seek(11,12):return
	act("left")
	if world.object_at(Vector2i(10,12)).get("kind")=="boulder":report("stuck");return
	drills+=1
	seek(9,12)
	take_loot(7,19)
	stair(1,13,Vector2i.LEFT,209,29,17)
	if late:take_loot(16,19)
	take_loot(9,8 if late else 9)
	stair(2,14,Vector2i.LEFT,210,30,15)
	seek(16,15)
	seek(12,25)
	seek(5,14)
	for y in ([9,8,7] if late else [7]):take_loot(23,y)
	stair(15,2,Vector2i.UP,211,18,32)
	take_loot(13,26)
	take_loot(18,26)
	take_loot(30,14)
	await field_view(era+"-circle")
	stair(14,6,Vector2i.RIGHT,212,16,28)
	take_loot(23,7)
	seek(9,15)
	if not late:
		phase("u1_dragonspiral",true)
		cleared("u1_dragonspiral")
	stair(8,24,Vector2i.RIGHT,213,12,24)
	if not late:
		phase("u1_n_zekrom",true)
		cleared("u1_n_zekrom")
	seek(16,12)
	await field_view(era+"-summit")
	stair(12,24,Vector2i.LEFT,212,8,24)
	stair(16,28,Vector2i.RIGHT,211,14,6)
	stair(18,32,Vector2i.DOWN,210,15,2)
	stair(30,15,Vector2i.RIGHT,209,2,14)
	stair(29,17,Vector2i.RIGHT,208,1,13)
	stair(15,25,Vector2i.DOWN,207,25,1)
	stair(14,29,Vector2i.DOWN,206,21,35)

func trip(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_surf":true,"u1_hm_3":true,"u1_hm_4":true,
		"u1_badge_7":true,"u1_ghetsis":late,"u1_tower_alarm":late,"u2_started":late,
		"u2_hm_3":late,"u2_hm_4":late,"u2_surf":late,"u2_champion":late},true)
	db.set_unova_era(era)
	weather("dragonspiral")
	weather(zone(206))
	load_walk("icirrus",Vector2i(19,0))
	if not late:
		if not world.step(Vector2i.UP):report("gate was not tested");return
		world.tick_walk(1.)
		if world.map_data.id!=current or game._dialogs.is_empty():report("early tower entry");return
		game._close_all_dialogs()
		game._flags().u1_tower_alarm=true
		denied+=1
	for x in range(17,23):
		seek(x,0)
		arrival(Vector2i.UP,"dragonspiral",x,31,false)
		arrival(Vector2i.DOWN,"icirrus",x,0,false)
	seek(19,0)
	arrival(Vector2i.UP,"dragonspiral",19,31,false)
	seek(8,24)
	await preload("walk_photo.gd").save(self,era+"-approach")
	act("up")
	take_loot(17,18)
	stair(19,14,Vector2i.UP,206,21,50)
	shores(late)
	await ascend(late)
	seek(21,50)
	leave(Vector2i.DOWN,"dragonspiral",19,14)
	seek(19,31)
	arrival(Vector2i.DOWN,"icirrus",19,0,false)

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
	await trip("bw")
	if issues.is_empty():await trip("b2")
	Save.clear_test_slot()
	if transitions!=60 or laps!=2 or drills!=2 or checks!=4 or months!=48 or chapters!=4 or denied!=1:
		report("short trip")
	print("UNOVA SPIRE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" loops=",laps," supplies=",gathered," trainers=",checks," actors=",chapters," pushes=",drills,
		" saves=",restores," months=",months," denied=",denied)
	quit(0 if issues.is_empty() else 1)
