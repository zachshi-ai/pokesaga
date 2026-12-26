extends "res://tools/test_sinnoh_towns.gd"
## The opening at 216 must not turn a traveller into a one-lane funnel.
## Walk to the meeting on each side. Check each individual frame as the
## runner catches up, passes and leaves, then visit her in Snowpoint.
var times:=0
var ticks:=0
var saves:=0
var prints:=0
var passed:=0
var seen:=0
const MAY:="LOCALID_MAYLENE"

func trace_run(x:int,arrive:bool)->void:
	var pos:=Vector2i(x,120)
	var prev:=Vector2i(17,127) if arrive else Vector2i(29-x,120)
	var count:=0
	for j in range(260):
		if not game._escort_active:break
		var i:int=world.npcs.find_custom(func(r):return r.get("local_id","")==MAY)
		if i<0:report("missing runner");return
		var npc:Dictionary=world.npcs[i]
		var cell:=vec(npc.at)
		var actor:Sprite2D=world._npc_nodes[2*i+1]
		if actor.get_meta("sinnoh_identity","")!="maylene":report("wrong runner");return
		if prev!=cell:
			if prev.distance_squared_to(cell)!=1:report("runner displaced");return
			count+=1
		if world.blocked_by_terrain(cell) or cell==pos or world.player_pos!=pos or not game.panel_open:
			report("wrong lane "+str([cell,pos,world.player_pos]));return
		for other in world.npcs:
			if other.get("local_id","")!=MAY and cell==vec(other.at):
				report("actor collision");return
		ticks+=1
		prev=cell
		await process_frame
	if prev!=(Vector2i(29-x,120) if arrive else Vector2i(17,110)):report("early stop "+str(prev))
	if count!=(7 if arrive else 10)+x-12:report("missing turns "+str([x,count,arrive]))
	passed+=count

func walk_lane(lane:int)->void:
	if not issues.is_empty():return
	var f:Dictionary=game._flags()
	for key in ["s_acuity_ledge","s_snow_run","s_badge_7","s_champion"]:f.erase(key)
	load_start("216",lane+2,1)
	leave(lane+2,0,U,"217",lane+2,127)
	if not issues.is_empty():return
	if world.track_layer==null:report("lost snow mask");return
	present(17,127,"")
	if not approach(lane,121):return
	game.run_held=true
	game.held_dir="up"
	game._move("up")
	world.tick_walk(1.)
	await trace_run(lane,true)
	if not issues.is_empty():return
	if game.run_held or game.held_dir!="" or f.has("s_snow_run") or game._dialogs.is_empty():
		report("missing conversation");return
	present(29-lane,120,"MAYLENE")
	if world.facing!=("right" if lane==14 else "left"):report("looked away")
	game._close_all_dialogs()
	await trace_run(lane,false)
	if not issues.is_empty():return
	for n in world.npcs:
		if n.get("local_id","")==MAY:report("stayed on road");return
	var snow:Dictionary=world.track_layer.trail
	for p in [Vector2i(17,127),Vector2i(17,123),Vector2i(29-lane,120),Vector2i(17,115),Vector2i(17,111)]:
		if not snow.has(p):report("no print "+str(p));return
	prints+=snow.size()
	if not f.get("s_snow_run",false) or not Save.load_game().flags.get("s_snow_run",false):
		report("not saved");return
	game._restore_from_save()
	world.finish_walk()
	if world.player_pos!=Vector2i(lane,120) or game._escort_active or not world.track_layer.trail.is_empty():
		report("returned to a stale scene");return
	saves+=1
	leave(lane+2,127,D,"216",lane+2,0)
	if not issues.is_empty():return
	crossing(U,"217",lane+2,127)
	if not approach(lane,119):return
	if game._escort_active or game.panel_open:report("repeated scene");return
	times+=1

func centre()->void:
	if not issues.is_empty():return
	game._flags().s_acuity_ledge=true
	load_start("snowpoint_city_pokecenter_1f",8,11)
	present(11,6,"SNOWPOINT_MAYLENE")
	if not approach(11,7):return
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("silent runner");return
	game._close_all_dialogs()
	seen+=1
	game._flags().s_badge_7=true
	world.refresh_story_actors(game._flags())
	present(11,6,"")
	game._flags().erase("s_snow_run")
	load_start("217",14,121)
	game._move("up")
	world.tick_walk(1.)
	if game._escort_active or game._flags().get("s_snow_run",false):report("old save replay")

func ridge_walk()->void:
	if not issues.is_empty():return
	load_start("216",35,17)
	world.facing="up"
	if world.can_step(U):report("unassisted rock climb");return
	game._flags().s_hm_8=true
	var start:Vector2i=world.player_pos
	game._flags().s_badge_7=false
	game._on_action()
	if world.player_pos!=start or game._dialogs.is_empty():report("no local badge check");return
	game._close_all_dialogs()
	game._flags().s_badge_7=true
	game._on_action()
	world.finish_walk()
	if world.player_pos!=Vector2i(35,9):report("climb did not reach ridge "+str(world.player_pos));return
	notice(37,7,"up")
	leave(31,0,U,"217",31,127)
	notice(28,124,"up")
	leave(28,127,D,"216",28,0)
	leave(29,0,U,"217",29,127)
	leave(31,127,D,"216",31,0)
	if not seek(35,9):return
	if game._escort_active or game._flags().get("s_snow_run",false):report("runner inside lookout")
	world.facing="down"
	game._on_action()
	if world.player_pos!=start:report("ridge exit")
	if posted!=2:report("missing guide signs")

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
	game._flags().merge({"s_mine":true,"s_poketch":true,"s_coronet_cyrus":true,"s_fantina_ready":true},true)
	game._flags().merge({"s_verity_mars":true,"s_badge_6":true},true)
	await walk_lane(14)
	await walk_lane(15)
	centre()
	ridge_walk()
	if issues.is_empty() and (times!=2 or passed!=44 or saves!=2 or seen!=1):report("incomplete run")
	print("SNOW TRACKS ","PASS" if issues.is_empty() else "FAIL"," lanes=",times," crossings=",transitions,
		" meetings=",seen," runner=",passed," prints=",prints," saves=",saves," frames=",ticks," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
