extends "res://tools/test_sinnoh_side.gd"
## Check physical travel, field prompts, mining, cancellation and save isolation.
var out:=""
var trips:=0

func photo(file:String):
	if out.is_empty():return
	await process_frame
	await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(out.path_join(file+".png"))==OK,"save "+file)

func settle(view):
	for i in range(320):
		view._process(1.0/30)
		if view.route.is_empty() and not view.field.walking and view.touch_target.x<0:
			return
	check(false,"visit route did not finish")

func mining():
	var tops:=["snowpoint","veilstone","eterna","hearthome","twinleaf","sunyshore"]
	for zone in tops.size():
		var map:Dictionary=root.get_node("Data").load_map("sinnoh","sinnoh_"+tops[zone])
		world.load_map(map)
		world.finish_walk()
		var before=world.player_pos
		var facing=world.facing
		game._persist()
		var count:=int(game._flags().get("s_underground_greetings",0))
		game._use_bag_item("探险套装")
		if not click("步行探矿"):return
		await process_frame
		var v=game.menu_layer.get_child(-1)
		check(v.name=="UndergroundWalk" and v.field.map_data.id=="sinnoh_underground","visit shown")
		check(v.area==v.field.map_data.excavation_zones[zone],"reached area "+str(zone))
		check(v.field.npcs.size()==1 and game.panel_open==1,"one guide, one modal")
		await photo("mine%d"%zone)
		v.title.pressed.emit()
		check(v.guide.visible and v.frozen,"local map shown")
		if zone==2:await photo("mine-chart")
		game._on_back()
		check(not v.guide.visible and not v.frozen,"map back")
		var at:Vector2i=v.field.player_pos
		check(v.request_path(v.worker),"guide can be approached")
		settle(v)
		check(int(game._flags().get("s_underground_greetings",0))==count+1,"new encounter")
		v.confirm()
		check(int(game._flags().get("s_underground_greetings",0))==count+1,"one per trip")
		check(v.request_path(at),"clear aisle")
		settle(v)
		v.press_dir("up")
		v.release_dir("up")
		settle(v)
		check(v.face_site==at+Vector2i(0,-2),"ore directly overhead")
		v.action.pressed.emit()
		check(v.frozen and game.panel_open==2,"excavation panel")
		if not v.frozen:return
		var cells=game.menu_layer.get_child(-1).find_children("*","GridContainer",true,false)
		if cells.is_empty():
			check(false,"dig panel has grid")
			return
		var wall:Dictionary=game.save_data.sinnoh_underground.wall
		if zone==2:
			await photo("mine-picks")
			var key:String=wall.rewards.keys()[0]
			var reward:String=Side.item_name(wall.rewards[key])
			var got:int=game._bag_count(reward)
			for j in 2:
				if wall.layers[int(key)]>0:cells[0].get_child(int(key)).pressed.emit()
			check(game._bag_count(reward)==got+1,"shared bag received "+reward)
		else:
			cells[0].get_child(0).pressed.emit()
			check(wall.hits==14,"spent a pick")
		if zone%2:game._on_back()
		else:click("离开岩壁")
		await process_frame
		check(v.spent.size()==1 and not v.frozen and game.panel_open==1,"resumed after mining")
		v.confirm()
		check(game.panel_open==1,"spent wall cannot trigger twice")
		check(game.save_data.map==map.id and game.save_data.pos==[before.x,before.y],"surface is save location")
		if zone%2:game._on_back()
		else:v.leave.pressed.emit()
		await process_frame
		check(game.panel_open==0 and world.player_pos==before and world.facing==facing,"returned to correct tile")
		check(not game.save_data.has("sinnoh_underground"),"temporary dig cleared")
		trips+=1

func run():
	if not OS.get_cmdline_user_args().is_empty() and DisplayServer.get_name()!="headless":
		out=OS.get_cmdline_user_args()[0]
	Side=load("res://core/sinnoh_side.gd")
	Party=load("res://core/party.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	world=game.world
	game._close_all_dialogs()
	switch("ETERNA_CITY_UNDERGROUND_MAN_HOUSE")
	interact("EternaCityUndergroundManHouse_UndergroundMan")
	game._close_all_dialogs()
	await mining()
	print("FIELD VISITS ", "PASS" if failed.is_empty() else "FAIL"," trips=",trips," checks=",checks," ",failed)
	game.queue_free()
	await process_frame
	await process_frame
	quit(int(not failed.is_empty()))
