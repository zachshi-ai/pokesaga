extends "res://tools/test_unova_districts.gd"
## Playable round trips. No teleports between the coach, the reef, any
## of the four shafts, the relics on all floors and the collector.
var Field
const Sites=[Vector2i(33,20),Vector2i(18,34),Vector2i(48,34),Vector2i(33,52)]
const Quays=[Vector2i(86,22),Vector2i(5,92),Vector2i(140,89),Vector2i(68,155)]
var collected:=0
var dives:=0
var sales:=0
var trainers:=0
var restores:=0
var shore_checks:=0
var sand_steps:=0
var bar_visitors:=0

func tide_station()->void:
	if not seek(13,46,true):return
	if not world.surfing:report("beached early")
	if not world.step(Vector2i.RIGHT):report("cannot beach");return
	world.tick_walk(1.)
	if world.surfing or world.player_pos!=Vector2i(14,46):report("no dismount")
	resume()
	# Follow every row of the bar, including both sides of its narrow
	# tongue. No surf toggle or transport is allowed on this stretch.
	for y in range(44,56):
		for i in 10:
			var x:=14+i if y%2==0 else 23-i
			var q:=Vector2i(x,y)
			if world.is_water(q) or world.blocked_by_terrain(q):continue
			var guest:Dictionary=world._npc_at(q)
			if not guest.is_empty():
				if era!="b2" or q!=Vector2i(19,49) or guest.get("unova_trainer")!="u2_trainer_313":report("unexpected visitor")
				if not seek(18,49):return
				world.facing="right"
				if world.can_step(Vector2i.RIGHT):report("walk through trainer")
				game._on_action()
				if game._dialogs.is_empty():report("silent trainer")
				game._close_all_dialogs()
				bar_visitors+=1
				continue
			if not seek(x,y):return
			if world.surfing:report("surf on sand "+str(q))
			sand_steps+=1
	if not seek(20,53):return
	world.facing="down"
	game._on_action()
	if game._dialogs.is_empty():report("no tide station")
	game._close_all_dialogs()
	if not seek(23,52):return
	world.facing="right"
	if world.can_step(Vector2i.RIGHT):report("water walk")
	game._on_action()
	if game._has_rod():press("冲浪","这里是水面")
	press("好","要冲浪吗")
	world.tick_walk(1.)
	if not world.surfing or world.player_pos!=Vector2i(24,52):report("no reboarding "+str(world.player_pos))
	resume()

func road()->PackedByteArray:
	# Navigation does not depend on a suggested path. Standard collision,
	# people, wall and stair checks still apply at every step in go().
	var bytes:=ceili((world.tile_size.x*world.tile_size.y)/8.0)
	var all:=PackedByteArray()
	all.resize(bytes)
	all.fill(255)
	return all

func act(face:String)->void:
	if not issues.is_empty():return
	world.facing=face
	game._on_action()
	game._close_all_dialogs()

func zone(number:int)->String:
	return era+"_zone_"+str(number)

func arrival(d:Vector2i,dest:String,x:int,y:int,sailing:bool)->void:
	if not issues.is_empty():return
	if not world.step(d):
		report("passage blocked "+str(world.player_pos)+" "+dest)
		return
	world.tick_walk(1.)
	if world.walking:world.tick_walk(1.)
	current=world.map_data.id
	transitions+=1
	if current!="unova_"+dest or world.player_pos!=Vector2i(x,y) or world.surfing!=sailing:
		report("landed "+str(world.player_pos)+" surfing="+str(world.surfing)+" wanted "+dest+" "+str(Vector2i(x,y)))
	game._close_all_dialogs()

func present(x:int,y:int,who:String)->bool:
	var person:Dictionary=world._npc_at(Vector2i(x,y))
	if person.get("unova_side","")!=who:
		report("actor "+who+" at "+str(Vector2i(x,y))+" found "+str(person).left(145))
		return false
	return true

func blocked(d:Vector2i)->void:
	if not issues.is_empty():return
	if not world.step(d):report("did not test gate "+str(world.player_pos))
	world.tick_walk(1.)
	if world.map_data.id!=current or not world.surfing:
		report("dived early")
	else:denied+=1
	game._close_all_dialogs()

func resume()->void:
	if not issues.is_empty():return
	var old:Vector2i=world.player_pos
	var wet:bool=world.surfing
	var diving:bool=world.diving
	if not game._manual_save():report("save")
	game._restore_from_save()
	game._close_all_dialogs()
	if world.player_pos!=old or world.map_data.id!=current or db.unova_era!=era or wet!=world.surfing or diving!=world.diving:report("bad resume on "+current)
	else:restores+=1

func treasure(want:int)->void:
	if not issues.is_empty():return
	var things:Array=world.objects.filter(func(q):return q.has("unova_item") and q.kind=="item")
	if things.size()!=want:
		report("unexpected treasure count "+str(things.size()))
		return
	while not things.is_empty():
		var p:Vector2i=world.player_pos
		things.sort_custom(func(a,b):return p.distance_squared_to(vec(a.at))<p.distance_squared_to(vec(b.at)))
		var item:Dictionary=things.pop_front()
		var label:String=load("res://core/unova_side.gd").item_name(str(item.unova_item))
		var old:int=game._bag_count(label)
		if not seek(int(item.at[0]),int(item.at[1])):return
		act("up")
		if game._bag_count(label)!=old+1 or not game._flags().get(item.flag,false) or not world.object_at(world.player_pos).is_empty():
			report("failed pickup "+label+" at "+str(world.player_pos))
			return
		collected+=1

