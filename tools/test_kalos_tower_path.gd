extends "res://tools/test_kalos_coast.gd"
## Cross the causeway and verify all lanes of the tower entry.
var annex_doors:=0
func hall_stairs()->void:
	for left in [6,26]:
		var mid:String="zone_183" if left==6 else "zone_185"
		for dx in [-1,0,1]:
			way(left+dx,22,U,mid,8+dx,13)
			if not seek(8,9):return
			if dx==0:await shot(mid)
			way(8+dx,13,D,"mastery",left+dx,22)
			annex_doors+=1
	for left in [7,25]:
		var mid:String="zone_184" if left==7 else "zone_186"
		way(left,12,U,mid,7,13)
		if not seek(7,9):return
		await shot(mid)
		way(7,13,D,"mastery",left,12)
		annex_doors+=1

func circuit()->void:
	place("reflection",60,45)
	way(60,45,U,"shalour",51,135)
	if not seek(51,119):return
	await shot("town")
	way(51,117,U,"center_shalour",11,19)
	way(11,19,D,"shalour",51,117)
	if not seek(33,85):return
	await shot("pier")
	if not seek(41,99):return
	await shot("steps")
	if not seek(41,57):return
	reload_walk()
	await shot("neck")
	if not seek(41,42):return
	await shot("keep")
	way(41,41,U,"mastery",13,28)
	if not seek(16,17):return
	await shot("master")
	await hall_stairs()
	closed_gate(16,5,U)
	update_story("k_gurkinn")
	update_story("k_ring_rival")
	way(13,28,D,"shalour",41,41)
	if not seek(13,95):return
	await shot("gym")
	way(13,94,U,"gym_shalour",19,46)
	update_story("k_badge_3")
	way(19,46,D,"shalour",13,94)
	way(41,41,U,"mastery",13,28)
	way(16,5,U,"mastery_summit",84,130)
	if not seek(84,120):return
	await shot("summit")
	if not seek(84,112):return
	reload_walk()
	await shot("view")
	way(84,130,D,"mastery",16,5)
	way(13,28,D,"shalour",41,41)
	if not seek(41,87,true) or not seek(43,64):return
	if not seek(55,65,true):return
	await shot("sea")
	if not seek(41,63,true) or not seek(83,117):return
	way(83,117,R,"zone_173",4,7)
	closed_gate(17,7,R)
	way(4,7,L,"shalour",83,117)
	way(51,135,D,"reflection",60,45)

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
	game._flags().merge({"k_starter":656,"k_dressed":true,"k_rules":true,"k_skates":true,
		"k_stones":true,"k_geosenge":true,"k_korrina_duo":true,"k_reflection":true,"k_badge_2":true,"k_hm_3":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,127])]
	await circuit()
	check(closed==2 and annex_doors==8,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS TOWER_PATH ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," closed=",closed," doors=",annex_doors," surf=",afloat)
	quit(0 if issues.is_empty() else 1)
