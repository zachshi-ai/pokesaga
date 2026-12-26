extends "res://tools/test_sinnoh_theatre.gd"
## A detour down the east bank, a full crossing to the north pier, the
## one-way walk back before winning, then the badge return bridge.
const POOL:="pastoria_city_gym"
var pressed:={}
var states_checked:={}
var bridges:=0

func dry_run(x:int,y:int)->bool:
	if not issues.is_empty():return false
	var mask:=road()
	for row in world.map_data.platinum_gym.buttons:
		if row[0]==x and row[1]==y:continue
		var idx:int=int(row[1])*world.tile_size.x+int(row[0])
		mask[idx>>3]&=~(1<<(idx&7))
	return go(Vector2i(x,y),mask)

func verify(level:int)->void:
	if not issues.is_empty():return
	var spec:Dictionary=world.map_data.platinum_gym
	var field:Dictionary=world.map_data.hoenn_art.gym_floor
	var phase:=Gym.floor_phase(world)
	var after:bool=game._flags().get("s_badge_5",false)
	if phase!=level+(3 if after else 0):report("water indicator "+str(phase))
	if phase!=field.start and not marks().has("phase_%d"%phase):report("stale walkway")
	if world.is_blocked(world.player_pos) or world.surfing:report("wet arrival")
	states_checked[phase]=true
	for t in spec.classes:
		var open:bool=int(t[2])==level or (after and spec.return_lane.has([t[0],t[1]]))
		var pos:=vec(t)
		if world.blocked_by_terrain(pos)==open or world.can_enter(pos,U)!=open:report("deck "+str(t)+" at "+str(phase))
		bridges+=1
	for t in [Vector2i(4,14),Vector2i(6,17),Vector2i(12,7),Vector2i(16,25),Vector2i(14,32)]:
		if world.can_enter(t,U):report("water walking "+str(t))

func pedal(x:int,y:int,wanted:int)->void:
	if not dry_run(x,y):return
	pressed[Vector2i(x,y)]=true
	verify(wanted)
	if not issues.is_empty():return
	game._persist()
	var old:Vector2i=world.player_pos
	game._restore_from_save()
	world.finish_walk()
	game._close_all_dialogs()
	if world.map_data.id!=current or world.player_pos!=old:report("load after button "+str(old)+" -> "+str(world.player_pos))
	verify(wanted)
	restored+=1

func to_captain()->void:
	pedal(3,34,0)
	pedal(10,30,1)
	pedal(9,24,2)
	pedal(19,22,0)
	pedal(19,13,1)
	pedal(17,9,1)
	pedal(9,14,0)
	pedal(3,6,2)
	dry_run(13,5)

func pool()->void:
	load_start("pastoria",13,28)
	crossing(U,POOL,13,42)
	verify(1)
	if not use_at(15,41):return
	expect_message()
	if not dry_run(1,33):return
	if world.can_step(U):report("up the spillway")
	pedal(3,34,0)
	pedal(10,30,1)
	pedal(9,24,2)
	pedal(19,24,1)
	pedal(23,31,0)
	dry_run(10,35)
	to_captain()
	if not dry_run(1,6) or not dry_run(1,33):return
	if world.can_step(U):report("climbed return")
	dry_run(13,42)
	to_captain()
	if not use_at(13,5):return
	check_scene("s_badge_5",true)
	verify(2)
	for y in range(6,43):
		if not dry_run(13,y):return
	# The return remains open after a later change of level too.
	pedal(3,34,0)
	pedal(10,30,1)
	pedal(9,24,2)
	pedal(19,24,1)
	pedal(23,31,0)
	dry_run(13,5)
	dry_run(13,42)
	crossing(D,"pastoria",13,28)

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
	game.save_data.party=members.compact([members.make(405,93,[85,435,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_mine":true,"s_poketch":true,"s_coronet_cyrus":true,"s_fantina_ready":true},true)
	game._flags().merge({"s_dex_recovered":true,"s_rival_pastoria":true},true)
	pool()
	if issues.is_empty() and [states_checked.size(),pressed.size(),bosses,restored]!=[6,10,1,26]:report("missing stage")
	print("PASTORIA POOL ","PASS" if issues.is_empty() else "FAIL"," crossings=",transitions,
		" phases=",states_checked.size()," controls=",pressed.size()," checked=",bridges,
		" restores=",restored," bosses=",bosses," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
