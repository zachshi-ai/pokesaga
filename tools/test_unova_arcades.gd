extends "res://tools/test_unova_facings.gd"
## Read the route board, visit each advertised storefront on foot
## and return to the square through the same arch.
const STREETS={
	31:["道馆街",9,16,9,[[6,32,56,R],[25,48,"gym",L]]],
	32:["北街",13,16,12,[[21,36,58,L],[10,42,49,R],[21,43,60,L]]],
	33:["时尚街",12,16,16,[[22,40,43,L]]],
	34:["飞云街",9,16,15,[[7,32,54,R],[25,46,47,L]]],
	35:["窄巷",15,29,16,[[20,46,53,L]]]}
var signs_read:=0
var visitors:=0

func catch_up()->void:
	if not seek(13,17):return
	leave(U,"castelia_gate_north",4,13)
	if not issues.is_empty():return
	if world._npc_at(Vector2i(5,13)).get("role","")!="u2_dowsing":
		report("guide absent");return
	world.facing="right"
	game._on_action()
	game._close_all_dialogs()
	if not game._flags().get("u2_dowsing",false) or game._bag_count("探宝器")<1:
		report("no instrument");return
	if not world._npc_at(Vector2i(5,13)).is_empty():
		report("visitor stayed on sill");return
	visitors+=1
	leave(D,zone(32),13,17)

func inspect_era(late:bool)->void:
	walking_party(late)
	game._flags().merge({"u1_munna_back":true,"u2_burgh":late,"u2_sewers":late,
		"u2_iris_port":late,"u2_colress":late,"u2_gym_open":late},true)
	for id in STREETS:
		var road_name:=zone(id)
		var spec:Array=STREETS[id]
		var at:=Vector2i(spec[1],spec[2])
		load_walk(road_name,Vector2i(spec[3],62))
		if not seek(at.x+2,at.y+1):return
		await photo("-arch-"+str(id))
		world.facing="up"
		world.step_interact()
		if not world.last_event.begins_with("obj:") or not str(world.last_obj.text).begins_with(spec[0]):
			report("missing directions "+str(at));return
		signs_read+=1
		for passage in spec[4]:
			var next:String=zone(passage[2]) if passage[2] is int else (zone(29) if late else "bw_gym_castelia")
			door_visit(road_name,Vector2i(passage[0],passage[1]),next,passage[3],D,true)
			if not issues.is_empty():return
			await photo("-door-"+str(id)+"-"+str(passage[1]))
		if id==32 and late:
			catch_up()
			if not issues.is_empty():return
		door_visit(road_name,at,"castelia_gate_north" if id==32 else zone(30),D,D,true)
		if not issues.is_empty():return
		if not seek(spec[3],62):return

var artwork:=0

func photo(id:String)->void:
	var args:=OS.get_cmdline_user_args()
	if args.is_empty() or not args[0].is_absolute_path() or DisplayServer.get_name()=="headless":return
	DirAccess.make_dir_recursive_absolute(args[0])
	for i in 4:await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0].path_join(era+id+".png"))

func studio()->void:
	if not issues.is_empty():return
	load_walk(zone(33),Vector2i(21,40))
	leave(R,zone(43),8,11)
	if not issues.is_empty():return
	await photo("studio")
	var works:Array=world.map_data.studio_prints
	for wall in [[8,2,0],[9,2,0],[10,2,0],[4,7,1],[5,7,1],[11,7,2],[12,7,2]]:
		if not seek(wall[0],wall[1]+1):return
		world.facing="up"
		game._on_action()
		var number:int=wall[2]
		for i in 3:
			var found:=0
			for node in game.menu_layer.find_children("StudioPrint","TextureRect",true,false):
				if node.is_visible_in_tree() and node.texture.resource_path==works[number][1]:
					found+=1
			if found!=1:
				report("missing canvas "+str(wall)+" picture "+str(number));return
			artwork+=1
			if wall[0]==8:await photo("painting"+str(number))
			number=(number+1)%3
			press("下一幅　《%s》"%works[number][0] if i<2 else "返回","飞云画室")
			if not issues.is_empty():return
		if game.panel_open!=0:report("studio still visible");return
		await process_frame
	if not seek(9,11):return
	leave(D,zone(33),21,40)

func run()->void:
	Save.use_test_slot()
	await start_walk()
	for late in [false,true]:
		if not issues.is_empty():break
		await inspect_era(late)
		await studio()
		for i in 4:await process_frame
	Save.clear_test_slot()
	if artwork!=42 or visitors!=1 or signs_read!=10 or frontage_count!=28 or exits_used!=68 or restores!=28:
		report("short arcade circuit")
	print("UNOVA ARCADES ","PASS" if issues.is_empty() else "FAIL"," artwork=",artwork," steps=",steps," signs=",signs_read,
		" doors=",frontage_count," exits=",exits_used," transfers=",transitions," saves=",restores)
	quit(0 if issues.is_empty() else 1)
