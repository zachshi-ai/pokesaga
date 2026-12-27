extends "res://tools/test_unova_crossroads.gd"
## From the western edge of the museum city to the waterfront. Retain
## the player, party, direction and transport mode between all transfers.
var watched:=0

func postpone(d:Vector2i)->void:
	if not issues.is_empty():return
	if not world.step(d):report("missed sealed gate");return
	world.tick_walk(1.)
	if world.walking:world.tick_walk(1.)
	if world.map_data.id!=current:report("skipped story");return
	if game._dialogs.is_empty():report("no directions on denial");return
	denied+=1
	game._close_all_dialogs()

func fringe(late:bool)->void:
	load_walk("nacrene",Vector2i(0,13))
	if not late:
		postpone(L)
		progress("u1_fossil_theft")
	arrival(L,"pinwheel",31,13,false)
	take_loot(27,6)
	take_loot(21,11)
	read_at(13,23,"up")
	take_loot(23 if late else 27,22)
	take_loot(11 if late else 14,42 if late else 43)
	take_loot(9,60 if late else 59)
	take_loot(21,59)
	take_loot(51 if late else 52,51 if late else 44)
	take_loot(28,39)
	hop(27,40,L)
	resume()
	pass_at(9,12,L,155,85,73)
	read_at(76,73,"up")
	if not late:
		person(70,70,"u1_fossil_theft_70_70")
		person(23,53,"u1_skull")
		# Verify the signalled shortcut while the relic is still missing.
		pass_at(72,24,U,250,15,29)
		pass_at(19,25,R,251,2,4)
		seek(13,1)
		postpone(U)
		pass_at(2,4,L,250,19,25)
		pass_at(15,29,D,155,72,24)

func wood(late:bool)->void:
	if not issues.is_empty():return
	take_loot(55 if late else 43,86 if late else 81)
	take_loot(34 if late else 35,81 if late else 80)
	take_loot(17,65)
	seek(23,54)
	if not late:
		person(25,52,"u1_skull_guest1")
		progress("u1_skull")
		if not world._npc_at(Vector2i(70,70)).is_empty():report("guide remained at fork")
		person(21,51,"u1_skull_21_51")
		person(43,37,"u1_skull_back")
		person(41,37,"u1_skull_back_guest1")
	take_loot(37,38)
	read_at(39,39,"up")
	seek(43,38)
	if not late:
		progress("u1_skull_back")
		if not world._npc_at(Vector2i(21,51)).is_empty():report("guide remained at glade")
	else:
		person(46,26,"unova_field_20")
		seek(47,26)
	take_loot(49 if late else 50,44 if late else 42)
	seek(48,17)
	resume()
	hop(63,35,R)
	read_at(75,47,"up")
	cross(73,51,false)
	seek(71,53)
	seek(67,52,true)
	cross(73,51,true)
	swim(Vector2i(92,51))
	swim(Vector2i(59,50))
	seek(59,51,true)
	take_loot(49,55)
	hop(48,55,L)
	seek(43,38)
	hop(63,37,R)
	take_loot(117,60)
	pass_at(107,28,U,156,15,22)
	seek(15,12)
	if not late:
		if not world._npc_at(Vector2i(15,11)).is_empty():report("early meadow visitor")
		progress("us_bw_swords")
		present(15,11,"bw_enc_640")
	resume()
	if not late:
		present(15,11,"bw_enc_640")
		progress("us_bw_enc_640")
		if not world._npc_at(Vector2i(15,11)).is_empty():report("repeat meadow visitor")
	pass_at(15,22,D,155,107,28)
	if late:take_loot(119,36)
	take_loot(83 if late else 88,55)
	read_at(72,28,"left")
	pass_at(72,24,U,250,15,29)
	read_at(15,23,"up")
	pass_at(19,25,R,251,2,4)
	read_at(7,3,"up")
	pass_at(13,1,U,"skyarrow_bridge",90,273 if late else 272)

func watch(x:int,y:int)->void:
	if not seek(x,y+1):return
	var center:Dictionary=game.save_data.get("last_pokemon_center",{}).duplicate()
	game.save_data.party[0].hp=1
	world.facing="up"
	game._on_action()
	press("继续赶路","在观景台")
	if game.save_data.party[0].hp!=1:report("rest on cancel")
	game._on_action()
	press("和伙伴休息","在观景台")
	game._close_all_dialogs()
	resume()
	var mon:Dictionary=game.save_data.party[0]
	if mon.hp!=mon.max_hp or game.save_data.get("last_pokemon_center",{})!=center:report("restored at wrong place")
	watched+=1

func express(late:bool)->void:
	var sy:=273 if late else 272
	read_at(94,273,"up")
	seek(113,275)
	seek(140,290)
	await preload("walk_photo.gd").save(self,era+"-west")
	watch(124,300)
	seek(113,275)
	world.running=true
	seek(113,256)
	resume()
	watch(117,189)
	await preload("walk_photo.gd").save(self,era+"-city")
	read_at(118,193,"right")
	seek(113,127)
	watch(117,86)
	await preload("walk_photo.gd").save(self,era+"-bay")
	read_at(118,90,"right")
	read_at(115,18,"right")
	await preload("walk_photo.gd").save(self,era+"-gate")
	pass_at(111,17,U,252,8,10)
	read_at(7,3,"up")
	pass_at(2,3,L,"castelia",71,31)
	resume()
	pass_at(71,31,U,252,2,3)
	pass_at(10,10,D,"skyarrow_bridge",111,17)
	pass_at(90,sy,L,251,12,1)
	pass_at(2,6,L,250,19,25)
	pass_at(15,29,D,155,72,24)
	pass_at(85,77,R,"pinwheel",9,12)
	seek(31,12)
	arrival(R,"nacrene",0,12,false)

func passage(period:String)->void:
	era=period
	db.set_unova_era(era)
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_dream_mist":true,"u1_dowsing":true,"u1_ghetsis":late,
			"u2_started":late,"u2_ferry":late,"u2_champion":late,"u2_ghetsis":late},true)
	var prefix:="u2_" if late else "u1_"
	for name in ["surf","hm_3","hm_4","badge_2","badge_6"]:game._flags()[prefix+name]=true
	fringe(late)
	if issues.is_empty():wood(late)
	if issues.is_empty():await express(late)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,127])]
	world=game.world
	await passage("bw")
	if issues.is_empty():await passage("b2")
	Save.clear_test_slot()
	if watched!=6 or denied!=2 or crossings!=2 or decks!=2 or drops!=8:report("incomplete")
	print("UNOVA SKYWAY ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" rests=",watched," ledges=",drops," gates=",denied," cast=",actors,
		" decks=",decks," channels=",crossings," supplies=",gathered," saves=",restores)
	quit(0 if issues.is_empty() else 1)
