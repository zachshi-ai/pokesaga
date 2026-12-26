extends "res://tools/test_stark_approach.gd"
## Field-controller test for the League's two separate falls and the real
## closed -> open switch, with the event, both connections and return walk.
var falls_used:=0

func begin(mid:String,at:Vector2i)->void:
	current="sinnoh_"+mid
	world.load_map(db.load_map("sinnoh",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(at)
	world.finish_walk()
	world.running=true
	world.surfing=world.is_water(at)

func climb(y:int)->void:
	if not issues.is_empty():return
	var start:Vector2i=world.player_pos
	world.facing="up"
	if world.step(Vector2i.UP):report("waterfall allowed walking")
	for mode in ["no_badge","no_machine","no_move","all"]:
		game._flags().s_hm_7=mode!="no_machine"
		game._flags().s_badge_8=mode!="no_badge"
		game.save_data.party[0].moves=[33] if mode=="no_move" else [33,57,127]
		if not game._use_waterfall():report("missed waterfall at "+str(start))
		game._close_all_dialogs()
		if mode!="all" and world.player_pos!=start:report("climbed early "+mode)
	if world.player_pos!=Vector2i(start.x,y) or not world.surfing:report("bad crest "+str(world.player_pos))
	falls_used+=1

func waterfall_test()->void:
	begin("league",Vector2i(15,63))
	seek(15,61,true)
	climb(59)
	seek(19,56,true)
	seek(19,53)
	# The north exit of Victory Road leads to the second approach.
	begin("league",Vector2i(21,38))
	seek(15,28)
	seek(15,26,true)
	climb(24)
	seek(15,19,true)
	seek(15,15)
	if world.surfing:report("still afloat at League entrance")
	# The campaign grant is separate from field movement permission.
	if world.map_data.id=="sinnoh_league":
		if not world.step(Vector2i.UP):report("no League threshold")
		world.tick_walk(1.)
		if world.map_data.id!="sinnoh_league":report("league gate skipped story")
		game._close_all_dialogs()
	game._flags().s_waterfall=true
	crossing(Vector2i.UP,"pokemon_league_north_pokecenter_1f",10,11)

func blossom()->void:
	if not issues.is_empty():return
	begin("224",Vector2i(14,80))
	seek(45,13)
	if world.map_data.platinum_flower!="closed" or not world.is_water(Vector2i(47,0)):
		report("flowers visible before letter")
	if not world._npc_at(Vector2i(45,12)).is_empty():report("Oak arrived without letter")
	game._flags().s_letter=true
	world.refresh_story_actors(game._flags())
	if world._npc_at(Vector2i(45,12)).get("source_script","")!="Route224_ProfOak":
		report("Oak absent after letter")
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	if not game._flags().get("s_flower_path",false) or world.map_data.platinum_flower!="open" or world.is_water(Vector2i(47,0)):
		report("letter did not open bridge")
	if world.player_pos!=Vector2i(45,13) or not world._npc_at(Vector2i(45,12)).is_empty():report("event placement")
	seek(47,0)
	crossing(Vector2i.UP,"seabreak_path",15,255)
	seek(15,0)
	crossing(Vector2i.UP,"flower_paradise",15,31)
	seek(15,12)
	if world._npc_at(Vector2i(15,11)).get("source_script","")!="FlowerParadise_Shaymin":report("no encounter")
	seek(15,31)
	crossing(Vector2i.DOWN,"seabreak_path",15,0)
	seek(15,255)
	crossing(Vector2i.DOWN,"224",47,0)
	if not world._npc_at(world.player_pos).is_empty():report("cutscene marker occupies the bridge")
	seek(14,80)
	if not Save.load_game().flags.get("s_flower_path",false):report("path lost on save")

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	game._flags().merge({"s_started":true,"s_champion":true,"s_national_dex":true,
		"s_surf":true,"s_hm_3":true,"s_badge_5":true,"s_marley_done":true},true)
	world=game.world
	world.taken=game._flags()
	era="sinnoh"
	waterfall_test()
	blossom()
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("SINNOH SHORES ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," falls=",falls_used," surf=",afloat," crossings=",transitions," ",issues)
	quit(int(not issues.is_empty()))
