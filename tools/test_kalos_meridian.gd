extends "res://tools/test_kalos_tides.gd"
var docks:=0
var hours:=0
func excursion()->void:
	place("zone_212",17,7)
	closed_gate(17,7,R)
	update_story("k_abomasnow")
	way(17,7,R,"anistar",48,67)
	way(64,62,U,"center_anistar",11,19)
	way(11,19,D,"anistar",64,62)
	for gate in [[83,61,"zone_218",11,15],[99,61,"zone_219",9,13],[83,42,"zone_220",9,13],[105,25,"zone_221",9,13]]:
		way(gate[0],gate[1]+1,U,gate[2],gate[3],gate[4])
		way(gate[3],gate[4],D,"anistar",gate[0],gate[1]+1)
	if not seek(91,51):return
	await shot("east")
	closed_gate(99,40,U)
	update_story("k_anistar_rival")
	if not seek(99,42):return
	await shot("clock")
	way(99,40,U,"gym_anistar",19,46)
	way(19,46,D,"anistar",99,40)
	way(85,26,U,"zone_216",11,15)
	way(7,8,L,"zone_217",7,6)
	way(7,6,L,"zone_216",7,8)
	way(11,15,D,"anistar",85,26)
	if not seek(86,28):return
	await shot("coffee")
	if not seek(70,48):return
	await shot("quay")
	for dx in [-1,0,1]:
		way(64,48+dx,L,"anistar_sundial",84+dx,125)
		if not seek(97,107):return
		if dx==-1:
			var dial=world.find_child("Sundial",true,false)
			if not check(is_instance_valid(dial),"dial"):return
			dial.set_process(false)
			for pair in [[19,59],[20,0],[20,59],[21,0]]:
				dial.show_time(pair[0],pair[1])
				if check(dial.lit==(pair[0]==20),"dusk interval"):hours+=1
				if pair[0]==20 and pair[1]==0:await shot("evening")
			if not seek(95,107):return
			check(world._npc_at(Vector2i(95,106)).is_empty(),"early professor")
			update_story("ks_rival")
			await shot("professor")
			action("up")
			if not check(game._flags().get("ks_sundial",false),"bracelet upgrade"):return
			reload_walk()
		way(110+dx,125,D,"anistar",64,28+dx)
		way(64,28+dx,L,"anistar_sundial",110+dx,125)
		way(84+dx,125,D,"anistar",64,48+dx)
		docks+=2
	reload_walk()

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
	game._flags().merge({"k_starter":656,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await excursion()
	check(docks==6 and hours==4 and closed==2,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS MERIDIAN ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," lanes=",docks," closed=",closed," hours=",hours)
	quit(0 if issues.is_empty() else 1)
