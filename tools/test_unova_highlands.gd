extends "res://tools/test_unova_trails.gd"
## Enter and leave at grade, cross the same rivers at both heights, inspect
## weather instruments, then follow the boards in both directions.
var decks:=0
var crossings:=0
var boards:=0
var signs:=0
var handoffs:=0

func read_at(x:int,y:int,dir:String)->void:
	if not seek(x,y):return
	world.facing=dir
	game._on_action()
	if game._dialogs.is_empty():report("no reading at "+str(world.player_pos))
	else:signs+=1
	game._close_all_dialogs()

func house(street:String,x:int,y:int,number:int)->void:
	if not seek(x,y):return
	leave(Vector2i.UP,zone(number),5,8)
	if number==332:
		read_at(1,3,"up")
		read_at(6,3,"up")
		read_at(10,3,"up")
		seek(6,6)
		resume()
	seek(7,8)
	leave(Vector2i.DOWN,street,x,y)
	visits+=1

func cross(x:int,y:int,low:bool)->void:
	if not seek(x,y,low):return
	if world.surfing!=low or world.below_deck()!=low or world.open_arch().has_area()!=low:
		report("bad bridge height "+str(world.player_pos))
		return
	if low:
		resume()
		if not world.open_arch().has_area():report("missing arch on restore")
		crossings+=1
	else:decks+=1

func gear()->void:
	if not seek(39,21):return
	if world._npc_at(Vector2i(39,20)).get("local_id","")!="u2_surf":
		report("expected teacher "+str(world._npc_at(Vector2i(39,20))))
		return
	act("up")
	if not game._flags().get("u2_surf",false) or game._bag_count(Field.machine_name(game,3,true))!=1:
		report("no surf")
		return
	resume()
	if not world._npc_at(Vector2i(39,20)).is_empty():report("teacher stayed")
	handoffs+=1

func field(late:bool)->void:
	load_walk("6",Vector2i(63,53))
	cross(51,53,false)
	cross(51,41,false)
	cross(51,28,false)
	if late:gear()
	read_at(37,19,"up")
	read_at(42,19,"up")
	house("6",39,18,332)
	cross(26,21,false)
	if late:seek(7,14)
	else:cross(7,14,false)
	house("6",20,10,336)
	seek(7,0)
	arrival(Vector2i.UP,"chargestone",7,31,false)
	arrival(Vector2i.DOWN,"6",7,0,false)
	seek(12,11)
	seek(11,13,true)
	if not late:
		seek(9,13,true)
		cross(7,13,true)
		seek(3,13,true)
		seek(11,13,true)
	seek(25,18,true)
	seek(25,19,true)
	cross(25,21,true)
	seek(25,24,true)
	seek(24,17,true)
	if not seek(35,21,true):return
	seek(48,21,true)
	seek(51,26,true)
	cross(51,27,true)
	seek(51,34,true)
	seek(51,16,true)
	take_loot(57,14)
	seek(52,16,true)
	seek(45,20,true)
	seek(33,13)
	seek(39,10,true)
	seek(50,9,true)
	seek(59,9,true)
	leave(Vector2i.RIGHT,zone(333),2,6)
	leave(Vector2i.LEFT,"6",59,9)
	seek(50,9,true)
	seek(39,10,true)
	seek(33,21,true)
	seek(44,28)
	seek(55,29)
	seek(55,41)
	seek(51,38,true)
	seek(51,39,true)
	cross(51,41,true)
	seek(51,48,true)
	take_loot(46,47 if late else 46)
	seek(51,51,true)
	cross(51,53,true)
	seek(51,55,true)
	seek(63,53,true)
	arrival(Vector2i.RIGHT,"driftveil",0,21,false)
	arrival(Vector2i.LEFT,"6",63,53,false)

