extends "res://tools/test_unova_visits.gd"
const Pages=preload("res://scenes/unova_album.gd")
var openings:=0
var talks:=0

func view_set(index:int):
	var map:String=g.world.map_data.id
	var here:Vector2i=g.world.player_pos
	var state:Dictionary=g.save_data.duplicate(true)
	var era:String=db.unova_era
	g._toggle_start_menu()
	check(is_instance_valid(g.start_menu) and g.start_menu.unova_memory,"link available at home")
	if not is_instance_valid(g.start_menu):return
	g._start_selected("回忆链接")
	if not button(Pages.TITLES[index]) or not button("",true):return
	await process_frame
	var v=g.menu_layer.get_child(-1)
	check(v.name=="UnovaAlbum","viewer shown")
	if v.name!="UnovaAlbum":return
	for i in Pages.SETS[index].size():
		var n:int=Pages.SETS[index][i]
		check(v.field.map_data.unova_zone_id==n,"right set "+str(n))
		check(v.field.map_data.warps.is_empty(),"no story exits")
		check(v.field.npcs.size()>0,"cast")
		await photo(era+str(n))
		for actor in v.field.npcs:
			check(v.request_path(Vector2i(actor.at[0],actor.at[1])),"reach "+actor.name)
			for j in 500:
				if v.route.is_empty() and not v.field.walking and v.touch_target.x<0:break
				v._process(1.0/60)
			if g._dialogs.is_empty():
				check(false,"no conversation "+str(n)+" "+actor.name)
				return
			check(g._dialogs[-1].lines==actor.lines,"correct conversation "+actor.name)
			if talks==0:
				await create_timer(.35).timeout
				await photo("firstline")
			g._close_all_dialogs()
			await process_frame
			check(v.ready_for_input(),"can move after dialogue")
			talks+=1
		v.title.pressed.emit()
		openings+=1
	g._on_back()
	button("合上相册")
	await process_frame
	check(g.panel_open==0 and db.unova_era==era,"controls and chapter restored")
	check(g.world.map_data.id==map and g.world.player_pos==here,"same tile")
	check(g.save_data==state,"no save mutations")

func run()->void:
	if not OS.get_cmdline_user_args().is_empty() and DisplayServer.get_name()!="headless":
		out=OS.get_cmdline_user_args()[0]
	Save.use_test_slot()
	g=load("res://scenes/boot.tscn").instantiate()
	root.add_child(g)
	await process_frame
	await preload("regional_start.gd").enter(g,"unova")
	g._close_all_dialogs()
	db=root.get_node("Data")
	Pages.album(g,0)
	check(g.panel_open==0,"locked before title")
	g._flags().merge({"u1_started":true,"u1_ghetsis":true,"u2_started":true,"u2_champion":true},true)
	for past in [true,false]:
		g._flags().u1_memory=past
		db.set_unova_era("bw" if past else "b2")
		var front:Dictionary=g.Journey.HOMES.unova if past else g.Journey.SEQUEL_HOME
		g.world.load_map(db.load_map("unova",front.map))
		g.world.refresh_story_actors(g._flags())
		g.world.finish_walk()
		g._persist()
		for group in 2:
			if failures.is_empty():await view_set(group)
	g.queue_free()
	await process_frame
	Save.clear_test_slot()
	print("MEMORY PAGES ","PASS" if failures.is_empty() else "FAIL"," checks=",checks," viewed=",openings," talks=",talks," ",failures)
	quit(int(not failures.is_empty()))
