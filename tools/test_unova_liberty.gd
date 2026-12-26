extends "res://tools/test_unova_stations.gd"
## Verify both forms of service, including a refusal, a ticket and a
## cancellation at the quay. Never load either island directly.
var ferry_legs:=0
var chats:=0

func board(homebound:bool)->void:
	var guy:=Vector2i(6,12) if homebound else Vector2i(21,11)
	if not present(guy.x,guy.y,"bw_liberty_return" if homebound else "bw_liberty_boat"):return
	action_from(guy.x,guy.y+1)
	press("留下","前往")
	if current!=world.map_data.id:report("left on cancel");return
	action_from(guy.x,guy.y+1)
	press("出发","前往")
	game._close_all_dialogs()
	current=world.map_data.id
	if world.walking:world.tick_walk(1.)
	var expected:=Vector2i(22,12) if homebound else Vector2i(4,12)
	if current!="unova_"+zone(36 if homebound else 235) or world.player_pos!=expected or not world._npc_at(expected).is_empty() or not world.warp_at(expected).is_empty():
		report("unsafe ferry landing "+str(world.player_pos));return
	ferry_legs+=1
	resume()

func ticket()->void:
	load_walk("castelia",Vector2i(17,37))
	pass_at(17,37,L,36,31,7)
	if not present(21,11,"bw_liberty_boat"):return
	action_from(21,12)
	if game._dialogs.is_empty() or game._bag_count("自由船票")!=0:
		report("unlicensed boarding");return
	game._close_all_dialogs()
	pass_at(31,7,U,"castelia",17,37)
	pass_at(64,63,L,41,6,18)
	if not present(4,7,"bw_liberty_pass"):return
	seek(4,6)
	act("down")
	act("down")
	if game._bag_count("自由船票")!=1:report("bad ticket");return
	pass_at(6,18,D,"castelia",64,63)
	pass_at(17,37,L,36,31,7)
	seek(21,12)
	await photo("depart")
	board(false)

func sail_out(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_badge_2":true,"u1_skull_back":true,"u2_ferry":late,"u1_ghetsis":late,
		"u2_started":late,"u2_starter":501 if late else 0,"u2_badge_2":late,"u2_sewers":late},true)
	if not late:await ticket()
	else:
		load_walk("castelia",Vector2i(17,37))
		pass_at(17,37,L,36,31,7)
		seek(21,12)
		await photo("public")
		pass_at(21,12,L,235,5,12)
		ferry_legs+=1
		resume()
	if not issues.is_empty():return
	await photo("arrive")
	seek(5,11)
	seek(7,11)
	read_at(8,11,"up")
	seek(13,7)
	await photo("garden")
	seek(24,10)
	seek(25,23)
	read_at(20,22,"up")
	seek(16,22)
	await photo("tower")
	if not late:
		for q in [Vector2i(28,14),Vector2i(27,26),Vector2i(15,20)]:
			if world._npc_at(q).get("unova_class","")!="Team Plasma":
				report("guard missing "+str(q));return
			chats+=1
	pass_at(16,20,U,236,7,22)
	read_at(10,17,"up")
	read_at(5,13,"up")
	read_at(5,8,"up")
	seek(8,10)
	await photo("helm")
	pass_at(8,2,U,237,3,9)
	if not late and not present(4,3,"bw_victini"):return
	if late and world.npcs.any(func(n):return n.has("unova_side")):report("ferry encounter leaked");return
	read_at(1,5,"up")
	read_at(6,4,"up")
	read_at(5,6,"right")
	seek(4,5)
	await photo("sanctum")
	if not late:
		action_from(4,4)
		press("暂时离开","灯塔地下室")
		if game._flags().get("us_bw_victini",false):report("choice lost");return
		game._flags().us_bw_victini=true
	resume()
	pass_at(4,9,D,236,8,2)
	pass_at(9,22,D,235,16,20)
	if world.npcs.any(func(n):return n.has("unova_trainer")):report("guards failed to disperse");return
	seek(16,26)
	seek(10,21)
	if not late:
		seek(3,22)
		var item:Dictionary=world.object_at(Vector2i(2,22))
		act("left")
		if not game._flags().get(item.get("flag",""),false):report("beach pickup");return
		board(true)
	else:
		pass_at(2,12,L,36,21,12)
		ferry_legs+=1
		resume()
	pass_at(31,7,U,"castelia",17,37)

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	await sail_out(false)
	if issues.is_empty():await sail_out(true)
	Save.clear_test_slot()
	if transitions!=18 or ferry_legs!=4 or chats!=3:report("incomplete")
	print("UNOVA LIGHTHOUSE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions," crossings=",ferry_legs,
		" guards=",chats," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
