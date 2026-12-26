extends "res://tools/test_sinnoh_mines.gd"
## Cross all three hoists in both directions. A full party tests the delayed
## egg hand-off after the actual tag battle and a reload on the catwalk.
var rides:=0
var turns:=0
var delays:=0

func hoist(x:int,y:int,d:Vector2i,reload:=false)->void:
	if not seek(x,y):return
	var p:=Vector2i(x,y)
	if world.auto_step_dir()!=Vector2i.ZERO or not world.step(d):
		report("no boarding at "+str(p))
		return
	for i in 3:
		world.tick_walk(0.08)
		var cars:Array=world.find_children("OreLift","Node2D",true,false).filter(func(n):return not n.get_parent().is_queued_for_deletion())
		var car=cars.back() if cars.size()==1 else null
		if car==null or world.frame_col!=0:report("lift not moving");return
		car._process(0.08)
		if i>0 and absf(car.position.y-world.render_pos.y*16)>1:report("rider off car")
		world.tick_walk(1.0)
		if i==1 and reload:
			if not game._persist():report("lift save")
			game._restore_from_save()
			game._close_all_dialogs()
			world.finish_walk()
			if world.player_pos!=p+d*2:report("bad lift reload")
		var auto:Vector2i=world.auto_step_dir()
		if auto!=d or world.step(R) or world.step(-d) or not world.step(auto):
			report("lift direction "+str(world.player_pos)+" "+str(auto))
			return
	world.tick_walk(1.0)
	if world.auto_step_dir()!=Vector2i.ZERO or world.player_pos!=p+d*4:report("overshot landing")
	rides+=1

func arrive()->void:
	load_start("iron_island",4,22)
	take(18,23,D,"STAR_PIECE",true)
	if not seek(21,11):return
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	if not game._flags().get("s_hm_4",false) or not world._npc_at(Vector2i(21,10)).is_empty():report("did not meet at the gate")
	leave(21,9,U,"iron_island_1f",6,8)
	leave(4,3,L,"iron_island_b1f_left_room",15,3)
	take(5,7,U,"PROTECTOR")
	take(7,9,U,"YELLOW_SHARD")
	leave(15,3,R,"iron_island_1f",4,3)
	leave(8,3,R,"iron_island_b1f_right_room",2,3)
	take(3,17,L,"ESCAPE_ROPE")
	take(21,14,D,"MAX_REPEL")
	take(11,8,D,"STAR_PIECE",true)
	take(7,20,D,"REVIVE")
	hoist(10,21,D,true)
	hoist(12,25,U)
	hoist(11,21,D)
	leave(16,26,R,"iron_island_b2f_right_room",2,3)
	take(15,2,R,"ELIXIR")
	take(7,18,U,"TM23")
	take(12,18,U,"STAR_PIECE",true)
	leave(2,3,L,"iron_island_b1f_right_room",16,26)

func meet(d:Vector2i,y:int)->void:
	if not seek(36 if d==L else 35,y):return
	if not world.step(d):report("partner approach")
	world.tick_walk(1.)
	Side.step(game)
	game._close_all_dialogs()
	var following:bool=game._flags().get("s_riley_joined",false)
	if following!=(d==L) or world._npc_at(Vector2i(34,3)).is_empty()!=following:
		report("wrong partner "+str(world.player_pos)+" "+str(following))

func partners()->void:
	leave(6,26,L,"iron_island_b2f_left_room",38,3)
	meet(L,3)
	meet(R,3)
	leave(38,3,R,"iron_island_b1f_right_room",6,26)
	leave(6,26,L,"iron_island_b2f_left_room",38,3)
	meet(L,2)
	take(10,3,L,"DUSK_BALL")
	take(1,22,D,"MAGNET")
	take(5,17,U,"MAX_POTION")
	take(17,20,U,"RED_SHARD")
	take(38,14,D,"ULTRA_BALL")
	take(33,40,L,"IRON_PLATE",true)
	take(29,28,D,"STAR_PIECE",true)
	take(15,31,L,"STAR_PIECE",true)
	take(21,37,D,"HP_UP")
	for x in [18,19,20]:
		if not seek(x,42):return
		if world.can_step(D) or world.step(D):report("unprotected lift")
		game._move("down")
		if game._dialogs.is_empty():report("silent barrier")
		game._close_all_dialogs()
	if not seek(22,41):return
	game._move("left")
	world.tick_walk(1.0)
	var ui=game.active_battle
	if not is_instance_valid(ui) or not ui.get("companion") or ui.battle.groups.b!=["first","second"]:
		report("missing tag battle")
		return
	if ui.battle.team_a[-1].species_id!=448:report("missing ally")
	for i in 1600:
		if ui.is_queued_for_deletion() or game.active_battle==null:break
		if ui.state=="menu":
			ui._on_command_kind("fight")
			ui._on_move(0)
			turns+=1
		else:ui._process(2.0)
	game._close_all_dialogs()
	if not game._flags().get("s_iron_won",false) or game._flags().get("s_riolu",false):report("no delayed egg")
	if not world._npc_at(Vector2i(19,40)).is_empty():report("grunt stayed")
	if Side.script_of(world._npc_at(Vector2i(19,41)))!="IronIslandB2FLeftRoom_Riley":report("Riley not waiting")
	hoist(19,42,D)
	hoist(20,46,U)
	if not seek(20,41):return
	game._persist()
	game._restore_from_save()
	game._close_all_dialogs()
	world.finish_walk()
	for count in [12,11]:
		if count==11:game.save_data.party[11]={}
		world.facing="left"
		game._on_action()
		game._close_all_dialogs()
		if game._flags().get("s_riolu",false)!=(count==11):report("egg for party "+str(count))
		delays+=1
	if not world._npc_at(Vector2i(19,41)).is_empty() or Side.egg_count(game.save_data)!=1:report("handover incomplete")
	hoist(18,42,D)
	leave(14,48,L,"iron_island_b3f",14,15)
	hoist(9,13,U)
	hoist(10,9,D)
	hoist(8,13,U)
	take(14,8,U,"SHINY_STONE")
	leave(2,5,L,"iron_island",7,9)
	seek(6,10)
	jump(D,6,12)
	seek(7,14)
	jump(D,7,16)
	seek(4,22)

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
	var team:=[]
	for i in members.MAX_SIZE:team.append(members.make(392,88,[53,89,370,14]))
	game.save_data.party=members.compact(team)
	game._flags().s_surf=true
	arrive()
	partners()
	if turns<1 or rides!=9 or finds!=20 or delays!=2 or transitions!=11:report("unfinished")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("IRON LIFTS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," lifts=",rides," battle=",turns,
		" handovers=",delays," items=",finds," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
