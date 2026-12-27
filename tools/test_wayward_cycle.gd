extends "res://tools/test_stark_approach.gd"
## Follow the lower 206 approach. Sample the same run button as the touch controls
## at each pad and take the downhill exits all the way back, without a teleport.
var finds:=0
var retried:=0

func take(x:int,y:int,face:Vector2i,item:String,hidden:=false)->void:
	if not seek(x,y):return
	var pos:=Vector2i(x,y)+face
	var thing:Dictionary=world.object_at(pos) if hidden else world._npc_at(pos)
	var source:String=Side.script_of(thing)
	if source=="" or Side.data().pickups.get(source,[""])[0]!=item:
		report("missing "+item+" at "+str(pos))
		return
	var name:String=Side.item_name(item)
	var count:int=game._bag_count(name)
	world.facing=DIR[face]
	game._on_action()
	game._close_all_dialogs()
	var flag:="s_pick_"+source
	var saved:Dictionary=Save.load_game()
	if not saved.flags.get(flag,false) or game._bag_count(name)!=count+int(Side.data().pickups[source][1]):
		report("did not receive "+item+" "+str(saved.flags.get(flag,false))+" "+str(game._bag_count(name)))
	if not hidden and not world._npc_at(pos).is_empty():report("object still visible after pickup")
	if hidden:
		game._on_action()
		game._close_all_dialogs()
		if game._bag_count(name)!=count+int(Side.data().pickups[source][1]):report("hidden item duplicated")
	finds+=1

func ride(d:Vector2i,fast:bool)->void:
	if not issues.is_empty():return
	var start:Vector2i=world.player_pos
	var stop:Vector2i=start+d*(4 if fast else 2)
	world.bike=false
	if world.step(d):report("pad open to hiker")
	game._toggle_bike()
	game.run_held=fast
	game._move(DIR[d])
	game.run_held=false
	if not world.jumping or world.player_pos!=stop:
		report("bad gear "+str(start)+" -> "+str(world.player_pos)+" expected "+str(stop))
		return
	world.tick_walk(1.)
	pads+=1

func retry(x:int,y:int,face:Vector2i)->void:
	if not seek(x,y):return
	ride(face,false)
	world.bike=false
	jump(-face,x,y)
	ride(face,true)
	retried+=1

func outbound()->void:
	if not seek(22,115):return
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	if world.can_step(Vector2i.UP):report("cut without the local badge")
	game._flags().s_badge_2=true
	game._on_action()
	game._close_all_dialogs()
	if not world.can_step(Vector2i.UP):report("still blocked after cut")
	seek(11,35)
	crossing(Vector2i.UP,"wayward_cave_1f",30,55)
	seek(28,54)
	await preload("walk_photo.gd").save(self,"amber-stairs")
	crossing(Vector2i.LEFT,"wayward_cave_b1f",16,40)
	take(5,39,Vector2i.LEFT,"DUSK_STONE",true)
	retry(7,39,Vector2i.UP)
	await preload("walk_photo.gd").save(self,"takeoff")
	retry(7,28,Vector2i.UP)
	retry(7,17,Vector2i.UP)
	take(4,10,Vector2i.LEFT,"STARDUST",true)
	take(21,9,Vector2i.RIGHT,"GRIP_CLAW")
	seek(7,10)
	ride(Vector2i.UP,true)
	seek(30,4)
	ride(Vector2i.RIGHT,false)
	take(32,8,Vector2i.RIGHT,"RARE_CANDY")
	jump(Vector2i.LEFT,30,8)
	seek(30,4)
	ride(Vector2i.RIGHT,true)
	seek(43,38)
	await preload("walk_photo.gd").save(self,"green-stairs")
	crossing(Vector2i.RIGHT,"wayward_cave_1f",55,54)
	take(56,54,Vector2i.DOWN,"TM26")

func inbound()->void:
	seek(55,54)
	crossing(Vector2i.LEFT,"wayward_cave_b1f",43,38)
	seek(37,17)
	jump(Vector2i.LEFT,35,17)
	take(31,15,Vector2i.DOWN,"MAX_ETHER")
	seek(25,15)
	jump(Vector2i.DOWN,25,17)
	seek(25,21)
	jump(Vector2i.DOWN,25,23)
	seek(7,35)
	seek(7,37)
	world.bike=false
	jump(Vector2i.DOWN,7,39)
	seek(16,40)
	crossing(Vector2i.RIGHT,"wayward_cave_1f",28,54)
	seek(30,55)
	crossing(Vector2i.DOWN,"206",11,35)
	if game._flags().get("platinum_cycling_deck",false):report("return on top of overpass")
	if not seek(22,113):return
	if not world.can_step(Vector2i.DOWN):
		world.facing="down"
		game._on_action()
		game._close_all_dialogs()
	seek(13,113)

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
	game._flags().merge({"s_started":true,"s_bike":true,"s_hm_1":true},true)
	var members:=load("res://core/party.gd")
	game.save_data.party=members.compact([members.make(400,40,[15])])
	game.save_data.js_repel=250
	game._give_item("自行车",1,"key")
	world.taken=game._flags()
	era="sinnoh"
	current="sinnoh_206"
	world.load_map(db.load_map("sinnoh",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(13,113))
	world.finish_walk()
	await outbound()
	inbound()
	if finds!=6 or retried!=3 or pads!=9 or transitions!=6:report("unfinished circuit")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("WAYWARD CYCLE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," pads=",pads," retried=",retried," drops=",hops," pickups=",finds," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
