extends "res://tools/test_sinnoh_elevators.gd"
## Two continuous visits. Start each exterior with its local badges and
## field moves, fight the officers and operate the locks via the game UI.
const U:=Vector2i.UP
const D:=Vector2i.DOWN
const L:=Vector2i.LEFT
const R:=Vector2i.RIGHT
const ET:="team_galactic_eterna_building_"
const WH:="veilstone_city_galactic_warehouse"
const H:="galactic_hq_"
var locks:=0
var sleepers:=0
var bosses:=0
var checkpoints:=0
var grunts:=0
var transfers:={}

func present(x:int,y:int,id:String)->void:
	if not issues.is_empty():return
	var who:String=world._npc_at(Vector2i(x,y)).get("local_id","")
	var want:="" if id.is_empty() else "LOCALID_"+id
	if who!=want:report("at "+str(Vector2i(x,y))+" expected "+want+" got "+who)

func crossing(d:Vector2i,name:String,x:int,y:int)->void:
	if not issues.is_empty():return
	var pos:Vector2i=world.player_pos
	var pad:Dictionary=world.warp_at(pos+d)
	if pad.get("trigger","")=="step":transfers[current+str(pos+d)]=true
	super.crossing(d,name,x,y)

func check_scene(key:String,fight:=false)->void:
	if not issues.is_empty():return
	game._close_all_dialogs()
	if fight:
		var ui=game.active_battle
		if not is_instance_valid(ui):report("no challenge "+key+" "+str(world.player_pos));return
		for i in 1800:
			if ui.is_queued_for_deletion() or game.active_battle==null:break
			if ui.state=="menu":
				ui._on_command_kind("fight")
				ui._on_move(0)
			else:ui._process(2.0)
		game._close_all_dialogs()
		bosses+=1
	if not game._flags().get(key,false) or not Save.load_game().flags.get(key,false):
		report("no flag "+key+" at "+str(world.player_pos)+" "+speaker)
	checkpoints+=1

func shutter(x:int,y:int,lock:="",direction:="up")->void:
	if not issues.is_empty():return
	var stand:=y+(1 if direction=="up" else -1)
	for side in [0,1]:
		var tile:=Vector2i(x+side,y)
		var actor:Dictionary=world._npc_at(tile)
		if not world.is_blocked(tile) or actor.get("field_prop","")!=("shutter_w" if side==0 else "shutter_e"):
			report("no leaf "+str(tile))
	if not use_at(x+1,stand,direction):return
	if lock=="":
		expect_message()
		for side in [0,1]:
			if not world.is_blocked(Vector2i(x+side,y)):report("premature unlock")
		return
	check_scene(lock)
	for side in [0,1]:
		if world.is_blocked(Vector2i(x+side,y)):report("unreleased lock "+lock)
	locks+=1

func eterna()->void:
	load_start("eterna",17,8)
	crossing(U,ET+"1f",11,15)
	present(1,5,"WALL_BLOCKING_ROTOMS_ROOM")
	if not use_at(1,6):return
	expect_message()
	if world.can_step(U):report("early entry")
	leave(14,6,L,ET+"2f",3,3)
	take(3,11,D,"X_SPEED")
	leave(3,3,R,ET+"1f",14,6)
	leave(20,6,L,ET+"2f",8,3)
	leave(20,3,L,ET+"3f",8,3)
	take(9,8,R,"X_SPECIAL")
	leave(8,3,R,ET+"2f",20,3)
	leave(14,3,L,ET+"3f",2,3)
	leave(20,3,L,ET+"4f",8,3)
	take(8,5,D,"BLUE_SHARD")
	take(9,5,D,"REVIVE")
	leave(8,3,R,ET+"3f",20,3)
	leave(14,3,L,ET+"4f",3,3)
	present(13,5,"CLEFAIRY")
	present(15,5,"BUNEARY")
	present(14,9,"POKEFAN_M")
	if not use_at(14,7):return
	check_scene("s_jupiter",true)
	for p in [[13,5],[14,6],[15,5],[14,9]]:present(p[0],p[1],"")
	take(21,6,U,"UPGRADE")
	leave(3,3,R,ET+"3f",14,3)
	leave(2,3,R,ET+"2f",14,3)
	leave(8,3,R,ET+"1f",20,6)
	present(14,15,"")
	leave(11,15,D,"eterna",17,8)
	load_start("eterna_city_mart",3,11)
	if not use_at(4,8) or not push("秘密钥匙"):return
	expect_message()
	if not game._flags().get("s_secret_key",false) or game._bag_count("秘密钥匙")!=1:report("missing key")
	leave(3,11,D,"eterna",21,37)
	if not use_at(17,10):return
	game._close_all_dialogs()
	leave(17,8,U,ET+"1f",11,15)
	present(1,5,"")
	leave(2,2,U,"rotoms_room",7,11)
	seek(4,7)
	leave(7,11,D,ET+"1f",2,2)
	leave(11,15,D,"eterna",17,8)

