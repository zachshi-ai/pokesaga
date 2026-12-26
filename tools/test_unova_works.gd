extends "res://tools/test_unova_skyway.gd"
## The two sides of the crossing are aligned, including the outermost
## running lanes. No need for Cut to reach the east docks or walk home.
var stripes:=0

func plant_walk()->void:
	load_walk("virbank",Vector2i(18,31))
	arrival(D,zone(456),18,0,false)
	for x in [2,17,19,21,28]:
		if not seek(x,0):return
		arrival(U,"virbank",x,31,false)
		arrival(D,zone(456),x,0,false)
	take_loot(30,1)
	take_loot(11,5)
	take_loot(13,10)
	read_at(20,17,"up")
	seek(8,6)
	world.facing="down"
	game._on_action()
	press("继续赶路","在厂房外")
	seek(16,20)
	for x in range(16,21):
		if not seek(x,20):return
		leave(D,zone(457),x,18)
		if world.facing!="down":report("south orientation");return
		resume()
		leave(U,zone(456),x,20)
		if world.facing!="up":report("north orientation");return
		stripes+=1
	pass_at(18,20,D,457,18,18)
	read_at(21,21,"down")
	read_at(15,25,"down")
	take_loot(26,29)
	take_loot(27,57)
	take_loot(23,47)
	seek(5,38)
	if world.step(U):report("climbed the lip");return
	read_at(4,23,"right")
	cut_from(4,23,D)
	take_loot(4,29)
	hop(6,36,D)
	resume()
	pass_at(20,18,U,456,20,20)
	seek(18,0)
	arrival(U,"virbank",18,31,false)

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
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,
		"u2_badge_1":true,"u2_badge_2":true,"u2_badge_3":true,"u2_plasma_park":true,
		"u2_ferry":true,"u2_hm_1":true,"u2_cut":true},true)
	plant_walk()
	Save.clear_test_slot()
	if stripes!=5 or drops!=1 or gathered!=7 or trees!=1:report("incomplete")
	print("UNOVA WORKS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" stripes=",stripes," drops=",drops," cuts=",trees," supplies=",gathered," saves=",restores)
	quit(0 if issues.is_empty() else 1)
