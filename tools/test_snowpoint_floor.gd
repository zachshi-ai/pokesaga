extends "res://tools/test_sinnoh_ruins.gd"
## Both approaches to the temple, the local HM check, mid-push save,
## braking against a movable boulder, and every slide back to town.
var shoves:=0
var sheets:=0
var locked:=0

func press_step(d:Vector2i)->bool:
	var continuing:Vector2i=world.auto_step_dir()
	if world.is_ice(world.player_pos) and continuing!=Vector2i.ZERO:
		if continuing!=d or world.step(Vector2i(-d.y,d.x)):
			report("steered on ice at "+str(world.player_pos))
			return false
		sheets+=1
	return super.press_step(d)

func press_rock(x:int,y:int,d:Vector2i,can_move:=true)->void:
	if not seek(x,y):return
	var start:=Vector2i(x,y)+d
	var target:=start+d
	if world.object_at(start).get("kind")!="boulder":report("no boulder at "+str(start))
	world.facing=DIR[d]
	game._on_action()
	game._close_all_dialogs()
	if can_move:
		if world.object_at(target).get("kind")!="boulder" or not world.object_at(start).is_empty():report("push failed "+str(target))
		shoves+=1
	elif world.object_at(start).get("kind")!="boulder":
		report("premature strength")

func reload_at(x:int,y:int,rock:Vector2i)->void:
	if not seek(x,y):return
	if not game._persist() or not Save.load_game().has("sinnoh_pushes"):report("push not stored")
	game._restore_from_save()
	game._close_all_dialogs()
	world.finish_walk()
	if world.player_pos!=Vector2i(x,y) or world._blocked_by_object(world.player_pos) or world.object_at(rock).get("kind")!="boulder":
		report("lost push at "+str(world.player_pos))

func solve()->void:
	press_rock(5,18,Vector2i.UP,false)
	game._flags().s_badge_6=true
	press_rock(5,18,Vector2i.UP)
	reload_at(5,17,Vector2i(5,16))
	press_rock(4,16,Vector2i.RIGHT)
	press_rock(5,16,Vector2i.RIGHT)
	reload_at(6,16,Vector2i(7,16))
	seek(7,19)
	seek(7,17)
	take(10,18,Vector2i.RIGHT,"FULL_HEAL")
	leave(14,3,Vector2i.LEFT,"snowpoint_temple_b5f",8,3)
	if game._persist() and Save.load_game().has("sinnoh_pushes"):report("stale positions")
	if not seek(11,13):return
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty() or is_instance_valid(game.active_battle):report("missing giant requirement")
	game._close_all_dialogs()

func blocked(x:int)->void:
	if not issues.is_empty():return
	if not world.step(Vector2i.UP):report("missing temple door")
	world.tick_walk(1.)
	world.finish_walk()
	if world.map_data.id!="sinnoh_snowpoint" or game._dialogs.is_empty() or world.is_blocked(world.player_pos):report("guard did not turn back player at "+str(x))
	game._close_all_dialogs()
	locked+=1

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
	game._flags().merge({"s_started":true,"s_verity_mars":true,"s_hm_4":true},true)
	world.taken=game._flags()
	var members:=load("res://core/party.gd")
	game.save_data.party=members.compact([members.make(400,60,[70])])
	game.save_data.js_repel=1000
	load_start("snowpoint",15,5)
	blocked(15)
	game._flags().s_champion=true
	load_start("snowpoint",14,5)
	blocked(14)
	game._flags().s_national_dex=true
	load_start("snowpoint",14,5)
	crossing(Vector2i.UP,"temple",8,13)
	leave(14,3,Vector2i.LEFT,"snowpoint_temple_b1f",4,3)
	take(11,13,Vector2i.RIGHT,"CALCIUM")
	leave(14,3,Vector2i.LEFT,"snowpoint_temple_b2f",6,3)
	leave(14,3,Vector2i.LEFT,"snowpoint_temple_b3f",6,3)
	take(10,9,Vector2i.UP,"FULL_RESTORE",true)
	leave(14,3,Vector2i.LEFT,"snowpoint_temple_b4f",6,3)
	solve()
	leave(8,3,Vector2i.RIGHT,"snowpoint_temple_b4f",14,3)
	if world.object_at(Vector2i(5,17)).get("kind")!="boulder":report("re-entry did not reset puzzle")
	for i in [3,2,1]:
		leave(6,3,Vector2i.RIGHT,"snowpoint_temple_b%df"%i,14,3)
	leave(4,3,Vector2i.RIGHT,"temple",14,3)
	leave(8,13,Vector2i.DOWN,"snowpoint",14,5)
	if sheets<50 or finds!=3 or transitions!=12 or shoves!=3:report("partial traversal")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("SNOWPOINT ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," ice=",sheets," checks=",locked,
		" pushes=",shoves," items=",finds," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
