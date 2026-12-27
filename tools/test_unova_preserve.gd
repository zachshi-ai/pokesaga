extends "res://tools/test_unova_stations.gd"
## Exercise the two validations at one desk and both flights from normal
## field controls. The regional seen list is a test fixture, not a claim
## that a journey has caught the entire regional catalogue.
var Cabin
var Quests
var routes:=0
var permit:=""

func professor(topic:String)->void:
	if not present(4,5,"b2_permit"):return
	if world.npcs.filter(func(n):return load("res://core/unova_cast.gd").character(n)=="105").size()!=1:
		report("two professors");return
	action_from(4,6)
	press(topic,"红豆杉博士")
	game._close_all_dialogs()

func air_hop(mid:String,x:int,y:int)->void:
	if not issues.is_empty():return
	current=world.map_data.id
	game._close_all_dialogs()
	if current!="unova_"+mid or world.player_pos!=Vector2i(x,y):
		report("bad flight "+str(world.player_pos));return
	routes+=1
	resume()

func licence()->void:
	Cabin=load("res://core/unova_side.gd")
	Quests=load("res://core/unova_side_quests.gd")
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_starter":501,
		"u2_frigate_port":true,"u2_badge_5":true,"u2_badge_6":true,"u2_flight":true,"u2_surf":true,"u2_champion":true},true)
	permit=Cabin.item_name("PERMIT")
	load_walk("juniper_lab",Vector2i(4,10))
	if not present(12,7,"b2_rod"):return
	seek(4,6)
	await photo("research")
	professor("检查收服进度")
	professor("自然保护区许可")
	if game._flags().get("us_b2_permit",false):report("unchecked dex");return
	game.save_data.dex.seen=Quests.special().regional.duplicate()
	professor("自然保护区许可")
	professor("自然保护区许可")
	if game._bag_count(permit)!=1:report("permit count");return
	resume()
	load_walk("mistralton",Vector2i(44,50))
	if not present(31,46,"b2_flight"):return
	seek(31,47)
	await photo("airfield")
	game._consume_item(permit)
	action_from(31,47)
	if world.map_data.id!=current or game._dialogs.is_empty():report("no pass")
	game._close_all_dialogs()
	Cabin.give(game,"PERMIT",1)
	action_from(31,47)
	press("留下","前往自然保护区")
	if world.map_data.id!=current:report("cancel failed");return
	action_from(31,47)
	press("出发","前往自然保护区")
	air_hop(zone(584),19,36)

func wetland(second:bool)->void:
	if not second:await licence()
	if not issues.is_empty():return
	if second:
		action_from(31,47)
		press("出发","前往自然保护区")
		air_hop(zone(584),19,36)
	if not present(20,35,"b2_return_flight"):return
	seek(19,36)
	await photo("plane")
	read_at(22,38,"up")
	read_at(23,44,"left")
	seek(30,45)
	await photo("passage")
	seek(41,36)
	if second:
		if not world._npc_at(Vector2i(41,35)).is_empty():report("repeat encounter")
		seek(40,52)
		seek(25,53)
	else:
		if not present(41,35,"b2_haxorus"):return
		var icon:Texture2D=world._npc_nodes[2*world.npcs.find_custom(func(n):return n.get("unova_side","")=="b2_haxorus")+1].texture
		if icon.get_width()>26 or icon.get_height()>28 or icon.get_image().get_used_rect().size.y<12:report("missing shiny pose")
		await photo("meadow")
		action_from(41,36)
		press("暂时离开","湿地中央")
		resume()
		if not present(41,35,"b2_haxorus"):return
		progress("us_b2_haxorus")
		seek(43,49)
		seek(26,54)
		read_at(21,17,"right")
		seek(20,13,true)
		if not world.surfing:report("no surf");return
		await photo("outer-bank")
		await photo("lake")
		resume()
		for loc in [[14,11,7272],[33,19,7273],[45,13,7286]]:
			if not seek(loc[0],loc[1],true):return
			if world.surfing:report("no landing");return
			act("up")
			if not game._flags().get("u_b2_pick_"+str(loc[2]),false):report("lost cache");return
			collected+=1
		seek(19,36,true)
	action_from(20,36)
	press("出发","前往吹寄市")
	air_hop("mistralton",31,47)
	if game._bag_count(permit)!=1 or not present(31,46,"b2_flight"):report("stranded")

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
	await wetland(false)
	if issues.is_empty():await wetland(true)
	Save.clear_test_slot()
	if routes!=4 or collected!=3:report("incomplete")
	print("UNOVA PRESERVE ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" flights=",routes," caches=",collected," signs=",signs," saves=",restores)
	game.queue_free()
	for i in 10:await process_frame
	quit(0 if issues.is_empty() else 1)
