extends "res://tools/test_unova_stations.gd"
## Fixtures seed combat outcomes. The steps, plate checks, doors,
## return to street, registration, and save cycles use the field UI.
var opened:=0
var declined:=0
var hosts:=0
var concerts:=0
var tours:=0

func setpiece(x:int,y:int,key:String)->void:
	if not seek(x,y):return
	game._refresh_hud()
	await photo(key)

func shutters()->void:
	leave(U,"bw_gym_striaton",11,42)
	if not world.map_data.unova_mechanisms.is_empty():report("obsolete teleport");return
	for i in 3:
		var y:=36-i*10
		var correct:int=[15,9,12][i]
		await setpiece(12,y+2,"closed"+str(i))
		if not issues.is_empty():return
		seek(12,y+1)
		var bad:=9 if correct!=9 else 15
		seek(bad,y)
		game._after_step()
		if int(game._flags().get("u1_curtains",0))!=i:report("wrong answer");return
		seek(12,y-1)
		for x in range(11,14):
			seek(x,y-1)
			if world.can_step(U):report("bypassed curtain "+str(i));return
			declined+=1
		seek(correct,y)
		game._after_step()
		if int(game._flags().get("u1_curtains",0))!=i+1:report("curtain stuck");return
		resume()
		await setpiece(12,y-1,"open"+str(i))
		seek(12,y-3)
		opened+=1
	await setpiece(12,4,"waiters")
	for x in [9,12,15]:
		if not world._npc_at(Vector2i(x,3)).has("unova_actor"):report("no leader");return
		hosts+=1
	pass_at(12,42,D,"striaton",52,11)

func gig()->void:
	game.toast.hide()
	load_walk("virbank",Vector2i(36,28))
	leave(U,zone(455),1,15)
	pass_at(8,1,U,"b2_gym_virbank",7,14)
	if world._npc_at(Vector2i(8,3)).get("role","")=="u2_badge_2":report("captain and performer coexist");return
	progress("u2_captain")
	person(8,3,"u2_badge_2")
	await setpiece(8,6,"music")
	for i in [178,179]:
		if not issues.is_empty():return
		var flag:="u2_trainer_"+str(i)
		if not world.npcs.any(func(n):return n.get("unova_trainer","")==flag):report("performer absent");return
		action_from(8,4)
		if game._dialogs.is_empty() or is_instance_valid(game.active_battle):report("ignored band");return
		game._close_all_dialogs()
		progress(flag)
		resume()
		concerts+=1
	await setpiece(8,4,"quiet")
	var art=world.find_child("UnovaMarks",true,false)
	if not art or art.phase!=3:report("both players still lit");return
	pass_at(8,14,D,455,8,1)
	pass_at(1,15,D,"virbank",36,28)

func courts(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":late,"u1_starter":495,"u1_school":true,
		"u1_dex":true,"u1_trainer_9":true,"u1_trainer_10":true,"u2_started":late,"u2_starter":501,
		"u2_badge_1":late,"u2_school":late,"u2_returns":late,"u2_pwt":late,"u2_champion":late},true)
	game.toast.hide()
	load_walk("striaton",Vector2i(52,11))
	if not late:
		await shutters()
		return
	leave(U,zone(7),10,18)
	await photo("cafe-arrival")
	for q in [[5,8,179,"伯特"],[13,10,85,"天桐"],[16,14,178,"寇恩"]]:
		var npc:Dictionary=world._npc_at(Vector2i(q[0],q[1]))
		if npc.is_empty() or npc.has("unova_actor"):report("restaurant");return
		if int(npc.unova_gfx)!=q[2] or npc.name!=q[3]:report("wrong chef "+str(npc));return
		read_at(q[0]-1,q[1],"right")
		hosts+=1
	for xy in [[6,10],[16,13],[6,16]]:read_at(xy[0],xy[1],"up")
	# At the middle of the table A reaches the diner. A single step to
	# the right must let the player inspect the dish without moving them.
	if not seek(7,16):return
	world.facing="up"
	game._on_action()
	if not str(game._last_dialog_lines()).contains("天桐调了两份沙拉"):report("table reading intercepted by diner")
	else:signs+=1
	if not snapshots.is_empty():
		for tick in 32:await process_frame
		await photo("cafe-salad")
	game._close_all_dialogs()
	await setpiece(11,13,"cafe")
	pass_at(11,18,D,"striaton",52,11)
	load_walk("aspertia",Vector2i(7,35))
	leave(U,zone(436),8,24)
	pass_at(9,2,U,"b2_gym_aspertia",13,23)
	await setpiece(15,14,"grounds")
	pass_at(13,23,D,436,9,2)
	pass_at(9,24,D,"aspertia",7,35)
	await gig()
	if not issues.is_empty():return
	game._flags().u2_badge_5=true
	load_walk("pwt",Vector2i(37,19))
	var at:Array=world.map_data.spawn
	if Vector2i(at[0],at[1])!=world.player_pos:report("pavilion arrival moved "+str(at))
	await preload("walk_photo.gd").save(self,"cup-forecourt")
	if not preload("walk_photo.gd").fits(world,62):report("pavilion roof cropped "+str(world.cam.position))
	if not seek(37,21) or not seek(37,18):return
	await preload("walk_photo.gd").save(self,"cup-gates")
	leave(U,zone(192),14,25)
	if not present(12,17,"b2_pwt"):return
	action_from(12,19)
	press("离开","宝可梦世界锦标赛")
	pass_at(14,2,U,193,41,14)
	await setpiece(17,16,"ring")
	resume()
	pass_at(41,15,R,192,14,2)
	pass_at(16,25,D,"pwt",37,18)
	tours+=1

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
	await courts(false)
	if issues.is_empty():await courts(true)
	Save.clear_test_slot()
	if tours!=1 or concerts!=2 or opened!=3 or declined!=9 or hosts!=6:report("incomplete")
	print("UNOVA COURTS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" gates=",opened," locks=",declined," hosts=",hosts," crew=",concerts," tours=",tours," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
