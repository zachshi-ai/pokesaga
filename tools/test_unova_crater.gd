extends "res://tools/test_unova_twins.gd"
## Same save, two editions. Walk the original spiral and the thawed
## shortcuts. Story receipts are fixtures, every entrance is a step.
var phases:=0

func ring()->void:
	load_walk("13",Vector2i(47,0))
	arrival(U,"giant",15,31,false)
	read_at(22,25,"up")
	seek(17,13)
	pass_at(12,25,U,231,23,61)
	roll(4,56,R,2)
	take_loot(9,52)
	roll(12,3,D,1)
	take_loot(13,7)
	roll(39,3,D,1)
	take_loot(39,7)
	hop(60,8,D)
	roll(58,53,L,1)
	if not seek(55,51):return
	seek(55,46,true)
	seek(55,7,true)
	resume()
	seek(54,37,true)
	read_at(21,51,"left")
	pass_at(23,51,U,232,26,78)

func blizzard()->void:
	read_at(25,73,"left")
	take_loot(19,71)
	take_loot(28,48)
	hop(22,48,U)
	take_loot(31,24)
	take_loot(39,36)
	hop(47,27,R)
	take_loot(54,32)
	hop(54,32,R)
	hop(57,37,R)
	take_loot(61,41)
	hop(68,43,D)
	take_loot(72,72)
	take_loot(48,61)
	read_at(37,51,"right")
	hop(36,50,U)
	pass_at(48,48,D,233,48,49)
	if not issues.is_empty():return
	if not game._flags().get("u1_frozen_spring",false):report("did not freeze")
	resume()
	pass_at(26,78,D,231,23,51)
	leave(U,zone(233),26,78)
	pass_at(62,22,U,"giant_chamber",16,29)
	leave(D,zone(233),62,22)
	leave(U,"giant_chamber",16,29)
	if not seek(15,13):return
	if not present(15,12,"bw_enc_646"):return
	resume()
	progress("us_bw_enc_646")
	if not world._npc_at(Vector2i(15,12)).is_empty():report("guardian remained")
	pass_at(16,29,D,232,62,22)
	leave(U,"giant_chamber",16,29)
	leave(D,zone(232),62,22)
	# The same spring is walkable after the catch, as is the fallback
	# ledge for an old save inside the innermost ring.
	hop(75,51,D)
	hop(35,50,U)
	seek(48,49)
	hop(51,52,D)
	hop(38,71,L)
	pass_at(26,78,D,231,23,51)
	leave(U,zone(232),26,78)
	leave(D,zone(231),23,51)
	hop(33,57,D)
	pass_at(23,61,D,"giant",12,25)
	seek(16,31)
	arrival(D,"13",48,0,false)
	if issues.is_empty():phases+=2

func frigate()->void:
	if not issues.is_empty():return
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u2_started":true,"u2_shadow":true,"u2_mchn":true,
		"u2_surf":true,"u2_hm_3":true,"u2_hm_4":true},true)
	for i in range(1,9):game._flags()["u2_badge_"+str(i)]=true
	load_walk("22",Vector2i(6,8))
	leave(L,zone(231),61,12)
	read_at(59,12,"left")
	roll(58,53,L,1)
	seek(23,51)
	locked(U)
	progress("u2_ship_ice")
	leave(U,zone(233),26,78)
	resume()
	pass_at(33,71,R,233,49,71)
	leave(L,zone(233),33,71)
	pass_at(33,71,R,233,49,71)
	if not seek(62,22):return
	locked(U)
	for flag in ["u2_chasm","u2_lab","u2_purrloin"]:progress(flag)
	leave(U,"giant_chamber",16,29)
	pass_at(16,2,U,604,15,45)
	seek(16,22)
	await preload("walk_photo.gd").save(self,"fusion")
	progress("u2_fusion")
	progress("u2_kyurem")
	progress("u2_ghetsis")
	pass_at(15,45,D,"giant_chamber",16,2)
	pass_at(16,29,D,233,62,22)
	pass_at(49,71,L,233,33,71)
	pass_at(26,78,D,231,23,51)
	pass_at(2,22,L,"23",119,74)
	progress("u2_champion")
	leave(R,zone(231),2,22)
	pass_at(23,51,U,232,26,78)
	read_at(25,73,"left")
	seek(47,46)
	seek(37,50)
	resume()
	pass_at(62,22,U,"giant_chamber",16,29)
	leave(D,zone(232),62,22)
	pass_at(26,78,D,231,23,51)
	pass_at(61,12,R,"22",6,8)
	if issues.is_empty():phases+=2

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,78,[33,57,70,127])]
	world=game.world
	era="bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_hm_3":true,"u1_surf":true,"u1_hm_4":true},true)
	for i in range(1,9):game._flags()["u1_badge_"+str(i)]=true
	ring()
	blizzard()
	await frigate()
	Save.clear_test_slot()
	if phases!=4 or solutions!=5 or gathered!=11 or gates!=2:report("incomplete survey")
	print("UNOVA CRATER ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" states=",phases," locks=",gates," ledges=",drops," stones=",rock_moves," signs=",signs,
		" supplies=",gathered," saves=",restores)
	quit(0 if issues.is_empty() else 1)
