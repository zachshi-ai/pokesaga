extends "res://tools/test_stark_approach.gd"
## Walk the detour from the Santalune road to the upper cave and back
## with the field controller. An imported move by itself does not unlock it.
var refused:=0
var saves:=0
var sites:=0

func road()->PackedByteArray:
	var free:=PackedByteArray()
	free.resize(ceili((world.tile_size.x*world.tile_size.y)/8.))
	free.fill(255)
	return free

func change(d:Vector2i,to:String,x:int,y:int,wet:=false)->void:
	if not issues.is_empty():return
	if not world.step(d):
		report("blocked at "+str(world.player_pos)+" going to "+to)
		return
	for i in 3:
		world.tick_walk(1.)
		if not world.walking:break
	current=world.map_data.id
	if current!="kalos_"+to or world.player_pos!=Vector2i(x,y) or world.surfing!=wet:
		report("landed at "+str(world.player_pos)+" wanted "+to+" "+str(Vector2i(x,y))+" water="+str(wet))
		return
	if not world.warp_at(world.player_pos).is_empty():report("landed on warp")
	transitions+=1
	game._close_all_dialogs()

func place(mid:String,x:int,y:int)->void:
	current="kalos_"+mid
	world.taken=game._flags()
	world.load_map(db.load_map("kalos",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(Vector2i(x,y))
	world.finish_walk()
	world.running=true
	world.surfing=world.is_water(world.player_pos)
	# This placement helper bypasses the scene arrival routine.
	game._refresh_hud()

func reload_walk()->void:
	if not issues.is_empty():return
	var prev:Vector2i=world.player_pos
	var wet:bool=world.surfing
	if not game._manual_save():report("cannot save")
	game._restore_from_save()
	game._close_all_dialogs()
	if world.map_data.id!=current or prev!=world.player_pos or wet!=world.surfing:
		report("resume from "+str(prev)+" -> "+str(world.player_pos))
	else:saves+=1
	if game.name_label.text!=world.display_name():report("stale save label")

func action(face:String)->void:
	if not issues.is_empty():return
	world.facing=face
	game._on_action()
	game._close_all_dialogs()

func ascend(x:int,y:int,end:int,locked:=false)->void:
	if not seek(x,y,true):return
	if not world.surfing or world.step(Vector2i.UP):
		report("walked up rapids")
		return
	for i in range(0 if locked else 3,4):
		game._flags().k_badge_8=i!=0
		game._flags().k_hm_5=i!=1
		game.save_data.party[0].moves=[33,57] if i==2 else [33,57,127]
		action("up")
		if i<3:
			if world.player_pos!=Vector2i(x,y):report("early waterfall "+str(i))
			else:refused+=1
	if not world.surfing or world.player_pos!=Vector2i(x,end):
		report("missed crest "+str(world.player_pos))
	else:climbs+=1

func descend(x:int,y:int,end:int)->void:
	if not seek(x,y,true):return
	while world.player_pos.y<end:
		if not world.surfing or not world.step(Vector2i.DOWN):
			report("downstream blocked "+str(world.player_pos))
			return
		world.tick_walk(1.)
		steps+=1
		if world.is_waterfall(world.player_pos) and (world.step(Vector2i.UP) or world.step(Vector2i.LEFT)):
			report("side exit at "+str(world.player_pos))
			return

func twenty_two()->void:
	place("santalune",83,70)
	seek(101,44)
	change(Vector2i.RIGHT,"22",4,44)
	seek(68,49)
	if not world.step(Vector2i.UP):report("no guard")
	world.tick_walk(1.)
	if world.map_data.id!="kalos_22" or world.player_pos!=Vector2i(68,49):report("early admission")
	game._close_all_dialogs()
	game._flags().k_badge_8=true
	world.refresh_story_actors(game._flags())
	change(Vector2i.UP,"league_gate",4,57)
	seek(15,56)
	seek(4,57)
	change(Vector2i.DOWN,"22",68,49)
	seek(76,58)
	seek(54,70)
	ascend(44,63,58,true)
	reload_walk()
	seek(22,61,true)
	if world.surfing:report("upstream bank")
	seek(59,61,true)
	seek(62,58)
	change(Vector2i.UP,"chamber_emptiness",16,35)
	seek(17,13)
	reload_walk()
	seek(16,35)
	change(Vector2i.DOWN,"22",62,58)
	reload_walk()
	seek(54,59)
	descend(42,58,63)
	seek(53,70,true)
	if world.surfing:report("missed landing")
	seek(4,44)
	change(Vector2i.LEFT,"santalune",101,44)

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	game._flags().merge({"k_starter":656,"k_hm_3":true,"k_badge_3":true,"k_rules":true,"k_dressed":true},true)
	for i in [61,46,59,50,53,47,66,65]:game._flags()["k_trainer_"+str(i)]=true
	game.save_data.party=[load("res://core/party.gd").make(130,56,[33,57,127])]
	twenty_two()
	Save.clear_test_slot()
	if saves!=3 or refused!=3 or climbs!=1 or transitions!=6:report("incomplete circuit")
	print("KALOS FALLS ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," warps=",transitions,
		" surf=",afloat," climbed=",climbs," refused=",refused," resumed=",saves)
	quit(0 if issues.is_empty() else 1)
