extends "res://tools/test_stark_summit.gd"
## Entrances facing Route 211. Test the roadblock before the incident,
## the circuit after it and the underwater fishing grid with real rods.
const School=preload("res://core/platinum_lake.gd")
var casts:=0
var bites:=0
var catchable:=0
const HALL:="mt_coronet_1f_north_room_1"
const LAKE:="mt_coronet_b1f"

func missed_bay()->void:
	# Deliberately overshoot the side opening and save facing the wall.
	for y in range(31,22,-1):press_rock(29,y,U)
	reload_at(29,22,Vector2i(29,21))
	if not issues.is_empty():return
	world.facing="up"
	game._on_action()
	for b in game.menu_layer.get_child(-1).find_children("*","Button",true,false):
		if b.text.begins_with("复位巨石"):
			b.pressed.emit()
			if world.player_pos!=Vector2i(29,31) or world.object_at(Vector2i(29,30)).get("kind")!="boulder":
				report("wrong retry bay "+str(world.player_pos))
			if Save.load_game().has("sinnoh_pushes"):report("stale rock after retry")
			return
	report("no recovery option")

func hall()->void:
	load_start("211",28,20)
	game._flags().s_verity_mars=false
	crossing(R,HALL,2,41)
	take(3,41,R,"ENERGYPOWDER",true)
	smash(9,36,R)
	take(12,36,D,"ICE_HEAL")
	take(14,38,R,"STARDUST",true)
	for y in [35,34,33]:press_rock(15,y,U)
	take(3,31,L,"TM69")
	seek(7,33)
	jump(D,7,35)
	press_rock(17,39,R)
	press_rock(18,39,R)
	take(28,42,D,"ESCAPE_ROPE")
	smash(22,41,L)
	leave(29,35,R,"route_211_east",3,15)
	crossing(L,HALL,29,35)
	take(24,35,L,"STAR_PIECE",true)
	missed_bay()
	for y in [31,30,29]:press_rock(29,y,U)
	smash(27,27,L)
	smash(26,26,L)
	smash(23,26,L)
	take(15,26,L,"RARE_CANDY")
	smash(24,10,U)
	take(15,9,L,"RED_SHARD",true)
	actor(14,10,"LOCALID_GRUNT_M_1")
	actor(14,11,"LOCALID_GRUNT_M_2")
	seek(15,10)
	if not issues.is_empty():return
	if world.can_step(L):report("unprotected northern path")
	world.facing="left"
	game._on_action()
	if game._dialogs.is_empty():report("silent guard")
	game._close_all_dialogs()
	Side.change(game,"s_verity_mars")
	for y in [10,11]:actor(14,y)
	leave(11,10,L,LAKE,8,60)

func lake()->void:
	smash(4,60,L)
	take(3,60,L,"ULTRA_BALL")
	take(2,60,D,"GREEN_SHARD",true)
	smash(3,57,R)
	smash(3,43,R)
	smash(3,15,R)
	take(12,12,U,"STAR_PIECE",true)
	press_rock(17,13,U,false)
	press_rock(16,12,R)
	take(17,12,U,"REVIVE")
	smash(12,17,R)
	take(25,17,R,"MAX_ELIXIR")
	smash(24,13,R)
	smash(27,14,R)
	smash(29,14,D)
	smash(29,29,D)
	take(29,31,D,"FULL_RESTORE")
	seek(21,36,true)
	take(21,36,R,"LIGHT_CLAY")
	seek(8,29,true)
	smash(8,28,L)
	take(7,28,U,"BLUE_SHARD",true)
	smash(7,35,U)
	smash(8,45,L)
	smash(5,31,U)
	press_rock(5,27,U)
	press_rock(5,26,U)
	smash(6,24,U)
	take(6,19,U,"SOFT_SAND")
	smash(6,25,R)
	smash(3,4,L)
	take(6,4,U,"RARE_CANDY",true)
	leave(8,3,R,"mt_coronet_1f_north_room_2",10,27)
	take(14,18,U,"YELLOW_SHARD",true)
	leave(2,18,L,"216",87,19)
	crossing(R,"mt_coronet_1f_north_room_2",2,18)
	leave(10,27,L,LAKE,8,3)

func fish()->void:
	if not issues.is_empty():return
	School.clock=func():return "2026-12-17"
	game.save_data.js_trainer_id=2405
	game.rng.seed=5821
	var water:=School.waters(world.map_data)
	var day:=School.schools(world.map_data,2405,"2026-12-17")
	if water.size()!=528 or day.size()!=4 or day==School.schools(world.map_data,2405,"2026-12-18"):report("daily set");return
	if world.weather!="fog":report("missing lake mist")
	Side.clear_fog(game)
	game._close_all_dialogs()
	if world.weather!="":report("defog did not clear")
	for cell in water:
		var beside:=false
		for d in [L,D,U,R]:
			if world.is_water(cell+d) and not world.is_blocked(cell+d):beside=true
		if world.is_blocked(cell) or not beside:report("blocked fishing cell "+str(cell));return
		if cell not in day and School.species(game,cell,129)!=129:report("rare fish outside the four pools");return
		catchable+=1
	game._give_item("神奥破旧钓竿",1,"key")
	for i in 4:
		var cell:Vector2i=day[i]
		if water.find(cell)/132!=i:report("wrong quadrant")
		var direction:=R
		for d in [L,D,U,R]:
			if world.is_water(cell-d) and not world.is_blocked(cell-d):
				direction=d
				break
		if not seek(cell.x-direction.x,cell.y-direction.y,true):return
		if not world.surfing:report("ashore on lake")
		if i==1:
			game._persist()
			game._restore_from_save()
			game._close_all_dialogs()
			world.finish_walk()
			if not world.surfing or day!=School.schools(world.map_data,int(game.save_data.js_trainer_id),School.clock.call()):report("rerolled after save")
		var rod:String="神奥"+game.RODS[i%3]
		if game._bag_count(rod)<1:game._give_item(rod,1,"key")
		var ordinary:=0
		var special:=0
		for attempt in 24:
			world.facing=DIR[direction]
			if i==0:game._on_action()
			else:game._use_bag_item(rod)
			var ui=game.active_battle
			if not is_instance_valid(ui) or not ui.battle.fishing_encounter:report("rod failed "+rod+" "+str(cell));return
			casts+=1
			if ui.battle.cur_b().species_id==349:
				bites+=1
				special+=1
			else:ordinary+=1
			ui.finished.emit("fled")
			await process_frame
			game._close_all_dialogs()
			if ordinary>0 and special>0:break
		if ordinary==0 or special==0:report("missing fish at "+str(cell))
	School.clock=Callable()
	if not seek(8,60,true):return
	leave(8,60,R,HALL,11,10)
	seek(28,25)
	press_rock(29,29,D)
	seek(22,36)
	jump(D,22,38)
	for x in range(19,14,-1):press_rock(x,39,L)
	smash(11,36,L)
	leave(2,41,L,"211",28,20)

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
	game._flags().merge({"s_verity_mars":true,"s_waterfall":true,"s_bike":true,"s_surf":true},true)
	for i in range(1,9):
		game._flags()["s_badge_"+str(i)]=true
		game._flags()["s_hm_"+str(i)]=true
	game._give_item("自行车",1,"key")
	hall()
	lake()
	await fish()
	if finds!=19 or catchable!=528 or bites<4:report("incomplete northern pass")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("CORONET LAKE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," casts=",casts," rare=",bites," cells=",catchable,
		" rocks=",rocks," pushes=",shoves," items=",finds," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
