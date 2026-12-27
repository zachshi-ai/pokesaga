extends "res://tools/test_unova_stations.gd"
## Only seed the trainer and leader results. Use actual switches,
## read each note and approach the museum through the north square.
var volumes:=0
var revivals:=0
var sets:=0

func inspect_box(x:int,y:int,key:String,phase:int)->void:
	seek(x,y)
	await photo(key)
	var art=world.find_child("UnovaMarks",true,false)
	if not art or art.phase!=phase:report("bad exhibit phase "+key)
	else:sets+=1

func follow_notes()->void:
	seek(12,8)
	postpone(D)
	if not issues.is_empty():return
	read_at(12,19,"up")
	if int(game._flags().get("u1_library_books",0))!=0:report("skipped a book")
	for pt in [[6,18],[5,10],[6,2],[12,18],[12,10]]:
		if not issues.is_empty():return
		if volumes==2 or volumes==4:
			read_at(7 if volumes==2 else 11,pt[1]+1,"up")
			if int(game._flags().get("u1_library_books",0))!=volumes:report("skipped a reader")
			progress("u1_trainer_88" if volumes==2 else "u1_trainer_87")
		read_at(pt[0],pt[1]+1,"up")
		volumes+=1
		if int(game._flags().get("u1_library_books",0))!=volumes:report("wrong clue "+str(volumes));return
		if volumes%2==0:resume()
		if volumes==1 or volumes==5:
			await inspect_box(9,10,"catalog"+str(volumes),volumes)
	resume()

func laboratory()->void:
	if not present(6,24,era+"_fossil"):return
	var side=load("res://core/unova_side.gd")
	var sample:String=side.item_name("COVER_FOSSIL")
	var before:int=game._bag_count(sample)
	side.give(game,"COVER_FOSSIL")
	action_from(6,26)
	press("取消","交给研究员")
	if game._bag_count(sample)!=before+1:report("spent sample on cancel");return
	action_from(6,26)
	press(sample,"交给研究员")
	game._close_all_dialogs()
	if game._bag_count(sample)!=before:report("did not consume sample");return
	revivals+=1
	resume()

func visit_museum(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_ghetsis":late,"u1_dream_mist":true,"u1_badge_1":true,
		"u1_n_museum":true,"u2_started":late,"u2_starter":501,"u2_badge_1":late,"u2_champion":late},true)
	var hall:=zone(18) if late else "bw_gym_nacrene"
	load_walk("nacrene",Vector2i(36,10))
	seek(36,8)
	game._refresh_hud()
	await photo("square")
	if not preload("walk_photo.gd").fits(world,-66):report("museum cropped")
	pass_at(36,6,U,"museum",11,27)
	laboratory()
	if not issues.is_empty():return
	read_at(5,19,"up")
	read_at(11,20,"up")
	if not late:await inspect_box(12,20,"before",0)
	else:present(18,24,"b2_museum_fossil")
	pass_at(12,3,U,hall,8,29)
	if not late:await follow_notes()
	else:
		read_at(5,19,"up")
		read_at(12,11,"up")
	if not issues.is_empty():return
	var pos:=4 if late else 5
	pass_at(12,8,D,19,pos,19)
	read_at(4,6,"up")
	resume()
	if not late:
		person(5,10,"u1_badge_2")
		game._flags().u1_badge_2=true
	seek(5,11)
	await photo("office")
	pass_at(pos,19,L,hall,12,8)
	pass_at(9,29,D,"museum",11,3)
	if not late:
		person(12,21,"u1_fossil_theft")
		person(9,21,"u1_fossil_theft_guest1")
		person(15,21,"u1_fossil_theft_guest2")
		await inspect_box(12,22,"missing",1)
		action_from(12,22)
		game._close_all_dialogs()
		if not game._flags().get("u1_fossil_theft",false):report("theft did not trigger");return
		resume()
		progress("u1_skull")
		progress("u1_skull_back")
		await inspect_box(12,21,"returned",0)
	pass_at(11,27,D,"nacrene",36,6)
	if not late:
		person(35,8,"u1_dowsing")
		person(37,8,"u1_dowsing_guest1")
		if not world._npc_at(world.player_pos).is_empty():report("pair on exit")
	resume()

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
	await visit_museum(false)
	if issues.is_empty():await visit_museum(true)
	Save.clear_test_slot()
	if volumes!=5 or sets!=5 or revivals!=2 or denied!=1:report("incomplete")
	print("UNOVA MUSEUM ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" notes=",volumes," exhibits=",sets," revivals=",revivals," closed=",denied," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
