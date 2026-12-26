extends "res://tools/test_unova_stations.gd"
## Two desert crossings via normal field input. Exercise the five individual
## stones in a non-numeric order, plus migration of old count-only saves.
const BUN:="愤怒馒头"
var awakenings:=0
var digs:=0

func treatment(late:bool)->void:
	if not seek(81,75):return
	var medic:Dictionary=world._npc_at(Vector2i(81,74))
	if medic.get("unova_class","")!=("Nurse" if late else "Doctor"):
		report("missing medic");return
	await photo("clinic")
	game._flags()[medic.unova_trainer]=true
	world.refresh_story_actors(game._flags())
	game.save_data.party[0].hp=1
	act("up")
	if game.save_data.party[0].hp<=1:report("no healing");return
	healed+=1

func buy()->void:
	if not issues.is_empty():return
	var balance:=int(game.save_data.money)
	var n:=int(game._bag_count(BUN))
	action_from(75,49)
	press("买一个","带些")
	game._close_all_dialogs()
	if game._bag_count(BUN)!=n+1 or game.save_data.money!=balance-300:report("bungled sale")

func votives()->void:
	if not issues.is_empty():return
	var f:Dictionary=game._flags()
	var sites:Array=world.map_data.votive_sites
	for q in sites:
		var stone:Dictionary=world._npc_at(vec(q))
		if stone.get("field_prop","")!="sand_votive" or stone.has("unova_side"):report("early awakening");return
	seek(61,34)
	f.u1_ghetsis=true
	world.refresh_story_actors(f)
	await photo("votives")
	if not present(60,33,"bw_ragebar"):return
	seek(60,34)
	act("up")
	if game._bag_count(BUN)!=1 or not world._npc_at(Vector2i(60,33)).is_empty():
		report("professor never left");return
	game.save_data.money=2000
	for i in 4:buy()
	if not issues.is_empty():return
	var seen:={}
	for i in [4,2,0,3,1]:
		var at:=vec(sites[i])
		if not present(at.x,at.y,"bw_statue"):return
		action_from(at.x,at.y+1)
		if i==4:
			press("取消","用愤怒馒头")
			if game._bag_count(BUN)!=5:report("cancelled item spent");return
			action_from(at.x,at.y+1)
		press("使用","用愤怒馒头")
		if not issues.is_empty():return
		if not is_instance_valid(game.active_battle):report("no battle");return
		var enemy:Dictionary=game.active_battle.battle.cur_b()
		if int(enemy.get("species_id",0))!=555 or int(enemy.get("level",0))!=35:
			report("wrong visitor "+str(enemy).left(160));return
		# Finish by retreat so the exercise never depends on capture RNG.
		game.active_battle.finished.emit("fled")
		await process_frame
		game._close_all_dialogs()
		seen[i]=true
		awakenings+=1
		resume()
		if not issues.is_empty():return
		if game._bag_count(BUN)!=5-seen.size() or int(game._flags().get("us_bw_statue",0))!=awakenings:
			report("bad accounting");return
		for j in sites.size():
			var missing:bool=world._npc_at(vec(sites[j])).is_empty()
			if missing!=seen.has(j):report("wrong statue cleared");return
	seek(61,33)
	await photo("empty-plinths")
	for i in 6:
		if Side.awakened({"us_bw_statue":i})!=(1<<i)-1:report("old credit")
	var merged:Array=db.normalize_bag([{"name":"RageCandyBar","count":2},{"name":BUN,"count":1}])
	if merged.size()!=1 or merged[0].name!=BUN or merged[0].count!=3:report("old candy")

func sands(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_starter":495,"u1_badge_3":true,"u1_ghetsis":late,
		"u2_started":late,"u2_starter":501 if late else 0,"u2_badge_3":late,"u2_colress":late,"u2_champion":late},true)
	load_walk("4",Vector2i(17,32))
	arrival(U,"desert",49,31,false)
	read_at(47,14,"left")
	read_at(22,12,"up")
	seek(18,10)
	await photo("gate")
	pass_at(18,9,U,159,4,13)
	pass_at(4,2,U,158,82,82)
	read_at(78,81,"up")
	await treatment(late)
	read_at(73,48,"up")
	read_at(32,47,"up")
	if not seek(17,63):return
	if not seek(11,82):return
	resume()
	if not seek(17,63):return
	digs+=1
	read_at(24,33,"up")
	seek(27,33)
	await photo("west")
	if late:
		if seek(27,32) and world.step(U):report("buried entrance live");return
	else:
		pass_at(27,32,U,190,15,20)
		leave(D,zone(158),27,32)
	read_at(53,38,"up")
	if not late:await votives()
	else:
		if world.npcs.any(func(n):return n.has("votive_index")):report("period leak");return
		seek(61,32)
		await photo("gatehouse")
	pass_at(61,30,U,"relic",24,23)
	leave(D,zone(158),61,30)
	pass_at(82,82,D,159,4,2)
	pass_at(4,13,D,"desert",18,9)
	seek(49,31)
	arrival(D,"4",17,32,false)

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Side=load("res://core/unova_side.gd")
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
	await sands(false)
	if issues.is_empty():await sands(true)
	Save.clear_test_slot()
	if awakenings!=5 or healed!=2 or digs!=2 or transitions!=18:report("incomplete")
	print("UNOVA DESERT ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions," medics=",healed,
		" west_paths=",digs," statues=",awakenings," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
