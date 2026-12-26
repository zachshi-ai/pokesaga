extends "res://tools/test_snowpoint_floor.gd"
## Enter the pass from 203. Use each HM at an actual obstacle, ride both
## ways and return by the underground lake, then cross town to the mine.
const U=Vector2i.UP
const D=Vector2i.DOWN
const R=Vector2i.RIGHT
const L=Vector2i.LEFT
var rocks:=0

func smash(x:int,y:int,d:Vector2i,allowed:=true)->void:
	if not seek(x,y):return
	var pt:=Vector2i(x,y)+d
	if world.object_at(pt).get("kind")!="rock":
		report("no rock at "+str(pt))
		return
	world.facing=DIR[d]
	game._on_action()
	game._close_all_dialogs()
	if world.can_step(d)!=allowed:report("rock check at "+str(pt))
	if allowed:rocks+=1

func vault(x:int,y:int,target:int)->void:
	if not seek(x,y):return
	world.bike=false
	var start:=Vector2i(x,y)
	var d:Vector2i=L if target<x else R
	if world.can_step(d) or world.step(d):report("walked over ramp")
	game._toggle_bike()
	game._move(DIR[d])
	if not world.jumping or world.player_pos!=Vector2i(target,y):
		report("ramp at "+str(start)+" landed "+str(world.player_pos))
		return
	world.tick_walk(1.0)
	world.bike=false
	pads+=1

func pass_under()->void:
	load_start("203",54,13)
	crossing(R,"gate",4,22)
	if not seek(7,21):return
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	if not game._flags().get("s_hm_6",false):report("no Rock Smash")
	smash(11,12,U,false)
	game._flags().s_badge_1=true
	smash(11,12,U)
	leave(20,5,R,"oreburgh_gate_b1f",48,4)
	smash(52,10,R)
	smash(55,9,U)
	seek(58,8)
	jump(D,58,10)
	take(58,12,L,"TM70")
	seek(57,13)
	jump(D,57,15)
	seek(51,19)
	for x in [47,43,39]:smash(x+1,13,L)
	seek(36,13)
	take(40,11,R,"BIG_PEARL")
	seek(40,11)
	jump(D,40,13)
	vault(36,11,32)
	vault(26,11,24)
	take(23,11,U,"TM31")
	vault(24,11,26)
	vault(32,11,36)
	seek(13,19,true)
	press_rock(9,19,L,false)
	game._flags().s_badge_6=true
	press_rock(9,19,L)
	press_rock(8,19,L)
	take(7,20,D,"EARTH_PLATE")
	smash(9,13,U)
	press_rock(7,12,R)
	reload_at(8,12,Vector2i(9,12))
	press_rock(8,12,R)
	take(8,10,U,"TM01")
	seek(51,19,true)
	leave(48,4,L,"gate",20,5)
	if not world.object_at(Vector2i(11,11)).is_empty():smash(11,10,D)
	leave(27,22,R,"oreburgh",2,13)

func dig()->void:
	leave(46,59,D,"mine",12,1)
	take(18,4,R,"POKE_BALL")
	leave(11,21,D,"oreburgh_mine_b2f",15,1)
	seek(3,18)
	jump(D,3,20)
	take(5,28,L,"ESCAPE_ROPE")
	seek(18,29)
	take(27,24,L,"POTION")
	leave(15,1,U,"mine",12,21)
	leave(13,1,U,"oreburgh",47,59)

func fault()->void:
	load_start("204",11,1)
	crossing(U,"ravaged_path",19,50)
	take(21,44,R,"POTION")
	smash(18,40,L)
	take(7,39,U,"TM39")
	seek(28,6,true)
	take(28,6,U,"TM03")
	seek(7,26,true)
	smash(4,22,L)
	smash(4,14,U)
	smash(4,12,L)
	smash(4,8,R)
	smash(13,11,D)
	smash(13,12,D)
	take(17,12,U,"LUCK_INCENSE")
	smash(12,11,D)
	smash(12,12,D)
	smash(12,13,L)
	seek(10,15)
	jump(D,10,17)
	seek(11,22)
	jump(D,11,24)
	seek(9,37,true)
	smash(22,44,R)
	leave(28,44,D,"route_204_north",20,26)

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
	game.save_data.party=members.compact([members.make(400,60,[249,70,57])])
	game._flags().merge({"s_poketch":true,"s_jubilife_grunts":true,"s_bike":true,"s_hm_4":true,"s_hm_3":true,"s_surf":true,"s_badge_5":true},true)
	game._give_item("自行车",1,"key")
	pass_under()
	dig()
	fault()
	if pads!=4 or finds!=12 or transitions!=10 or shoves!=4 or rocks<15:report("unfinished")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("MINES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," surf=",afloat," rocks=",rocks," drops=",hops,
		" ramps=",pads," pushes=",shoves," items=",finds," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
