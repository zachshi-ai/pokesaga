extends "res://tools/test_unova_stations.gd"
## Route 7 to the bell and back. Validate the event that sends the leader
## home, both return controls and the optional apparition at the parapet.
var peals:=0

func pendulum(story_visit:bool)->void:
	if not issues.is_empty():return
	var ix:int=world.npcs.find_custom(func(n):return n.get("role","")=="belfry")
	if ix<0:report("missing bell");return
	var bell:Sprite2D=world._npc_nodes[2*ix+1]
	var swing:=Vector2.ZERO
	var cell:Vector2i=world.player_pos
	for tick in 250:
		if not game._escort_active:break
		await process_frame
		swing.x=minf(swing.x,bell.rotation)
		swing.y=maxf(swing.y,bell.rotation)
		if tick==8:await photo("swing" if story_visit else "second")
	if swing.x>-.2 or swing.y<.2 or not is_zero_approx(bell.rotation) or game._escort_active or world.player_pos!=cell:
		report("incorrect swing "+str(swing));return
	peals+=1
	game._close_all_dialogs()

func high_walk(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_badge_5":true,"u1_cave_n":true,
		"u1_ghetsis":late,"u2_started":late,"u2_starter":501 if late else 0,"u2_badge_5":late,"u2_professor":late,"u2_frigate_port":late},true)
	load_walk("7",Vector2i(11,9))
	await photo("approach")
	if not seek(14,2):return
	await photo("terrace")
	if late:
		var item:Dictionary=world.object_at(world.player_pos)
		if item.get("unova_item","")!="TINY_MUSHROOM":report("missing cache");return
		var label:String=load("res://core/unova_side.gd").item_name(item.unova_item)
		var old:int=game._bag_count(label)
		act("up")
		if not game._flags().get(item.flag,false) or game._bag_count(label)!=old+1:report("lost cache");return
		collected+=1
		resume()
	pass_at(11,9,U,"celestial",15,27)
	read_at(15,27,"left")
	seek(16,21)
	await photo("porch")
	seek(16,14 if not late else 9)
	await photo("flowers")
	pass_at(14,9,U,339,17,21)
	if not issues.is_empty():return
	read_at(17,21,"right")
	await photo("balcony")
	seek(8,16)
	seek(23,16)
	await photo("visitors")
	pass_at(19,21,D,340,16,8)
	read_at(16,9,"left")
	seek(22,16)
	await photo("lantern")
	var q:=Vector2i(21,20) if late else Vector2i(17,21)
	if not seek(q.x,q.y+1):return
	var medic:Dictionary=world._npc_at(q)
	if medic.get("unova_class","")!="Nurse":report("missing nurse "+str(medic).left(113));return
	await photo("nurse")
	game._flags()[medic.unova_trainer]=true
	world.refresh_story_actors(game._flags())
	game.save_data.party[0].hp=1
	act("up")
	if game.save_data.party[0].hp<=1:report("no healing");return
	healed+=1
	seek(11,15)
	resume()
	pass_at(13,11,U,341,16,19)
	read_at(16,19,"right")
	seek(9,16)
	seek(21,16)
	await photo("return")
	pass_at(17,20,D,342,21,13)
	read_at(20,13,"down")
	if not issues.is_empty():return
	await photo("wind")
	seek(16,20)
	if late:
		if not world._npc_at(Vector2i(16,22)).is_empty():report("early lakes");return
		game._flags().us_b2_lakes=true
		world.refresh_story_actors(game._flags())
		if not present(16,22,"b2_enc_481"):return
		await photo("lake")
		progress("us_b2_enc_481")
		if not world._npc_at(Vector2i(16,22)).is_empty():report("late lakes");return
	else:
		seek(16,15)
		person(16,14,"u1_tower")
		await photo("breeze")
		act("up")
		await pendulum(true)
		if not game._flags().get("u1_tower",false) or not world._npc_at(Vector2i(16,14)).is_empty():
			report("leader did not leave");return
	seek(16,12)
	await photo("summit")
	action_from(16,12)
	press("静静听风","轻轻敲响")
	if game._escort_active:report("cancel");return
	action_from(16,12)
	press("敲钟","轻轻敲响")
	await pendulum(false)
	resume()
	seek(11,13)
	await photo("west")
	seek(12,10)
	seek(20,10)
	pass_at(21,13,D,341,17,20)
	pass_at(16,19,D,340,13,11)
	pass_at(16,8,L,339,19,21)
	pass_at(17,21,D,"celestial",14,9)
	pass_at(16,27,D,"7",11,9)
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
	await high_walk(false)
	if issues.is_empty():await high_walk(true)
	Save.clear_test_slot()
	if transitions!=20 or peals!=3 or healed!=2 or signs!=10 or collected!=1:report("incomplete")
	print("UNOVA BELFRY ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" caches=",collected," bells=",peals," nurses=",healed," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
