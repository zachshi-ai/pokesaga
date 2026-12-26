extends "res://tools/test_unova_foothills.gd"
## Walk the full passage from the tournament to the sewers, including
## the castle spur. The ledges at the far end prevent an early shortcut.
var buried:=0

func dig(x:int,y:int,d:Vector2i)->void:
	if not seek(x,y):return
	var at:=world.player_pos+d as Vector2i
	var item:Dictionary=world.object_at(at)
	if not item.has("unova_item"):report("missing cache "+str(at));return
	act(DIR[d])
	if not game._flags().get(item.flag,false):report("missed cache "+str(at));return
	buried+=1

func passage()->void:
	load_walk("pwt",Vector2i(7,24))
	leave(D,zone(505),17,3)
	read_at(19,5,"right")
	seek(8,24)
	take_loot(57,6)
	read_at(43,23,"up")
	roll(44,24,L,7)
	seek(34,24)
	seek(44,24)
	pass_at(57,27,D,504,25,3)
	read_at(27,10,"up")
	take_loot(39,25)
	dig(23,24,D)
	seek(32,18,true)
	swim(Vector2i(10,17))
	seek(9,17,true)
	take_loot(6,7)
	resume()
	seek(10,17,true)
	swim(Vector2i(32,18))
	seek(33,18,true)
	dig(58,23,D)
	roll(65,15,R,4)
	dig(82,13,U)
	read_at(89,10,"right")
	roll(88,10,U,2)
	pass_at(89,5,U,180,5,14)
	leave(D,zone(504),89,5)
	read_at(78,20,"right")
	dig(70,46,D)
	pass_at(90,53,R,503,3,21)
	read_at(19,43,"up")
	roll(19,47,R,5)
	pass_at(5,10,L,504,92,42)
	for y in [42,40,38,36]:take_loot(90,y)
	pass_at(92,42,R,503,5,10)
	seek(25,46)
	# Use the newly filled gap all the way back to the starting door.
	pass_at(3,21,L,504,90,53)
	pass_at(25,3,U,505,57,27)
	pass_at(17,3,U,"pwt",7,24)
	leave(D,zone(505),17,3)
	pass_at(57,27,D,504,25,3)
	pass_at(90,53,R,503,3,21)
	hop(11,48,D)
	take_loot(4,51)
	hop(11,53,D)
	if not issues.is_empty():return
	if world.can_step(U):report("reversed ledge");return
	take_loot(38,43)
	take_loot(40,37)
	take_loot(58,51)
	read_at(52,57,"up")
	resume()
	pass_at(51,60,D,"castelia_sewers",51,1)
	leave(U,zone(503),51,60)
	seek(11,55)
	if world.can_step(U):report("shortcut to ancient castle")
	pass_at(51,60,D,"castelia_sewers",51,1)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u2_iris_port":true,"u1_ghetsis":true,"u2_started":true,"u2_sewers":true,"u2_badge_5":true,
		"u2_hm_3":true,"u2_surf":true,"u2_hm_4":true,"u2_pwt":true},true)
	passage()
	Save.clear_test_slot()
	if rock_moves!=18 or solutions!=4 or drops!=2 or gathered+buried!=15:report("incomplete")
	print("UNOVA RELIC ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" rocks=",solutions," pushes=",rock_moves," drops=",drops," water=",afloat," signs=",signs,
		" items=",gathered," caches=",buried," saves=",restores)
	game.queue_free()
	for i in 6:await process_frame
	quit(0 if issues.is_empty() else 1)
