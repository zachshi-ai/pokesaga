extends "res://tools/test_menu_tour.gd"
## Test cancelling an activity from the actual keyboard / pad dispatcher.
## Each activity owns a different bit of state. Closing its panel alone
## must never swallow the result, resume the wrong story or consume food.

func new_game()->void:
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	game.snd.music_on=false
	game.snd.sfx_on=false
	await frames()
	await touch(game.title_screen.new_button,"new game")

func field(checkpoint:String)->void:
	expect(game.panel_open==0 and game.touch_layer.visible and screen()==null and game._dialogs.is_empty(),"modal stack at "+checkpoint)

func walk()->void:
	var Party=load("res://core/party.gd")
	game.save_data.party=[]
	for sid in [377,378,379]:
		game.save_data.party.append(Party.make(sid,40,[33]))
	game.cur_story={"id":"ruin"}
	game.story_queue.append({"line":"do not advance"})
	load("res://core/galar_expansion.gd").prompt(game,{"exp_action":"split"})
	await frames()
	await touch(screen().lamps[0])
	await photo("01-reliefs")
	pad(JOY_BUTTON_B)
	await frames()
	field("lamps")
	expect(game.story_queue.is_empty() and game.cur_story.is_empty() and not game._flags().has("dlc_last_giant"),"aborted story")
	game._give_item("宝芬盒",1,"key")
	game._give_bag_item("樱子果","berry","","cheri")
	game._persist()
	var kitchen=load("res://core/sinnoh_contests.gd")
	kitchen.cook(game)
	await press("樱子果")
	await photo("02-kitchen")
	await press("顺时针")
	await back()
	field("pan")
	expect(game._bag_count("樱子果")==1 and Save.load_game().bag.any(func(row):return row.get("name")=="樱子果"),"cancel restores fruit")
	kitchen.cook(game)
	await press("樱子果")
	var pan=screen()
	if failed:return
	var seen:=false
	for i in 125:
		if not is_instance_valid(pan) or not pan.active:break
		if not seen and pan.direction<0:
			await photo("02b-counterclockwise")
			seen=true
		tap(pan.turns[1 if pan.direction==1 else 0].get_global_rect().get_center())
		await process_frame
	await frames()
	expect(seen and game._bag_count("樱子果")==0 and Save.load_game().get("sinnoh_poffins",[]).size()==1,"complete once")
	if not game._dialogs.is_empty():await back()
	field("baked")
	game._give_item("代币盒",1,"key")
	game.save_data.j_coins=100
	load("res://core/crystal_arcade.gd").reels(game,1)
	await photo("03-reels")
	await touch(screen().stop_button)
	await photo("04-stop")
	screen().stops=[0,0,0]
	key(KEY_X)
	await frames()
	expect(game.save_data.j_coins==399 and Save.load_game().j_coins==399,"three sevens settled")
	if not game._dialogs.is_empty():await back()
	field("reels")
	game.save_data.s_coins=50
	load("res://core/sinnoh_arcade.gd").open(game,0)
	await frames()
	await press("开始")
	await photo("04b-veilstone")
	screen().chance=false
	screen().tops=[0,1,2]
	pad(JOY_BUTTON_B)
	await frames()
	field("veilstone")
	expect(Save.load_game().s_coins==62,"paid three lined up replays")
	game.save_data.fr_coins=300
	game._do_warp({"region":"kanto","map":"celadon_city_game_corner","at":[4,16]})
	await frames()
	var stations: Dictionary=load("res://core/frlg_sidequests.gd").data().field["kanto/celadon_city_game_corner"]
	for xy in stations:
		if stations[xy][0]!="slots":continue
		var pos=xy.split(",")
		var cell:=Vector2i(int(pos[0]),int(pos[1]))
		for d in [Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT]:
			if not game.world.can_enter(cell-d,d) or not game.world._npc_at(cell-d).is_empty():continue
			game.world.warp_to(cell-d)
			game.world.finish_walk()
			game.world.facing={Vector2i.UP:"up",Vector2i.DOWN:"down",Vector2i.LEFT:"left",Vector2i.RIGHT:"right"}[d]
			game._on_action()
			break
		if game.panel_open>0:break
	await press("投入代币")
	await photo("04c-celadon")
	expect(Save.load_game().fr_coins==299,"stake")
	await back()
	field("celadon")
	expect(Save.load_game().fr_coins==300,"returned before spin")
	game._do_warp({"region":"kanto","map":"safarizone_center","at":[26,30]})
	await frames()
	var Safari=load("res://core/frlg_safari.gd")
	game.save_data.fr_safari={"balls":29,"steps":501}
	Safari.encounter(game,113,27,"")
	await photo("05-safari")
	await back()
	field("safari")
	expect(Save.load_game().fr_safari.balls==29,"leaving consumes no ball")
	var pal:Dictionary=Party.make(658,50,[33])
	Party.set_shiny_kind(pal,"square")
	game.save_data.s_park_show={"order":[],"mons":[pal]}
	load("res://core/sinnoh_pal_park.gd").encounter(game,null,0)
	await photo("06-park")
	await press("投公园球")
	field("park")
	expect(Save.load_game().s_park_show.order.size()==1,"park ball saved")

func run()->void:
	await new_game()
	await walk()
	game.queue_free()
	for i in 6:await process_frame
	Save.clear_test_slot()
	print("ACTIVITIES ", "FAIL" if failed else "PASS"," views=",stops," clicks=",touches)
	quit(1 if failed else 0)
