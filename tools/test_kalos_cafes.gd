extends "res://tools/test_kalos_tides.gd"
var counters:=0
var escorts:=0
var signs_seen:=0
var prints_seen:=0

func screen_label(part:String)->void:
	if not snapshots or not issues.is_empty():return
	for tick in 2:await process_frame
	var layer=world.find_child("ExitSigns",true,false)
	if check(layer!=null and str(layer.nearby.get("kalos_label","")).contains(part),"wrong address "+part):
		await RenderingServer.frame_post_draw
		var bounds:Rect2i=Rect2i(layer.plate)
		var output:Image=root.get_texture().get_image()
		var px:Vector2=Vector2(output.get_size())/root.get_visible_rect().size
		bounds=Rect2i(Vector2(bounds.position)*px,Vector2(bounds.size)*px)
		var actual:=0
		for x in range(bounds.position.x,bounds.end.x):
			for y in range(bounds.position.y,bounds.end.y):
				var ink:Color=output.get_pixel(x,y)
				if ink.r>0.84 and ink.g>0.85 and ink.b>0.64:actual+=1
		if check(actual>=42,"sign hidden "+part+" "+str(actual)+" "+str(bounds)):signs_seen+=1

func sets()->void:
	place(S,159,133)
	await screen_label("摄影棚")
	await shot("sign")
	way(159,133,U,"zone_107",12,33)
	if not seek(12,25):return
	action("up")
	if not seek(3,28):return
	await screen_label("录制厅")
	way(3,28,L,"zone_108",14,33)
	for pos in [[10,23],[21,13],[32,23]]:
		if not seek(pos[0],pos[1]):return
		await shot("film"+str(pos[0]))
		prints_seen+=1
	way(14,33,D,"zone_107",3,28)
	way(12,33,D,S,159,133)

func photos()->void:
	place(W,30,78)
	way(30,78,U,"zone_124",6,15)
	if not seek(7,10):return
	for x in [28,49,70,90]:
		if not seek(x,7):return
		action("up")
		prints_seen+=1
		if x==49:
			reload_walk()
			await shot("river")
	for data in [[91,11,"down","雪水",70],[73,11,"right","春汛",49],[52,11,"right","林间小路",28],
			[31,11,"right","东侧茶室",90],[91,11,"down","入口",7],[7,10,"up","东侧茶室",90]]:
		if not seek(data[0],data[1]):return
		action(data[2])
		if not press(data[3]):return
		if not check(world.player_pos==Vector2i(data[4],10 if data[4]==7 else 8),"destination "+str(data)):return
		reload_walk()
		escorts+=1
	way(6,15,D,W,30,78)

func cafes()->void:
	for row in [[B,141,22,119,6,13,5,9],[E,78,102,120,7,14,5,10],[E,96,84,121,7,14,12,11],
			[E,88,163,129,7,14,8,9],[B,178,17,130,7,14,12,9],[P,108,123,131,7,14,5,10],
			[P,104,76,132,7,14,10,9],[B,129,59,133,7,14,11,10],[B,115,15,134,8,15,5,10],
			[W,8,121,142,7,14,11,10],[B,183,46,143,7,14,11,10],[N,121,31,149,11,16,15,11],
			[P,82,87,150,7,14,11,11],[N,39,131,151,7,14,5,10]]:
		var n:int=row[3]
		var name:String={120:"victory_cafe",134:"herboriste_shop"}.get(n,"zone_"+str(n))
		place(row[0],row[1],row[2])
		if n==130:
			await screen_label("滑轮咖啡馆")
			await shot("skate")
		way(row[1],row[2],U,name,row[4],row[5])
		if not seek(row[6],row[7]):return
		if n==151:
			game.save_data.party[0].hp=3
			game.save_data.kalos_style=89
			action("up")
			if not check(game.save_data.party[0].hp==3,"premature tea"):return
			game.save_data.kalos_style=90
		world.facing="up"
		game._on_action()
		if not check(not game._dialogs.is_empty(),"no clerk"):return
		game._close_all_dialogs()
		if n==151 and not check(game.save_data.party[0].hp>3,"tea"):return
		if n==130:
			if not seek(8,10):return
			await shot("spin")
			action("up")
			if not check(game._flags().get("ks_trick_spin",false),"spin"):return
		if n==119:await shot("bowl")
		counters+=1
		way(row[4],row[5],D,row[0],row[1],row[2])

func trek()->void:
	await sets()
	await photos()
	await cafes()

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
	game._flags().merge({"k_starter":656,"k_plant":true,"k_prism":true,"k_rules":true,"k_dressed":true,"k_dex_helpers":true,"k_badge_1":true,"k_badge_2":true,"k_badge_3":true,"k_hm_1":true,"k_hm_3":true,"k_hm_4":true,"k_factory_reward":true,"k_skates":true},true)
	for n in range(1,890):game._flags()["k_trainer_"+str(n)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[70,57,15,249])]
	await trek()
	check(counters==14 and escorts==6 and prints_seen==7,"incomplete")
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	print("KALOS CAFES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
			" saves=",saves," counters=",counters," guided=",escorts," sets=",prints_seen," signs=",signs_seen)
	quit(0 if issues.is_empty() else 1)
