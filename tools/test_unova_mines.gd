extends "res://tools/test_unova_trails.gd"
## Continuous circuit from the city. No solved board fixture and no
## teleport within the galleries. Return on each numbered pair.
var rides:=0
var album:=""

func station_shot(n:int)->void:
	if album.is_empty() or not issues.is_empty():return
	game._refresh_hud()
	game.toast.hide()
	await process_frame
	await RenderingServer.frame_post_draw
	var file:=album.path_join("platform-%02d.png"%n)
	if root.get_texture().get_image().save_png(file)!=OK:report("no capture")
var shoves:=0

func crew(x:int,y:int,d:Vector2i,line:int)->void:
	if not seek(x,y):return
	var staff:Dictionary=world._npc_at(world.player_pos+d)
	if staff.get("name","")!="矿车调度员" or not (str(line)+"号") in str(staff.get("lines","")):
		report("no guide for "+str(line)+" at "+str(world.player_pos+d));return
	world.facing=DIR[d]
	game._on_action()
	if game._dialogs.is_empty():report("guide silent")
	game._close_all_dialogs()
	talks+=1

func ride(x:int,y:int,d:Vector2i,number:int,u:int,v:int)->void:
	if not seek(x,y):return
	var car:Dictionary=world.warp_at(world.player_pos+d)
	if car.get("source_warp")!="minecart":report("no car at "+str(world.player_pos+d));return
	await station_shot(rides)
	leave(d,zone(number),u,v)
	if not issues.is_empty():return
	resume()
	rides+=1

func shove(x:int,y:int,d:Vector2i,n:int)->void:
	if not seek(x,y):return
	for i in n:
		if world.object_at(world.player_pos+d).get("kind")!="boulder":report("rock missing");return
		act(DIR[d])
		if not world.step(d):report("push failed");return
		world.tick_walk(1.)
		steps+=1
		shoves+=1

func worksite()->void:
	var campaign=load("res://core/unova_campaign.gd")
	game._flags().u2_champion=false
	for row in [["driftveil",7,8,506],[zone(333),25,25,507],[zone(203),21,24,508]]:
		var to={"map":"unova_"+zone(row[3]),"region":"unova"}
		if campaign.gate(to,game._flags(),{"id":"unova_"+row[0]}).is_empty():
			report("unguarded gallery "+str(row));return
		var pos:=Vector2i(row[1],row[2])
		load_walk(row[0],pos)
		var d:=Vector2i.UP if row[3]==506 else Vector2i.RIGHT if row[3]==507 else Vector2i.DOWN
		if not world.step(d):report("blocked arrival test "+str(row));return
		world.tick_walk(1.)
		if world.map_data.id!=current or game._dialogs.is_empty():report("walked in early "+str(row));return
		game._close_all_dialogs()
		if not world.step(-d):report("cannot back out "+str(row));return
		world.tick_walk(1.)
		denied+=1
	for i in [506,507,508,565]:
		if not campaign.gate({"map":"unova_"+zone(508)},game._flags(),{"id":"unova_"+zone(i)}).is_empty():
			report("stranded save")
	game._flags().u2_champion=true

func trip()->void:
	era="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_champion":true,
		"u2_charles":true,"u2_ghetsis":true,"u2_hm_4":true,"u2_hm_3":true,"u2_surf":true},true)
	db.set_unova_era(era)
	worksite()
	load_walk("driftveil",Vector2i(7,8))
	leave(Vector2i.UP,zone(506),16,59)
	crew(28,39,Vector2i.UP,1)
	await ride(26,38,Vector2i.RIGHT,507,26,14)
	crew(28,15,Vector2i.UP,1)
	await ride(26,14,Vector2i.RIGHT,506,26,38)
	seek(4,13)
	leave(Vector2i.LEFT,zone(507),23,45)
	# Use the western rail and follow the gallery, leaving its boulders for later.
	seek(8,45)
	seek(8,21)
	seek(15,12)
	leave(Vector2i.UP,zone(508),15,92)
	crew(20,34,Vector2i.LEFT,2)
	await ride(19,36,Vector2i.UP,506,16,8)
	crew(17,6,Vector2i.LEFT,2)
	shove(17,23,Vector2i.DOWN,2)
	shove(19,13,Vector2i.RIGHT,2)
	crew(25,15,Vector2i.UP,3)
	await ride(24,15,Vector2i.UP,508,56,85)
	crew(57,83,Vector2i.LEFT,3)
	crew(59,91,Vector2i.UP,4)
	await ride(57,90,Vector2i.RIGHT,508,25,73)
	crew(27,72,Vector2i.DOWN,4)
	seek(23,66,true)
	resume()
	seek(27,60,true)
	act("left")
	if not game._flags().get("u_b2_pick_8122",false):report("missing iron")
	seek(27,56)
	leave(Vector2i.RIGHT,zone(508),37,88)
	shove(39,88,Vector2i.RIGHT,2)
	crew(48,87,Vector2i.LEFT,5)
	await ride(47,89,Vector2i.UP,508,25,48)
	crew(27,49,Vector2i.UP,5)
	shove(19,48,Vector2i.LEFT,1)
	await ride(25,48,Vector2i.RIGHT,508,47,89)
	seek(37,88)
	leave(Vector2i.LEFT,zone(508),27,56)
	seek(25,73,true)
	await ride(25,73,Vector2i.RIGHT,508,57,90)
	await ride(56,85,Vector2i.UP,506,24,15)
	await ride(16,8,Vector2i.UP,508,19,36)
	seek(15,92)
	leave(Vector2i.DOWN,zone(507),15,12)
	seek(8,21)
	seek(23,45)
	leave(Vector2i.RIGHT,zone(506),4,13)
	seek(16,59)
	leave(Vector2i.DOWN,"driftveil",7,8)

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,70])]
	world=game.world
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():
		album=args[0]
		DirAccess.make_dir_recursive_absolute(album)
	await trip()
	Save.clear_test_slot()
	if denied!=3 or rides!=10 or talks!=10 or restores!=11 or shoves!=7 or transitions!=18:report("short trip")
	print("UNOVA MINES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" closed=",denied," cars=",rides," crew=",talks," pushes=",shoves," saves=",restores)
	quit(0 if issues.is_empty() else 1)
