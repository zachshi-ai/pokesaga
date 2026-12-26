extends "res://tools/test_unova_stations.gd"
## Stage the walks separately from trainer AI. Take the story boat with the
## action button, then check the scheduled crossing in both directions.
var reunions:=0

func stage(key:String,arrive:Vector2i)->void:
	if not issues.is_empty():return
	var f:Dictionary=game._flags()
	for e in load("res://core/unova_campaign.gd").data().events:
		if int(e.era)!=(1 if era=="bw" else 2):continue
		if e.id==key:
			for pre in e.require:f[pre]=true
			f.erase(e.id)
			load_walk(e.map.substr(6),arrive)
			return
		if e.get("route",false):f[e.id]=true
	report(key+" not scheduled")

func group(key:String,rows:Array)->void:
	if not issues.is_empty():return
	var focus:Vector2i=rows[0]
	if not seek(focus.x,focus.y+1):return
	world.facing="up"
	game._refresh_hud()
	for i in rows.size():
		var pt:Vector2i=rows[i]
		if pt.distance_to(focus)>4:report("not visible");return
		if world.tile_at(pt)==11 or world.tile_at(world.player_pos)==11:report("conversation in encounter grass");return
		person(pt.x,pt.y,key+("_guest"+str(i) if i else ""))
	if not issues.is_empty():return
	await photo(key)
	resume()
	if key=="u2_ferry":
		game._on_action()
		for turn in 16:
			if not game._dialogs.is_empty():game._dialogs[-1].advance()
			if game._flags().get(key,false):break
		current=world.map_data.id
		if current!="unova_castelia" or world.player_pos!=Vector2i(20,32) or not world.warp_at(world.player_pos).is_empty():
			report("first crossing "+current+str(world.player_pos));return
		transitions+=1
		game._close_all_dialogs()
	else:progress(key)
	for n in world.npcs:
		if n.get("local_id","").begins_with(key+"_guest"):report("guest remained");return
	reunions+=1

func meet(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_ghetsis":late,"u2_started":late,"u2_starter":501},true)
	game.toast.hide()
	if not late:
		stage("u1_route3",Vector2i(78,22))
		await group("u1_route3",[Vector2i(54,19),Vector2i(56,20)])
		stage("u1_father",Vector2i(49,18))
		await group("u1_father",[Vector2i(47,22),Vector2i(48,20),Vector2i(50,21)])
		stage("u1_bridge",Vector2i(56,21))
		await group("u1_bridge",[Vector2i(41,20),Vector2i(39,18),Vector2i(42,22)])
	else:
		stage("u2_first_battle",Vector2i(6,8))
		await group("u2_first_battle",[Vector2i(4,5),Vector2i(2,6)])
		stage("u2_ferry",Vector2i(18,10))
		await group("u2_ferry",[Vector2i(19,11),Vector2i(22,11)])
		if not issues.is_empty():return
		resume()
		leave(U,"virbank",20,11)
		leave(U,"castelia",20,32)
		await group("u2_iris_port",[Vector2i(72,63),Vector2i(70,63)])
		read_at(43,69,"up")
		stage("u2_frigate_port",Vector2i(11,33))
		await group("u2_frigate_port",[Vector2i(11,31),Vector2i(10,32),Vector2i(13,30)])
	if not issues.is_empty():return
	load_walk("nacrene",Vector2i(29,23))
	action_from(59,21)
	press("继续赶路","在观景台")
	load_walk("2",Vector2i(24,42))
	read_at(17,38,"up")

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
	await meet(false)
	if issues.is_empty():await meet(true)
	Save.clear_test_slot()
	if actors!=17 or reunions!=7 or transitions!=3 or signs!=3:report("incomplete")
	print("UNOVA MATES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" meetings=",reunions," participants=",actors," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
