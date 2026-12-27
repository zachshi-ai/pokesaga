extends "res://tools/test_unova_foothills.gd"
## Continuous route from the big city through the woodland to the eastern
## checkpoint, using the same saved field during the two-year transition.
var pauses:=0

func forest(late:bool)->void:
	load_walk(zone(92),Vector2i(14,5))
	leave(R,"16",7,21)
	take_loot(10,20)
	read_at(20,22,"right")
	cut_from(27,9,L)
	take_loot(28,2)
	read_at(36,1,"up")
	pass_at(35,1,U,385,12,51)
	cross(12,48,false)
	take_loot(12,41)
	if late:
		take_loot(6,24)
		read_at(14,18,"up")
		await field_view(era+"-clearing")
		take_loot(28,14)
	else:
		seek(16,18)
		await field_view(era+"-clearing")
		pass_at(16,18,U,386,4,4)
		read_at(2,3,"up")
		seek(5,4)
		leave(D,zone(385),16,18)
	take_loot(19 if late else 23,33)
	hop(16,38,D)
	seek(12,46)
	seek(9,48,true)
	swim(Vector2i(12,48))
	cross(12,48,true)
	swim(Vector2i(22,45))
	cascade(22,45,41)
	seek(22,40,true)
	resume()
	seek(23,41,true)
	downstream(45)
	take_loot(27,48)
	seek(23,47,true)
	seek(12,46,true)
	pass_at(12,51,D,"16",35,1)
	game.save_data.party[0].moves=[33,57,70,127]
	read_at(30,26,"up")
	roll(34,24,U,2)
	seek(34,20)
	take_loot(44,4)
	take_loot(54,10)
	pass_at(54,15,R,384,2,8)

func concourses()->void:
	read_at(17,5,"up")
	pass_at(20,4,U,263,14,32)
	await field_view(era+"-west-lift")
	read_at(19,32,"up")
	var center:Dictionary=game.save_data.get("last_pokemon_center",{}).duplicate()
	for x in [44,84,124]:
		if not seek(x,32):return
		await field_view(era+"-deck-"+str(x))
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
		if mon.hp!=mon.max_hp or game.save_data.get("last_pokemon_center",{})!=center:report("bench service")
		pauses+=1
	read_at(156,32,"up")
	await field_view(era+"-east-lift")
	pass_at(161,32,U,380,4,2)
	read_at(8,3,"up")
	pass_at(22,6,R,"15",8,19)

func research()->void:
	pass_at(15,16,U,382,4,4)
	read_at(2,3,"up")
	seek(6,4)
	leave(D,"15",15,16)
	take_loot(17,18)
	take_loot(23,5 if era=="b2" else 4)
	read_at(27,10,"up")
	pass_at(32,10,U,381,9,22)
	read_at(5,8,"up")
	read_at(13,13,"up")
	await field_view(era+"-telemetry")
	read_at(5,17,"up")
	resume()
	pass_at(11,22,D,"15",32,10)
	take_loot(43,5)
	hop(28,22,D)
	hop(29,25,R)
	take_loot(31,25)
	hop(32,25,R)
	roll(44,22,U,1,false)
	roll(45,20,L,1,false)
	roll(43,21,U,1)
	seek(43,18)
	roll(52,23,D,1,false)
	roll(51,25,R,1,false)
	roll(53,24,D,2,false)
	roll(52,27,R,1)
	take_loot(56,27 if era=="b2" else 28)
	take_loot(53,10)
	pass_at(56,10,R,379,2,4)
	pass_at(2,5,L,"15",56,10)
	pass_at(8,19,L,380,22,6)
	pass_at(4,2,U,263,161,32)
	pass_at(14,32,U,384,20,4)
	pass_at(2,10,L,"16",54,15)
	pass_at(7,21,L,92,14,4)

func trip(period:String)->void:
	era=period
	var late:=era=="b2"
	var prefix:="u2_" if late else "u1_"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":late,
		"u2_charles":late,"u2_frigate_port":late,"u2_ghetsis":late,"u2_champion":late},true)
	for id in ["hm_1","surf","hm_3","hm_4","hm_5"]:
		game._flags()[prefix+id]=true
	for i in range(1,9):game._flags()[prefix+"badge_"+str(i)]=true
	await forest(late)
	if issues.is_empty():await concourses()
	if issues.is_empty():await research()

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,127]),load("res://core/party.gd").make(503,69,[15,33])]
	world=game.world
	await trip("bw")
	if issues.is_empty():await trip("b2")
	Save.clear_test_slot()
	if crossings!=2 or pauses!=6 or solutions!=6 or climbs!=2 or drops!=8:report("unfinished excursion")
	print("UNOVA CROSSROADS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" rests=",pauses," ledges=",drops," pushes=",rock_moves," solved=",solutions," falls=",climbs,
		" cuts=",trees," decks=",decks," channels=",crossings," supplies=",gathered," saves=",restores)
	quit(0 if issues.is_empty() else 1)