func balance(x:int,y:int,dx:int,dy:int,n:int)->void:
	if not seek(x,y):return
	var d:=Vector2i(dx,dy)
	for i in n:
		var pos:Vector2i=world.player_pos+d
		if world.wild_tile_here() or not world.step(d):
			report("bad footing "+str(world.player_pos)+" to "+str(pos));return
		world.tick_walk(1.)
		var ph:Dictionary=world.map_data.physics
		if world.player_pos!=pos or world.wild_tile_here() or int(ph.phenomena[pos.y][pos.x])!=0 or ph.dark_grass[pos.y][pos.x]:
			report("walkway "+str(pos));return
		boards+=1
		steps+=1

func hillside(late:bool)->void:
	game._flags().u1_badge_6=true
	load_walk("7",Vector2i(21,63))
	if world._npc_at(Vector2i(49,13)).get("name","")!=("山道巡查员" if late else "黑连"):
		report("no party by stair")
	if not late and world._npc_at(Vector2i(50,12)).get("name","")!="阿戴克":report("no guest")
	seek(19,54)
	balance(19,53,0,-1,4)
	balance(19,49,-1,0,8)
	balance(11,49,0,-1,15)
	if not seek(12,43):return
	if not world.wild_tile_here():report("lost encounter at "+str(world.player_pos))
	house("7",6,37,343)
	seek(11,37)
	seek(16,29)
	balance(20,27,0,-1,7)
	balance(20,20,1,0,9)
	house("7",34,19,344)
	balance(45,21,1,0,2)
	balance(47,23,1,0,7)
	take_loot(59,20)
	balance(41,14,0,-1,7)
	balance(41,7,1,0,11)
	balance(52,7,0,-1,5)
	balance(52,2,-1,0,2)
	seek(48,0)
	if not issues.is_empty():return
	if not world.step(Vector2i.UP):report("no mountain approach");return
	world.tick_walk(1.)
	if world.map_data.id!=current or game._dialogs.is_empty():report("no mountain closure");return
	game._close_all_dialogs()
	denied+=1
	game._flags()["u2_champion" if late else "u1_surf"]=true
	world.refresh_story_actors(game._flags())
	if not world._npc_at(Vector2i(49,13)).is_empty() or not world._npc_at(Vector2i(50,12)).is_empty():
		report("stayed by stair")
	seek(48,0)
	arrival(Vector2i.UP,"twist",16,31,false)
	arrival(Vector2i.DOWN,"7",48,0,false)
	seek(41,14)
	seek(34,20)
	seek(20,27)
	seek(11,9)
	leave(Vector2i.UP,"celestial",15,27)
	leave(Vector2i.DOWN,"7",11,9)
	if late:take_loot(14,2)
	take_loot(9,22)
	seek(17,30)
	balance(11,34,0,1,15)
	balance(11,49,1,0,8)
	balance(19,49,0,1,4)
	seek(21,63)
	arrival(Vector2i.DOWN,"mistralton",53,32,false)
	arrival(Vector2i.UP,"7",21,63,false)

func port()->void:
	load_walk("virbank",Vector2i(2,11))
	cross(11,11,false)
	read_at(9,21,"up")
	seek(11,21)
	cross(11,11,true)
	take_loot(13,1)
	cross(11,11,true)
	seek(11,21,true)
	cross(11,11,false)

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_badge_3":true,"u1_badge_5":true,"u1_bridge":true,
		"u1_hm_3":true,"u1_ghetsis":true,"u2_started":late,"u2_charles":late,
		"u2_badge_5":late,"u2_pwt":late,"u2_frigate_port":late,"u2_surf":false},true)
	db.set_unova_era(era)
	field(late)
	if not issues.is_empty():return
	hillside(late)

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
	tour("bw")
	if issues.is_empty():tour("b2")
	if issues.is_empty():port()
	Save.clear_test_slot()
	if denied!=2 or visits!=8 or handoffs!=1 or decks!=11 or crossings!=11 or signs!=11 or restores!=14 or gathered!=10 or boards!=208:
		report("incomplete trip")
	print("UNOVA HIGHLANDS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" rooms=",visits," pickups=",gathered," decks=",decks," crossings=",crossings," signs=",signs,
		" saves=",restores," received=",handoffs," boards=",boards)
	quit(0 if issues.is_empty() else 1)