func halls()->void:
	treasure(26)
	seek(80,75)
	leave(Vector2i.DOWN,zone(246),30,33)
	treasure(11)
	seek(14,21)
	leave(Vector2i.UP,zone(247),42,23)
	treasure(8)
	seek(9,39)
	leave(Vector2i.UP,zone(248),13,21)
	treasure(1)
	resume()
	if not game._flags().get("u_"+era+"_pick_"+("9" if era=="b2" else "7181"),false):report("crown missing after restore")
	seek(13,21)
	leave(Vector2i.DOWN,zone(247),9,39)
	seek(42,23)
	leave(Vector2i.DOWN,zone(246),14,21)
	seek(30,33)
	leave(Vector2i.UP,zone(245),80,75)

func expedition(i:int)->void:
	if not issues.is_empty():return
	var hole:Vector2i=Sites[i]
	var entry:Vector2i=Quays[i]
	seek(hole.x,hole.y+1,true)
	leave(Vector2i.UP,zone(241+i),25,15)
	if not world.surfing or not world.diving:report("dry in tunnel")
	seek(19,8,true)
	if i==0:resume()
	seek(10,12,true)
	leave(Vector2i.UP,zone(245),entry.x,entry.y)
	if world.surfing or world.diving:report("wet in hall")
	if i==0:halls()
	seek(entry.x,entry.y)
	leave(Vector2i.DOWN,zone(241+i),10,12)
	if not world.surfing or not world.diving:report("shaft missing return dive")
	seek(19,22,true)
	seek(25,15,true)
	leave(Vector2i.RIGHT,zone(240),hole.x,hole.y+1)
	if not world.surfing or world.diving:report("no return to surface")
	if not issues.is_empty():return
	dives+=1

func auction(late:bool)->void:
	# Enter the estate in the first period and the smaller west villa in
	# the sequel. Visit the trainer at the east villa without starting combat.
	var cx:=41 if late else 40
	var cy:=10 if late else 12
	seek(cx,cy)
	leave(Vector2i.UP,zone(416 if late else 417),5,8)
	if not issues.is_empty() or not present(6,5,era+"_cynthia"):return
	seek(6,6)
	seek(5,8)
	leave(Vector2i.DOWN,"undella",cx,cy)
	var x:=24 if late else 12
	var y:=10 if late else 12
	var ix:=5 if late else 17
	var iy:=8 if late else 19
	seek(x,y)
	leave(Vector2i.UP,zone(415 if late else 414),ix,iy)
	if not issues.is_empty():return
	var seller:=2 if late else 6
	if not present(seller,5,era+"_appraise"):return
	if not seek(seller,6 if late else 7):return
	var before:int=game.save_data.money
	world.facing="up"
	game._on_action()
	press("古代王冠　300000 元","要出售哪件古物")
	game._close_all_dialogs()
	if game._bag_count("古代王冠")!=0 or int(game.save_data.money)!=before+300000:
		report("sale failed")
	else:sales+=1
	seek(ix,iy)
	leave(Vector2i.DOWN,"undella",x,y)
	resume()

func beach(late:bool)->void:
	if not issues.is_empty():return
	var tutor:=45 if late else 40
	var prefix:="u2_" if late else "u1_"
	var ready:="u2_champion" if late else "u1_ghetsis"
	current="unova_undella"
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(56,13))
	world.finish_walk()
	world.running=true
	if world._npc_at(Vector2i(tutor,20)).has("unova_side"):report("teacher early")
	game._flags()[ready]=true
	world.refresh_story_actors(game._flags())
	if not present(tutor,20,era+"_dive"):return
	# A visitor already knows Dive. Entering a new generation must not
	# open the shafts before the regional lesson.
	game.save_data.party[0].moves=[33,57,291]
	seek(63,17)
	arrival(Vector2i.RIGHT,zone(240),0,49,false)
	seek(18,35,true)
	blocked(Vector2i.UP)
	if not issues.is_empty():return
	seek(0,53,true)
	arrival(Vector2i.LEFT,"undella",63,21,true)
	seek(tutor,21,true)
	if not issues.is_empty():return
	game.save_data.party[0].moves=[33,57]
	act("up")
	var machine:String=Field.machine_name(game,6,true)
	if not game._flags().get(prefix+"hm_6",false) or game._bag_count(machine)!=1:report("no HM "+machine)
	act("up")
	if game._bag_count(machine)!=1:report("repeat gift")
	seek(63,17,true)
	arrival(Vector2i.RIGHT,zone(240),0,49,false)
	seek(18,35,true)
	blocked(Vector2i.UP)
	if not issues.is_empty():return
	Field.hm_menu(game)
	press(machine,"合众秘传学习器")
	press(game.save_data.party[0].name,machine)
	game._close_all_dialogs()
	if not game._party_can_move("DIVE"):report("lesson failed")
	else:trainers+=1
	for i in [1,3,0,2]:expedition(i)
	tide_station()
	seek(0,49,true)
	arrival(Vector2i.LEFT,"undella",63,17,false)
	auction(late)

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":late,"u1_memory":false,
		"u2_started":late,"u2_champion":false,"u2_flight":late,"u2_undella":late,
		"u1_hm_3":true,"u2_hm_3":late},true)
	db.set_unova_era(era)
	world.taken=game._flags()
	beach(late)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57])]
	world=game.world
	tour("bw")
	if issues.is_empty():tour("b2")
	Save.clear_test_slot()
	if dives!=8 or sales!=2 or collected!=92 or trainers!=2 or denied!=4 or restores!=10 or sand_steps!=123 or bar_visitors!=1:report("incomplete voyage")
	print("UNOVA SOUNDINGS ", "PASS" if issues.is_empty() else "FAIL", " steps=",steps,
		" warps=",transitions," dives=",dives," relics=",collected," sales=",sales,
		" lessons=",trainers," refused=",denied," saves=",restores," shoal=",sand_steps," visitor=",bar_visitors)
	quit(0 if issues.is_empty() else 1)
