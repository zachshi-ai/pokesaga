extends "res://tools/test_unova_crater.gd"
## Walk all seven drops from the south entrance. Returning south through
## the cut under the lake is optional. Neither route grants a story flag.

func circuit()->void:
	load_walk(zone(231),Vector2i(23,51))
	locked(U)
	progress("u2_ship_ice")
	leave(U,zone(233),26,78)
	read_at(25,73,"left")
	take_loot(19,71)
	take_loot(19,53)
	read_at(31,61,"up")
	if not seek(41,49):return
	locked(R)
	for i in 4:
		world.running=bool(i%2)
		hop(21+i,48,U)
		if not seek(32,25):return
		hop(47,26+i%3,R)
		resume()
		if not seek(62,22):return
		locked(U)
		read_at(61,26,"left")
		if i==0:
			seek(60,33)
			seek(69,46)
			seek(74,36)
			take_loot(72,72)
			seek(64,68)
			seek(58,73)
			resume()
		if i%2:
			pass_at(49,71,L,233,33,71)
		else:
			var before:=transitions
			seek(49,71)
			seek(38,73)
			seek(33,71)
			if transitions!=before:report("tunnel forced")
		if not seek(26,78):return
		phases+=1
	if game._flags().get("u2_chasm",false):report("bypassed encounter")
	progress("u2_chasm")
	pass_at(41,49,R,"frigate_giant",23,29)
	leave(L,zone(233),41,49)
	pass_at(26,78,D,231,23,51)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,92,[33,57,70,127])]
	world=game.world
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_shadow":true,
		"u2_mchn":true,"u2_crustle":true,"u2_surf":true,"u2_hm_3":true,"u2_hm_4":true},true)
	for i in range(1,9):game._flags()["u2_badge_"+str(i)]=true
	circuit()
	if issues.is_empty() and [phases,drops,signs,gates,gathered,restores]!=[4,8,6,6,3,5]:report("missing lands")
	print("UNOVA FROSTLINE ","PASS" if issues.is_empty() else "FAIL"," loops=",phases," ledges=",drops,
		" signs=",signs," locks=",gates," supplies=",gathered," saves=",restores," crossings=",transitions," steps=",steps," ",issues)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
