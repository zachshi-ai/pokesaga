extends "res://tools/test_kalos_coast.gd"
## Cross both halves without flying. The northbound ticket check only applies
## to a first ascent, so a returning traveller can always reach the professor.
const PORT="coumarine"
const HILL="coumarine_hill"
const WEST="coumarine_monorail_west"
const EAST="coumarine_monorail_east"
var lines:=0

func climb()->void:
	place("12",121,50)
	way(121,50,R,PORT,3,91)
	way(28,84,U,"zone_196",10,11)
	way(10,11,D,PORT,28,84)
	if not seek(23,73):return
	await shot("fishing")
	action("right")
	check(game._flags().get("ks_good_rod",false),"good rod")
	way(54,69,U,"zone_194",14,14)
	way(14,14,D,PORT,54,69)
	if not seek(64,68):return
	await shot("quiz")
	if not seek(61,93):return
	await shot("terminal")
	way(61,91,U,WEST,11,11)
	await shot("professor")
	closed_gate(10,4,U)
	if not seek(8,9):return
	action("up")
	if not check(game._flags().get("k_monorail",false),"professor"):return
	reload_walk()
	for n in 2:
		if not seek(10,4):return
		await shot("board")
		way(10,4,U,EAST,5,4)
		reload_walk()
		way(4,11,D,HILL,70,81)
		if not seek(65,84):return
		await shot("hill")
		if n==0:
			way(60,81,U,"center_coumarine",11,19)
			way(11,19,D,HILL,60,81)
			for pair in [[51,80,197],[50,93,198],[59,93,199]]:
				way(pair[0],pair[1],U,"zone_"+str(pair[2]),10,11)
				way(10,11,D,HILL,pair[0],pair[1])
			way(43,107,D,"zone_189",7,5)
			closed_gate(7,18,D)
			way(7,5,U,HILL,43,107)
			if not seek(43,67):return
			await shot("steps")
			way(70,81,U,EAST,4,11)
			game._flags().erase("k_monorail")
			way(5,4,U,WEST,10,4)
			if not seek(8,9):return
			action("up")
			check(game._flags().get("k_monorail",false),"legacy return")
		if issues.is_empty():lines+=1

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/kalos_field.gd")
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():snapshots=args[0]
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	game._flags().merge({"k_starter":656,"k_dressed":true,"k_surf":true,"k_skates":true,
		"k_ring_rival":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await climb()
	check(lines==2 and closed==2 and saves==3,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS MONORAIL ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," denied=",closed," ascents=",lines)
	quit(0 if issues.is_empty() else 1)
