extends "res://tools/test_sinnoh_frontier.gd"

var out:=""

func photo(file:String):
	if out.is_empty():return
	await process_frame
	await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(out.path_join(file+".png"))==OK,"save "+file)

func tap(p:Vector2):
	for pressed in [true,false]:
		var e:=InputEventMouseButton.new()
		e.pressed=pressed
		e.position=p
		e.button_index=MOUSE_BUTTON_LEFT
		root.push_input(e,true)
		await process_frame

func visit(mode:String) -> void:
	var multi:=mode=="double"
	var party=load("res://core/party.gd")
	g.save_data.party=[party.make(445,62,[89,242]),party.make(9,62,[57,58]),
		party.make(25,66,[85,98]),party.make(398,61,[413,332])]
	var snapshot: Array=g.save_data.party.duplicate(true)
	g._do_warp({"region":"sinnoh","map":"sinnoh_battle_tower","at":[8,12]})
	var clerks: Array=g.world.npcs.filter(func(n):return str(n.get("source_script","")).ends_with("_SingleAttendant"))
	check(clerks.size()==1,"desk reached")
	face(clerks[0])
	var here:Vector2i=g.world.player_pos
	if not button("报名双打挑战" if multi else "报名挑战"):return
	for i in SinnohFrontier.entrants("tower",mode):button("",true)
	if not button("步行前往赛场"):return
	await process_frame
	var v=g.menu_layer.get_child(-1)
	check(v.name=="ChallengeWalk" and v.floor_id==0,"lift reached")
	g._on_back()
	await process_frame
	check(g.save_data.s_frontier_run.mode==mode and g.world.player_pos==here,"desk keeps entrants and location on exit")
	if not button("步行前往赛场"):return
	await process_frame
	v=g.menu_layer.get_child(-1)
	for i in 4:
		check(v.floor_id==i and g.panel_open==1,"correct room "+str(i))
		if v.floor_id!=i:return
		if i==1:check(v.field.npcs.size()==(6 if multi else 1),"story guests gated")
		if i==3:
			check(v.field.map_data.id.ends_with("multi_battle_room")==multi,"arena size")
			check(v.field.npcs.any(func(row):return row.name=="桄榔")==(not multi),"tower boss only in singles at 21")
		await photo(mode+str(i))
		if i==1:
			var pos:Vector2=v.port.canvas_transform*Vector2(v.gate*16+Vector2i(8,8))
			await tap(pos)
		else:await tap(v.title.get_global_rect().get_center())
		for j in 300:
			if v.route.is_empty() and not v.field.walking:break
			v._process(1.0/60)
		check(v.field.player_pos==v.gate,"walked to assigned goal "+str(i))
		if v.field.player_pos!=v.gate:return
		if i==3:await photo(mode+"ready")
		await tap(v.action.get_global_rect().get_center())
	check(is_instance_valid(g.active_battle),"battle opened")
	if is_instance_valid(g.active_battle):play_battle()
	check(g.save_data.party==snapshot,"real team after match")
	check(g.world.map_data.id=="sinnoh_battle_tower" and g.world.player_pos==here,"surface not displaced")
	close_run()

func run() -> void:
	if not OS.get_cmdline_user_args().is_empty() and DisplayServer.get_name()!="headless":
		out=OS.get_cmdline_user_args()[0]
	Save.use_test_slot()
	g=load("res://scenes/boot.tscn").instantiate()
	root.add_child(g)
	await process_frame
	await preload("regional_start.gd").enter(g,"sinnoh")
	g._close_all_dialogs()
	g._flags().s_champion=true
	SinnohFrontier=load("res://core/sinnoh_frontier.gd")
	g.save_data.s_frontier_streak={"tower":20,"tower_double":20}
	await visit("single")
	for flag in ["s_forest_exit","s_mira_done","s_iron_won","s_marley_done","s_charon_arrested"]:
		g._flags()[flag]=true
	if failures.is_empty():await visit("double")
	g.queue_free()
	await process_frame
	Save.clear_test_slot()
	print("TOWER WALK ", "PASS" if failures.is_empty() else "FAIL"," checks=",checks," ",failures)
	quit(int(not failures.is_empty()))