func warehouse()->void:
	if not issues.is_empty():return
	game._flags().merge({"s_solaceon":true,"s_dex_recovered":true})
	load_start("veilstone",29,15)
	crossing(U,WH,8,11)
	shutter(8,7)
	if not use_at(13,9):return
	check_scene("s_fly")
	leave(8,11,D,"veilstone",29,15)
	game._flags().s_storage=true
	crossing(U,WH,8,11)
	present(9,9,"LOOKER")
	if not seek(8,9):return
	game._move("up")
	world.tick_walk(1.)
	check_scene("s_warehouse_open")
	for p in [[8,7],[9,7],[9,9]]:present(p[0],p[1],"")
	take(8,4,L,"DUSK_STONE")
	leave(13,3,R,H+"b2f",3,16)
	shutter(14,8,"","down")
	take(62,4,U,"ZINC")
	leave(81,3,R,H+"b1f",3,7)
	leave(11,3,R,H+"1f",46,3)
	leave(41,4,U,H+"1f",52,21)
	take(52,15,U,"TM49")
	leave(51,21,R,H+"1f",41,3)
	leave(39,4,U,H+"1f",32,3)
	leave(35,8,R,H+"1f",1,8)
	leave(4,3,R,H+"2f",7,3)
	leave(12,3,R,H+"3f",15,3)
	take(2,17,D,"RARE_CANDY",true)
	shutter(27,19)
	leave(15,3,L,H+"2f",12,3)
	leave(1,4,U,H+"2f",17,5)
	leave(24,3,R,H+"1f",27,3)
	take(16,5,D,"DUBIOUS_DISC")
	leave(11,3,L,H+"b2f",50,3)
	take(29,10,D,"TM36")
	if not use_at(20,6):return
	check_scene("s_galactic_key")
	if game._bag_count("银河队钥匙")!=1:report("key not in bag")
	shutter(14,8,"s_hq_lock_b2f")
	# Use the new shortcut; go back for the optional locked lab.
	leave(50,3,R,H+"1f",11,3)
	leave(27,3,L,H+"2f",24,3)
	leave(18,5,L,H+"2f",1,3)
	leave(12,3,R,H+"3f",15,3)
	shutter(27,19,"s_hq_lock_3f")
	take(35,12,R,"TM21")
	leave(15,3,L,H+"2f",12,3)
	leave(7,3,L,H+"1f",4,3)
	leave(2,8,L,H+"1f",36,8)
	leave(33,3,L,H+"1f",39,3)
	leave(46,3,L,H+"b1f",11,3)
	leave(3,7,L,H+"b2f",81,3)
	leave(3,16,L,WH,13,3)
	leave(8,11,D,"veilstone",29,15)


func bunk(x:int)->void:
	if not issues.is_empty():return
	game.save_data.party[0].hp=1
	if not use_at(x,6):return
	if game._dialogs.is_empty() or not game._dialogs[-1].ask_mode:report("bed not usable "+feature);return
	game._dialogs[-1]._pick(true)
	game._close_all_dialogs()
	var mon:Dictionary=game.save_data.party[0]
	if int(mon.hp)!=int(mon.max_hp):report("did not rest")
	sleepers+=1

