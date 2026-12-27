extends "res://tools/test_unova_stations.gd"
## Use the inscriptions, count the full 6 + 9 walk and compare the
## real stone doors with the key selector after each change of state.
var gates_checked:=0
var chamber_count:=0
var selections:=0

func archway(x:int)->void:
	if not seek(x,3):return
	if not world.step(U):report("sealed passage missing");return
	world.tick_walk(1.)
	if world.map_data.id!=current or game._dialogs.is_empty():report("bypass "+str(x));return
	game._close_all_dialogs()
	gates_checked+=1

func gateway(mid:String,where:Vector2i)->void:
	current=world.map_data.id
	if world.walking:world.tick_walk(1.)
	if current!="unova_"+mid or world.player_pos!=where or not world.warp_at(where).is_empty():report("landing at "+str(world.player_pos))

func hall(q:int,x:int,id:String)->void:
	pass_at(x,3,U,q,15,59)
	if not issues.is_empty():return
	if q<=610:
		if not seek(5 if q==609 else 25,43):return
		read_at(17 if q==609 else 16,25,"up")
		await photo("clue"+str(q))
		if not seek(25 if q==609 else 5,43):return
	else:
		if not present(15,14,id):return
		if not seek(15,15):return
		game.toast.hide()
		await photo(id)
	resume()
	pass_at(15,59,D,565,x,3)
	chamber_count+=1

func open_key(label:String,n:int)->void:
	if not present(12,5,"b2_ironkey"):return
	action_from(12,6)
	press(label,"使用哪一把")
	game._close_all_dialogs()
	if n:
		gateway(zone(n),Vector2i(15,58))
		if not seek(18,20):return
		act("up")
		gateway(zone(565),Vector2i(15,7))
		selections+=1
	else:
		if world.player_pos!=Vector2i(12,6) or current!=world.map_data.id:report("cancel left ruin")

func crypt(late:bool)->void:
	if late:
		load_walk("black_city",Vector2i(34,37))
		if not present(37,39,"b2_link_key"):return
		if not seek(37,40):return
		act("up")
		if not game._flags().get("us_b2_icekey",false) or game._bag_count("冰山钥匙")!=1:report("no ice key");return
		resume()
		load_walk(zone(508),Vector2i(27,40))
		leave(R,zone(565),12,26)
		await hall(612,19,"b2_enc_378")
		open_key("岩山之间",611)
		open_key("冰山之间",612)
		open_key("黑金之间",613)
		if game._bag_count("铁钥匙")!=1 or game._bag_count("冰山钥匙")!=1:report("key count")
		if not seek(15,7):return
		game.toast.hide()
		await photo("all")
		pass_at(12,26,L,508,27,40)
		return
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_champion":true},true)
	load_walk(zone(508),Vector2i(27,40))
	leave(R,zone(565),12,26)
	read_at(10,14,"up")
	read_at(20,14,"up")
	await hall(609,7,"")
	await hall(610,11,"")
	for x in [15,19,23]:archway(x)
	if not present(12,5,"b2_ironkey"):return
	read_at(12,6,"up")
	if not seek(15,5):return
	game.toast.hide()
	await photo("sealed")
	for i in 15:
		var d:=D if i<6 else R
		if not world.step(d):report("wrong seal route "+str(i));return
		world.tick_walk(1.)
		steps+=1
	if world.player_pos!=Vector2i(24,11):report("wrong clue");return
	act("up")
	if not game._flags().get("us_b2_ruin_switch",false):report("switch underfoot");return
	resume()
	archway(19)
	archway(23)
	await hall(611,15,"b2_enc_377")
	progress("us_b2_enc_377")
	archway(23)
	open_key("离开",0)
	if game._bag_count("铁钥匙")!=1:report("no key");return
	resume()
	await hall(613,23,"b2_enc_379")
	progress("us_b2_enc_379")
	archway(19)
	pass_at(12,26,L,508,27,40)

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
	await crypt(false)
	if issues.is_empty():await crypt(true)
	Save.clear_test_slot()
	if gates_checked!=7 or chamber_count!=5 or selections!=3:report("incomplete")
	print("UNOVA SEALS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" rooms=",chamber_count," locks=",gates_checked," keys=",selections," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
