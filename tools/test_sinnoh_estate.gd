extends "res://tools/test_sinnoh_elevators.gd"
## Three rooms in one map, separate entrances. A challenge or
## pickup should never provide a shortcut through a dividing wall.
const MANSION:="pokemon_mansion"
const ROOM:="pokemon_mansion_maids_room"
const HALL:="contest_hall_lobby"
const GALLERY:="contest_hall_stage_no_contest"
const LOST:="route_209_lost_tower_"
var servings:=0
var machines:=0
var displays_read:=0

func wings()->void:
	load_start("212",22,37)
	crossing(Vector2i.UP,MANSION,33,16)
	for x in [5,13,21]:
		leave(x,5,Vector2i.UP,ROOM,x-1,9)
		if not issues.is_empty():
			return
		var end:int=x+1
		if not world.is_blocked(Vector2i(x+3,8)):report("missing partition")
		if x==5:take(4,4,Vector2i.UP,"LUXURY_BALL")
		if x==21:take(23,8,Vector2i.DOWN,"PROTEIN",true)
		for y in [4,5]:
			if not use_at(end-1,y,"right"):return
			if game._dialogs.is_empty() or not game._dialogs[-1].ask_mode:
				report("bed")
				return
			game._dialogs[-1]._pick(y==4)
			game._close_all_dialogs()
			servings+=1
		leave(x-1,9,Vector2i.DOWN,MANSION,x,5)
	leave(48,5,Vector2i.UP,MANSION+"_office",16,10)
	take(21,4,Vector2i.UP,"TM87")
	if use_at(16,4):expect_message()
	if use_at(16,7):expect_message()
	if use_at(16,9) and push("是") and push("想听"):
		expect_message()
		if not world._npc_at(Vector2i(15,8)).is_empty():report("butler still in room")
	leave(16,10,Vector2i.DOWN,MANSION,48,5)
	for door in [14,15]:
		leave(33,2,Vector2i.UP,"trophy_garden",14,25)
		if not issues.is_empty():return
		var book: Dictionary=game.save_data.s_trophy_garden.duplicate()
		if door==14:
			game._persist()
			var old: Dictionary=game.save_data.duplicate(true)
			old.pos=[14,27]
			if not Save.save(old):report("garden legacy save")
			game._restore_from_save()
			world.finish_walk()
			game._close_all_dialogs()
			if world.map_data.id!=current or world.player_pos!=Vector2i(14,24):report("behind garden wall")
		for flank in [13,16]:
			if not use_at(flank,22,"left" if flank==13 else "right"):return
			var expected: String=root.get_node("Data").species_of(int(book.current)).name if flank==13 else "旧记录"
			if game._dialogs.is_empty() or not str(game._dialogs[-1].lines).contains(expected):report("garden tablet "+str(flank))
			expect_message()
		var read_back: Dictionary=game.save_data.s_trophy_garden
		if read_back.date!=book.date or int(read_back.current)!=int(book.current) or int(read_back.previous)!=int(book.previous):report("garden table changed by reading")
		for tile in [Vector2i(door,19),Vector2i(10,8),Vector2i(20,12),Vector2i(door,20)]:
			if not seek(tile.x,tile.y):return
		leave(door,25,Vector2i.DOWN,MANSION,33,2)
	leave(33,16,Vector2i.DOWN,"212",22,37)

func tower()->void:
	load_start("209",56,8)
	game._refresh_hud()
	await preload("walk_photo.gd").save(self,"tower")
	if not preload("walk_photo.gd").fits(world,-35):report("tower cropped")
	if world.seam and world.seam.view and world.seam.view.field_actor_layer(31)>=world.field_actor_layer(8):report("trees hide the roof")
	crossing(Vector2i.UP,"tower",7,14)
	for floor_no in [2,3,4,5]:
		leave(4,3,Vector2i.RIGHT,LOST+str(floor_no)+"f",11,3)
		if not issues.is_empty():return
		match floor_no:
			2:
				take(8,8,Vector2i.UP,"OVAL_STONE")
				take(10,12,Vector2i.DOWN,"HONEY",true)
			3:take(1,14,Vector2i.UP,"REVIVE")
			4:
				take(6,13,Vector2i.UP,"TM27")
				take(2,10,Vector2i.DOWN,"GREAT_BALL",true)
			5:
				if not seek(7,10):return
				Side.teach(game,5)
				if not push("在这里使用"):return
				game._close_all_dialogs()
				for x in [7,8]:
					if use_at(x,10):expect_message()
				for item in ["SPELL_TAG","CLEANSE_TAG"]:
					if game._bag_count(Side.item_name(item))!=1:report("elder "+item)
	for floor_no in [4,3,2,1]:
		leave(11,3,Vector2i.LEFT,LOST+str(floor_no)+"f" if floor_no>1 else "tower",4,3)
	leave(7,14,Vector2i.DOWN,"209",56,8)

func shows()->void:
	load_start("hearthome",31,20)
	crossing(Vector2i.UP,HALL,16,13)
	for x in [2,4,6,8,10]:
		if use_at(x,12):expect_message()
	pc(12,4)
	if use_at(5,6):expect_message()
	if use_at(9,6):expect_message()
	for x in [16,27]:
		if use_at(x,6):push("返回")
	leave(23,2,Vector2i.UP,GALLERY,29,14)
	for pt in [Vector2i(17,8),Vector2i(29,7),Vector2i(39,6)]:seek(pt.x,pt.y)
	leave(29,14,Vector2i.DOWN,HALL,23,2)
	leave(16,13,Vector2i.DOWN,"hearthome",31,20)
	load_start("game_corner",5,11)
	if not issues.is_empty():return
	for n in world.objects:
		if not str(n.get("source_script","")).begins_with("GameCorner_SlotMachine"):continue
		var east:=str(n.source_facing).ends_with("EAST")
		if not use_at(int(n.at[0])+(-1 if east else 1),n.at[1],"right" if east else "left"):return
		if feature!=n.source_script:report("blocked cabinet "+str(n.at)+" by "+speaker)
		expect_message()
		displays_read+=1

func forms()->void:
	if not issues.is_empty():return
	var m=load("res://core/party.gd").make(479,60,[84,86])
	game.save_data.party[2]=m
	load_start("rotoms_room",7,11)
	for x in [4,6,8,10,12,12]:
		if not use_at(x,7):return
		var data:Array=Side.APPLIANCES.get(feature.get_slice("_",1),[])
		if data.is_empty():report("fixture "+feature);return
		if not push(m.name):return
		expect_message()
		var original:=machines==5
		if str(m.get("form",""))!=("" if original else data[0]) or (m.moves.has(data[1])==original):
			report("appliance "+str(x)+" "+str(m.get("form"))+" "+str(m.moves))
		machines+=1
	seek(7,11)

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_waterfall":true,"s_bike":true,"s_surf":true},true)
	for i in range(1,9):
		game._flags()["s_badge_"+str(i)]=true
		game._flags()["s_hm_"+str(i)]=true
	game._give_item("自行车",1,"key")
	game._flags().merge(load("res://core/platinum_door_audit.gd").completed_field(),true)
	game._flags().s_secret_key=true
	wings()
	await tower()
	shows()
	forms()
	if issues.is_empty() and [finds,servings,machines,displays_read]!=[8,6,6,12]:report("incomplete tour")
	print("SINNOH ESTATE ","PASS" if issues.is_empty() else "FAIL"," crossings=",transitions," calls=",calls," finds=",finds," appliances=",machines," cabinets=",displays_read," beds=",servings," steps=",steps)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