func assembly()->void:
	if not issues.is_empty():return
	leave(42,14,U,H+"1f",8,22)
	shutter(22,18,"s_hq_entrance")
	leave(19,14,L,H+"2f",10,11)
	leave(45,21,D,H+"2f",1,22)
	leave(17,20,R,H+"2f",52,12)
	take(48,20,D,"MAX_REVIVE")
	leave(51,12,R,H+"2f",18,20)
	leave(2,22,L,H+"2f",45,22)
	leave(44,12,R,H+"2f",1,14)
	take(3,12,U,"GREEN_SHARD")
	take(1,13,U,"MAX_POTION",true)
	leave(1,13,D,H+"2f",45,12)
	leave(30,13,L,H+"hall",24,6)
	if not issues.is_empty():return
	var crowd:={}
	for n in world.npcs:
		var p:=vec(n.at)
		if crowd.has(p) or world.blocked_by_terrain(p):report("stacked at "+str(p))
		crowd[p]=true
		if "GRUNT" in n.local_id:
			grunts+=1
			if n.facing!="up" or not n.platinum_gfx in ["OBJ_EVENT_GFX_GRUNT_M","OBJ_EVENT_GFX_GRUNT_F"]:report("wrong facing")
	if grunts!=34:report("crowd "+str(grunts))
	present(13,5,"CYRUS")
	present(19,12,"LOOKER")
	if not seek(21,13):return
	game._move("left")
	world.tick_walk(1.)
	check_scene("s_speech")
	for p in crowd:present(p.x,p.y,"")
	if not seek(17,4):return
	if not world.step(U):report("stage transfer missing")
	world.tick_walk(1.)
	world.finish_walk()
	if not world.map_data.id.ends_with("_hall"):report("shortcut to office before unlock")
	game._close_all_dialogs()
	leave(24,7,U,H+"2f",29,13)
	leave(30,13,L,H+"hall",24,6)
	leave(2,12,L,H+"2f",52,6)
	leave(51,6,R,H+"hall",1,12)
	leave(2,12,L,H+"2f",52,6)
	take(44,6,U,"POKE_DOLL",true)
	bunk(44)
	bunk(40)
	leave(50,3,L,H+"3f",47,3)
	take(21,13,D,"NUGGET",true)
	leave(17,12,U,H+"3f",52,12)
	take(50,20,D,"MAX_ELIXIR")
	take(39,22,U,"ELIXIR",true)
	leave(51,12,R,H+"3f",17,11)
	leave(19,12,U,H+"3f",32,22)
	take(37,20,R,"PROTEIN")
	leave(33,22,L,H+"3f",19,11)
	leave(16,13,L,H+"3f",6,14)
	leave(7,14,L,H+"3f",15,13)
	leave(16,13,L,H+"3f",6,14)
	leave(10,11,R,H+"4f",3,15)

func office()->void:
	shutter(8,14,"s_hq_office")
	if not seek(8,12):return
	game._move("up")
	world.tick_walk(1.)
	check_scene("s_hq_cyrus",true)
	present(8,8,"")
	take(20,6,D,"RAZOR_CLAW",true)
	leave(8,4,U,H+"hall",17,4)
	leave(17,4,U,H+"4f",8,3)
	leave(22,4,U,H+"laboratory",1,11)
	take(6,9,U,"FULL_RESTORE")
	leave(36,2,U,H+"control_room",8,13)
	present(8,6,"SATURN")
	present(7,6,"CHARON")
	present(2,4,"MESPRIT")
	present(14,4,"AZELF")
	present(8,10,"UXIE")
	if not use_at(8,7):return
	check_scene("s_hq_saturn",true)
	if not use_at(8,6):return
	check_scene("s_lakes_freed")
	for p in [[8,6],[7,6],[2,4],[14,4],[8,10]]:present(p[0],p[1],"")
	leave(8,13,D,H+"laboratory",36,2)
	leave(2,11,L,H+"4f",22,3)
	leave(20,17,R,H+"1f",41,14)
	leave(41,15,U,H+"4f",21,17)
	leave(20,17,R,H+"1f",41,14)
	take(44,21,R,"PP_UP",true)
	leave(42,22,D,"veilstone",48,14)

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
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,15]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_waterfall":true,"s_bike":true,"s_surf":true},true)
	for i in range(1,9):
		game._flags()["s_badge_"+str(i)]=true
		game._flags()["s_hm_"+str(i)]=true
	game._give_item("自行车",1,"key")
	game._flags().merge({"s_cut":true,"s_dex":true,"s_forest_exit":true},true)
	eterna()
	warehouse()
	assembly()
	office()
	if issues.is_empty() and [locks,bosses,sleepers,finds,transfers.size()]!=[4,3,2,23,30]:report("missing equipment")
	print("SINNOH HQ ","PASS" if issues.is_empty() else "FAIL"," crossings=",transitions," calls=",calls," finds=",finds,
		" beds=",sleepers," doors=",locks," scenes=",checkpoints," bosses=",bosses," audience=",grunts,
		" pads=",transfers.size()," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
