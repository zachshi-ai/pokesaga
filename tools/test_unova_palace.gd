extends "res://tools/test_unova_stations.gd"
## Walk both versions of the castle from the gate. The return flights
## alternate sides, with a single south-facing staircase at the summit.
var apartments:=0
var service_count:=0
var scenes:=0

func enter_room(x:int,number:int,hall:int)->void:
	pass_at(x,9,U,number,8,19)
	if not issues.is_empty():return
	await photo("arrival-"+str(number))
	match number:
		267:
			game.save_data.party[0].hp=1
			action_from(8,17)
			if not game._dialogs.is_empty() and game._dialogs[-1].ask_mode:
				game._dialogs[-1].advance()
				game._dialogs[-1].btn_yes.pressed.emit()
			game._close_all_dialogs()
			if game.save_data.party[0].hp<=1:report("no heal");return
			service_count+=1
		268:take_loot(12,6)
		270:
			action_from(9,9)
			var found:=false
			for ui in game.menu_layer.get_children():
				if not ui.is_queued_for_deletion() and ui.get_script()==load("res://scenes/pc_ui.gd"):
					found=ui.party.size()==game.save_data.party.size()
					ui.handle_back()
			if game.panel_open!=0 or not found:report("no PC "+str(world.object_at(Vector2i(9,8)))+str(world.last_event)+str(game.panel_open)+" ui="+str(game._dialogs.size()));return
			service_count+=1
		271:take_loot(5,8)
		274:
			read_at(4,8,"down")
			if not seek(9,9):return
			game.toast.hide()
			await photo("railway")
			if era=="bw":take_loot(11,7)
			else:take_loot(16,13)
		275:take_loot(15,14)
	resume()
	pass_at(8+apartments%3,19,D,hall,x,9)
	apartments+=1

func palace(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_castle_rises":true,"u1_ghetsis":late,"u1_starter":495,
		"u1_dex":true,"u2_started":late,"u2_starter":501,"u2_champion":late},true)
	if late:
		load_walk(zone(596),Vector2i(28,6))
		leave(R,zone(273),8,13)
		take_loot(6,19)
	else:
		load_walk(zone(139),Vector2i(30,32))
		for y in [26,17]:
			seek(33,y)
			seek(27,y)
			resume()
		pass_at(30,12,U,"ns_castle_entry",25,19)
		if not issues.is_empty():return
		var before:=signs
		for x in [6,38]:read_at(x,15,"up")
		for x in [6,22,33,40]:read_at(x,10,"up")
		read_at(13,11,"right")
		if signs!=before+7:report("hall captions")
		seek(11,8)
		resume()
		seek(42,4)
		leave(R,zone(265),7,14)
		for i in 3:await enter_room(10+12*i,266+i,265)
		pass_at(43,8,L,269,41,14)
		for i in 3:await enter_room(38-12*i,270+i,269)
		pass_at(5,8,R,273,7,14)
	await enter_room(10,274,273)
	if not late:
		await enter_room(22,275,273)
		await enter_room(34,276,273)
	else:
		for x in [22,34]:
			if not seek(x,11):return
			if not world.blocked_by_terrain(Vector2i(x,9)):report("rubble clear");return
		take_loot(48,20)
	if not seek(22,13):return
	game.toast.hide()
	await photo("tower")
	pass_at(43,8,L,277,42,13)
	pass_at(23,9,U,"ns_castle",15,59)
	if not seek(16,39):return
	await photo("crossing")
	if not seek(16,15):return
	resume()
	game.toast.hide()
	if late:
		if not present(16,14,"b2_dragonstone"):return
		await photo("darkstone")
		scenes+=1
	else:
		person(16,14,"u1_reshiram")
		person(12,14,"u1_reshiram_guest1")
		await photo("throne")
		progress("u1_reshiram")
		person(16,14,"u1_n_final")
		person(20,14,"u1_n_final_guest1")
		progress("u1_n_final")
		person(16,19,"u1_ghetsis")
		person(13,17,"u1_ghetsis_guest1")
		person(19,17,"u1_ghetsis_guest2")
		if not seek(16,20):return
		await photo("defeat")
		progress("u1_ghetsis")
		if not world.npcs.is_empty():report("cast did not leave");return
		scenes+=3
	pass_at(16,59,D,277,23,9)
	pass_at(42,13,D,273,43,8)
	if late:pass_at(8,13,L,596,28,6)
	else:
		pass_at(7,14,L,269,5,8)
		pass_at(41,14,R,265,43,8)
		pass_at(7,14,L,"ns_castle_entry",42,4)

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
	await palace(false)
	if issues.is_empty():await palace(true)
	Save.clear_test_slot()
	if apartments!=10 or service_count!=2 or gathered!=7 or scenes!=4:report("incomplete")
	print("UNOVA PALACE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" rooms=",apartments," services=",service_count," loot=",gathered," stages=",scenes," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
