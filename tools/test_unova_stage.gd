extends "res://tools/test_unova_stations.gd"
## Carry one prop case from the house visits to both musical programmes.
## Test a first run, an old name and the box from a previous performance.
var Dance
var plays:=0
var recoveries:=0

func boxes()->int:
	return game._bag_count("物品箱")+game._bag_count("装饰物盒")

func play_show(which:int)->void:
	if not issues.is_empty() or not present(14,11,era+"_musical"):return
	action_from(14,12)
	press("%s  Lv.65"%game.save_data.party[0].name,"选择登台")
	press(Dance.SONGS[which],"想参加")
	press(Dance.PROPS[which][0],"为")
	for i in [which,(which+1)%4,which]:
		press(["潇洒亮相","轻盈转身","甜蜜挥手","活力跳跃"][i],Dance.SONGS[which])
	if not issues.is_empty():return
	plays+=1
	game._close_all_dialogs()
	if boxes()!=1 or game.save_data.get("unova_dances",0)!=plays or not Dance.PROPS[which][1] in game.save_data.get("unova_props",[]):
		report("missing reward or duplicate case");return
	resume()
	if boxes()!=1:report("box loss")
	if not Dance.use_item(game,"装饰物盒" if game._bag_count("装饰物盒")==1 else "物品箱"):report("case won't open");return
	game._close_all_dialogs()
	recoveries+=1

func neighbourhood(late:bool)->void:
	era="b2" if late else "bw"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_bike":true,"u1_badge_3":true,"u1_ghetsis":late,
		"u2_started":late,"u2_colress_4":late,"u2_subway":late,"u2_badge_3":late},true)
	load_walk("nimbasa",Vector2i(15,40))
	for n in [88,94]:
		var x:=15 if n==88 else 22
		pass_at(x,40,U,n,6,9)
		read_at(6,3,"up")
		if not late and n==88:
			if not present(4,3,"bw_strength"):return
			seek(4,4)
			act("up")
			if not game._flags().get("u1_hm_4",false) or game._bag_count(Field.machine_name(game,4,true))!=1:
				report("no strength");return
			act("up")
			if game._bag_count(Field.machine_name(game,4,true))!=1:report("duplicate machine")
		if n==94:
			var animal:=Vector2i(11,5) if late else Vector2i(2,4)
			if world._npc_at(animal).get("name","")!="步哨鼠":report("absent companion");return
			read_at(animal.x,animal.y+1,"up")
			seek(7,7)
		await photo("flat-"+str(n))
		pass_at(7,2,R,n+1,11,2)
		read_at(3 if n==88 else 5,3,"up")
		for npc in world.npcs:
			var who:String={21:"小住户",28:"长者",45:"奶奶",13:"小观众"}.get(int(npc.get("unova_gfx",-1)),"")
			if who=="" or not npc.has("unova_local_id"):continue
			if npc.name!=who:report("wrong tenant "+str(npc));return
			var pos:=vec(npc.at)
			for d in [D,R,L,U]:
				if world.is_blocked(pos+d) or not world.warp_at(pos+d).is_empty():continue
				read_at(pos.x+d.x,pos.y+d.y,DIR[-d])
				break
		await photo("upstairs-"+str(n))
		resume()
		pass_at(11,2,L,n,7,2)
		pass_at(7,9,D,"nimbasa",x,40)
		homes+=2
	pass_at(15,52,U,93,6,12)
	read_at(6,3,"up")
	read_at(7,10,"up")
	pass_at(8,12,D,"nimbasa",15,52)
	pass_at(49,18,U,77,13,19)
	read_at(3,17,"down")
	read_at(3,9,"up")
	read_at(24,9,"up")
	if not late:
		person(13,13,"u1_musical")
		seek(13,14)
		await photo("bianca")
		act("up")
		if not game._flags().get("u1_musical",false) or boxes()!=1:
			report("missed invitation "+str(world._npc_at(Vector2i(13,13))).left(120));return
		if not world._npc_at(Vector2i(13,13)).is_empty():report("cast left behind")
		play_show(0)
		# Simulate a save made with the previous key label.
		game._consume_item("物品箱")
		game._give_item("装饰物盒",1,"key")
		resume()
		play_show(1)
	else:
		if boxes()!=1:report("case not shared")
		play_show(2)
		play_show(3)
	seek(14,6)
	await photo("stage")
	pass_at(14,19,D,"nimbasa",49,18)

func run()->void:
	var args:=OS.get_cmdline_user_args()
	if args.size()>0 and args[0].is_absolute_path():
		snapshots=args[0]
		DirAccess.make_dir_recursive_absolute(snapshots)
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Dance=load("res://core/unova_side_activities.gd")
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
	await neighbourhood(false)
	if issues.is_empty():await neighbourhood(true)
	Save.clear_test_slot()
	if plays!=4 or recoveries!=4 or homes!=8 or boxes()!=1 or transitions!=24:report("incomplete")
	print("UNOVA STAGE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions," shows=",plays,
		" homes=",homes," prop_cases=",boxes()," decorations=",game.save_data.get("unova_props",[]).size(),
		" signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
