extends "res://tools/test_unova_coaster.gd"
## On both sides of the time skip the path from the city returns to the
## same door. Only the second visit should put a handset on the pavement.
var Calls
const Fair=preload("res://core/unova_funfair.gd")
const SIGNALS=["nimbasa","driftveil","mistralton","lacunosa","undella","lentimas","5","6","7","9"]
var rides:=0
var samples:=0
var incoming:=0
var outgoing:=0
var company:=0

func circle_test(label:String,guest:=false)->void:
	if not issues.is_empty():return
	if not game._escort_active:report("not boarding");return
	var wheel
	for ground in world._tile_nodes:
		if ground.has_node("Fairground"):wheel=ground.get_node("Fairground")
	if wheel==null or not wheel.boarding:report("no wheel");return
	var at:Vector2i=world.player_pos
	var zoom:Vector2=world.cam.zoom
	var original_turns:int=wheel.turns
	var quadrants:=0
	var aboard:=0
	for i in 540:
		await process_frame
		if not game._escort_active:break
		if world.player_pos!=at or world.walking:report("moved on trip");return
		samples+=1
		if wheel.passenger<0:continue
		if world._player_sprite.visible or world._player_shadow.visible:report("left on pavement");return
		if guest!=(wheel.companion!=null):report("wrong guest "+label);return
		var arm:Vector2=wheel.cabin_point(wheel.passenger)-Fair.HUB
		if absf(arm.length()-Fair.RADIUS)>1:report("unhitched cabin");return
		quadrants|=1<<int(floorf(fposmod(arm.angle(),TAU)*4/TAU))
		aboard+=1
		if aboard==155:await shoot(label+"-top")
	if game._escort_active or wheel.turns!=original_turns+1 or quadrants!=15:report("interrupted turn");return
	if world.player_pos!=at or world.cam.zoom!=zoom or not world._player_sprite.visible or not world._player_shadow.visible:report("did not restore")
	rides+=1
	if guest:company+=1

func call_site(mid:String)->void:
	if not issues.is_empty():return
	var m:Dictionary=db.load_map("unova","unova_"+mid)
	load_walk(mid,vec(m.spawn))
	if world.is_blocked(world.player_pos):report("phone route spawn "+mid)
	if world.npcs.any(func(n):return n.get("unova_side","") in ["b2_meet_yancy","b2_dropphone"]):report("actor in wrong zone")

func collect_calls()->void:
	for key in SIGNALS:
		call_site(key)
		if not issues.is_empty():return
		var next:=0
		for d in [L,D,U,R]:
			if world.can_step(d) and world.warp_at(world.player_pos+d).is_empty():
				world.step(d)
				world.tick_walk(1.)
				game._after_step()
				next=1
				steps+=1
				break
		if next!=1 or game.save_data.get("us_call_areas",[]).size()!=incoming+1:
			report("no incoming call in "+key+" at "+str(world.player_pos)+" "+str(game.save_data.get("us_call_areas",[])));return
		incoming+=1
		game._close_all_dialogs()
		if Calls.step(game):report("repeat incoming")
		if game._flags().get("us_b2_has_number",false)!=(incoming==10):report("wrong number trigger")

func tour_park(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	var f:Dictionary=game._flags()
	if late:f.merge({"u1_ghetsis":true,"u2_started":true,"u2_badge_3":true,"u2_colress_4":true},true)
	else:f.merge({"u1_started":true,"u1_badge_3":true,"u1_father":true},true)
	load_walk("nimbasa",Vector2i(51,44))
	leave(R,zone(64),10,12)
	read_at(14,12,"up")
	seek(22,17)
	await shoot(era+"-garden")
	read_at(37,12,"up")
	seek(39,13)
	await shoot(era+"-front")
	if late:
		if not present(38,18,"b2_dropphone"):return
		if not world._npc_at(Vector2i(54,16)).is_empty():report("met early");return
		seek(38,19)
		await shoot("handset")
		act("up")
		if not game._flags().get("us_b2_phone",false) or game._bag_count("遗忘物")!=1:report("no handset");return
		if not world._npc_at(Vector2i(38,18)).is_empty():report("duplicate handset")
		resume()
		seek(71,13)
		await shoot("stage-street")
		seek(84,23)
		await shoot("star-street")
		seek(59,24)
	else:
		person(53,16,"u1_ferris")
		person(48,16,"u1_ferris_guest1")
		person(46,16,"u1_father_46_16")
		seek(53,17)
		await shoot("meeting")
		Fair.board(game,"u1_ferris")
		await circle_test("N",true)
		progress("u1_ferris")
		for col in [46,48,53]:
			if not world._npc_at(Vector2i(col,16)).is_empty():report("crowd did not disperse");return
	if not seek(56,16):return
	world.facing="up"
	game._on_action()
	press("先不坐","摩天轮")
	if game._escort_active:report("did not cancel")
	game._on_action()
	press("乘坐一圈","摩天轮")
	await circle_test(era)
	resume()
	pass_at(10,12,L,"nimbasa",51,44)

func appointment()->void:
	collect_calls()
	if not issues.is_empty():return
	load_walk("nimbasa",Vector2i(51,44))
	leave(R,zone(64),10,12)
	if not present(54,16,"b2_meet_yancy") or not seek(54,17):return
	await shoot("yancy")
	act("up")
	if not game._flags().get("us_b2_returned_phone",false) or game._bag_count("遗忘物")!=0 or game._bag_count("即时通讯器")!=1:report("phone not returned");return
	pass_at(10,12,L,"nimbasa",51,44)
	for i in 20:
		call_site(SIGNALS[i%SIGNALS.size()])
		if not issues.is_empty():return
		for j in 2:
			if not Calls.use_item(game,"即时通讯器"):report("call disabled");return
			game._close_all_dialogs()
		outgoing+=1
		if int(game._flags().get("us_outgoing",0))!=outgoing:report("wrong outgoing count");return
	load_walk("nimbasa",Vector2i(51,44))
	leave(R,zone(64),10,12)
	if not seek(54,17):return
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("trade before league");return
	game._close_all_dialogs()
	progress("u2_champion")
	game._on_action()
	press("一起去","和琉璃")
	await circle_test("couple",true)
	press("%s  Lv.65"%game.save_data.party[0].name,"用一只伙伴交换")
	press("交换","将")
	game._close_all_dialogs()
	if game._flags().get("us_yancy_trades",0)!=1:report("no trade")
	resume()
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty():report("repeated trade");return
	game._close_all_dialogs()
	pass_at(10,12,L,"nimbasa",51,44)

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Calls=load("res://core/unova_side_activities.gd")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,65,[33,57,70,15])]
	world=game.world
	await tour_park(false)
	if issues.is_empty():await tour_park(true)
	if issues.is_empty():await appointment()
	Save.clear_test_slot()
	if rides!=4 or company!=2 or incoming!=10 or outgoing!=20 or transitions!=8:report("incomplete")
	print("UNOVA WHEEL ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" rides=",rides," frames=",samples," guests=",company," incoming=",incoming," outgoing=",outgoing,
		" signs=",signs," saves=",restores)
	game.queue_free()
	for frame in range(20):await process_frame
	quit(0 if issues.is_empty() else 1)
