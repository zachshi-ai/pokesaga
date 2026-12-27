extends "res://tools/test_unova_stations.gd"
## Complete the first film, walk to the other building and read the
## journal. Only the final dressing-room checks use a seeded collection.
var filming_complete:=false
var guards_checked:=0
var journal_read:=0

func advance_lines()->void:
	for i in 42:
		if game._dialogs.is_empty():return
		game._dialogs.back().advance()
	report("stuck dialog")

func show_history(success:bool)->void:
	if not issues.is_empty():return
	action_from(9,10)
	if game._dialogs.is_empty():report("no history");return
	var lines:String=str(game._dialogs.back().lines)
	if ("哈奇库侠" in lines and "成功上映" in lines)!=success:
		report("wrong bill "+lines.left(60));return
	journal_read+=1
	await photo("bill"+str(success))
	advance_lines()

func soundstage_tour()->void:
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_starter":501,"u2_badge_2":true},true)
	load_walk("film",Vector2i(31,50))
	if not seek(30,58):return
	await photo("rose_walk")
	if not seek(31,52):return
	await photo("entrance")
	for x in [42,43,47,48]:read_at(x,23,"up")
	read_at(31,9,"up")
	await photo("movie_set")
	if not seek(44,19):return
	await photo("marquee")
	leave(U,zone(574),14,30)
	game.toast.hide()
	game._refresh_hud()
	seek(15,11)
	await photo("audience")
	await show_history(false)
	pass_at(15,30,D,"film",44,19)
	pass_at(19,21,U,568,14,20)
	seek(3,6)
	if world.can_step(L):report("guard absent");return
	guards_checked+=1
	read_at(8,15,"up")
	await photo("wardrobe")
	seek(14,15)
	await photo("reception")
	pass_at(14,12,U,567,14,16)
	person(15,9,"u2_studio")
	person(13,9,"u2_studio_guest1")
	seek(15,11)
	await photo("actors")
	if not issues.is_empty():return
	action_from(15,10)
	advance_lines()
	press("正合我意！","利欧路小子")
	if not is_instance_valid(game.active_battle):report("no film");return
	var ui=game.active_battle
	ui.fast=true
	for i in 250:
		if not is_instance_valid(game.active_battle):break
		if ui.state=="menu":ui._on_move(0 if ui.battle.active_b==0 else 1)
		else:ui._process(2.)
	advance_lines()
	if not game._flags().get("u2_studio",false) or not game.save_data.get("unova_films",{}).get("0",{}).get("hit",false):
		report("not screened");return
	filming_complete=true
	resume()
	if not present(20,13,"b2_studios"):return
	if not world._npc_at(Vector2i(13,9)).is_empty():report("captain stayed");return
	action_from(20,14)
	press("查看上映记录","宝可坞")
	advance_lines()
	pass_at(15,16,D,568,14,12)
	pass_at(14,20,D,"film",19,21)
	pass_at(44,19,U,574,14,30)
	await show_history(true)
	pass_at(15,30,D,"film",44,19)
	pass_at(19,21,U,568,14,20)
	if not issues.is_empty():return
	var activities=load("res://core/unova_side_activities.gd")
	for i in range(1,activities.FILMS.size()):
		game.save_data.unova_films[str(i)]={"hit":i!=7,"turns":1}
	seek(3,6)
	resume()
	if world.can_step(L) or game._flags().get("us_dressing_room",false):report("one miss");return
	guards_checked+=1
	game.save_data.unova_films["7"].hit=true
	resume()
	if not game._flags().get("us_dressing_room",false):report("door never unlocked");return
	person(2,5,"unova_ambient_4")
	pass_at(2,6,L,586,17,16)
	guards_checked+=1
	for x in [6,10,14]:read_at(x,7,"up")
	read_at(16,14,"up")
	await photo("costumes")
	seek(10,11)
	await photo("dressing")
	pass_at(17,16,R,568,3,6)
	pass_at(14,20,D,"film",19,21)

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
	await soundstage_tour()
	Save.clear_test_slot()
	if not filming_complete or guards_checked!=3 or journal_read!=2 or signs!=10:report("incomplete")
	print("UNOVA STUDIO ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" film=",filming_complete," archive=",journal_read," guards=",guards_checked," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
