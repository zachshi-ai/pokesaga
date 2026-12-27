extends "res://tools/test_unova_side.gd"
## Enter from the existing service desks. Snapshot both the player view
## and the real overlay after the final prompt, including party registration.
var out:=""
var routes:=0
var legs:=0

func photo(file:String):
	if out.is_empty():return
	await process_frame
	await RenderingServer.frame_post_draw
	check(root.get_texture().get_image().save_png(out.path_join(file+".png"))==OK,"save "+file)

func go_practice(v,spot:Vector2i) -> void:
	check(v.request_path(spot),"practice route "+str(spot))
	for j in 450:
		if v.route.is_empty() and not v.field.walking and v.touch_target.x<0:break
		v._process(1.0/60)

func courtyard(v) -> void:
	var cutting:bool=v.obstacle=="cut"
	var key:="u2_hm_1" if cutting else "u2_hm_4"
	var target:=Vector2i(3,10) if cutting else Vector2i(8,8)
	var f=v.field
	check(f.objects.size()==4,"all four field obstacles")
	g._flags()[key]=false
	await go_practice(v,target)
	check(not f.object_ref(target).is_empty() and v.note.text.begins_with("需要合众"),"cannot use an imported HM here")
	g._flags()[key]=true
	if cutting:
		for spot in [Vector2i(3,10),Vector2i(9,10),Vector2i(9,4),Vector2i(3,4)]:
			await go_practice(v,spot)
			check(f.object_ref(spot).is_empty() and not v.path_blocked(spot),"cleared "+str(spot))
		await photo("trimmed")
	else:
		# The direction pad and A use the real physics, including a
		# two-push approach after the first two 2x2 holes are filled.
		await photo("court")
		for row in [[8,8,"down"],[5,10,"left"],[6,5,"right"],[7,5,"right"],[3,7,"up"],[3,6,"up"]]:
			var dir:Vector2i=v.DIRS[row[2]]
			var start:=Vector2i(row[0],row[1])-dir
			await go_practice(v,start)
			check(f.player_pos==start,"stood behind boulder")
			v.press_dir(row[2])
			v.release_dir(row[2])
			v.action.pressed.emit()
			check(not v.path_blocked(start+dir),"vacated "+str(row))
		for sockets in f.map_data.physics.strength_pits:
			for xy in sockets:
				check(not v.path_blocked(Vector2i(xy[0],xy[1])),"socket now walkable")
		await photo("court-open")
	check(v.practice_done(),"practice cleared")
	v.handle_back()
	v.title.pressed.emit()
	for j in 300:
		if v.route.is_empty() and not v.field.walking:break
		v._process(1.0/60)
	v.action.pressed.emit()
	check(v.practice_done(),"solved practice survived returning")
	g._flags()[key]=false

func travel(tag:String,start:bool,line:=0):
	if not button("步行"):return
	var pos:Vector2i=g.world.player_pos
	var active:String=g.world.map_data.id
	await process_frame
	var v=g.menu_layer.get_child(-1)
	if v.name!="ChallengeWalk":
		check(false,"failed to open "+tag)
		return
	for i in v.rooms.size():
		var f=v.field
		check(v.floor_id==i,"correct stage "+tag)
		check(f.map_data.has("facility_room"),"service map "+tag)
		if v.obstacle.is_empty():
			check(f.objects.is_empty(),"unrelated objects hidden "+tag)
		else:
			await courtyard(v)
			if not failures.is_empty():return
		if f.map_data.facility_room.kind=="platform":
			check(v.gate.x==6+10*line,"correct train "+tag)
		if v.floor_id!=i:return
		await photo("%s-%d"%[tag,i])
		v.title.pressed.emit()
		for j in 330:
			if v.route.is_empty() and not v.field.walking:break
			v._process(1.0/60)
		check(f.player_pos==v.gate,"reached "+tag+" "+str(i))
		if f.player_pos!=v.gate:return
		await photo("%s-%d-door"%[tag,i])
		if start or not v.at_end:v.action.pressed.emit()
		else:
			for k in v.rooms.size():g._on_back()
			button("暂时休息")
		legs+=1
	if start:
		check(is_instance_valid(g.active_battle),"real match "+tag)
		if is_instance_valid(g.active_battle):
			var snapshot:Array=g.save_data.party.duplicate(true)
			play_battle()
			check(g.save_data.party==snapshot,"HP, items and PP isolated")
			if g.panel_open>0 and g._dialogs.is_empty():button("暂时休息")
			clear()
	await process_frame
	check(g.world.player_pos==pos and g.world.map_data.id==active,"no surface move")
	check(g.panel_open==0,"no leftover prompts "+tag)
	routes+=1

func subway(era:String,line:int):
	var key:="unova_facility_"+era+"_subway"
	g.save_data.erase(key)
	var mode:String=fac.SERVICES[line]
	if line%2==1:
		g.save_data["us_record_"+era+mode.trim_prefix("超级")]=21
	speak(era+"_subway")
	if not button(mode):return
	for i in (4 if line>=2 else 3):button("",true)
	await travel(era+str(line),line%2==0,line)

func tower(which:String):
	var key:="unova_facility_b2_tower"
	g.save_data.erase(key)
	g.save_data.unova_tower_area=0
	speak("b2_"+which)
	if not button("进入第 1 区"):return
	await travel(which+"-entry",true)
	if failures:return
	if not g.save_data.has(key):
		check(false,"first round lost "+which)
		return
	check(g.save_data[key].round==1,"keeper defeated")
	speak("b2_"+which)
	await travel(which+"-boss",true)
	check(g.save_data.unova_tower_area>=1,"boss defeated "+which)

func show(era:String):
	var acts=load("res://core/unova_side_activities.gd")
	speak(era+"_musical")
	if not button("",true) or not button(acts.SONGS[2]) or not button(acts.PROPS[2][0]):return
	var moves=["甜蜜挥手","活力跳跃","甜蜜挥手"]
	for i in 3:
		await photo(era+"show"+str(i))
		if not button(moves[i]):return
	await create_timer(.43).timeout
	await photo(era+"bow")
	g._close_all_dialogs()
	check(acts.PROPS[2][1] in g.save_data.unova_props,"real decoration")
	var original:Array=g.save_data.party.duplicate(true)
	for j in [1,4,7,52,152,133,149,147]:
		g.save_data.party.append(party.make(j,70,[33]))
	g.save_data.party[-1].shiny=true
	g.save_data.party[-1].shiny_kind="square"
	var event={"unova_hall":era}
	var campaign=load("res://core/unova_campaign.gd")
	check(campaign.prompt(g,event),"hall prompt")
	await create_timer(.92).timeout
	await photo(era+"hall")
	g._close_all_dialogs()
	var saved:Dictionary=g.save_data.get("hall_of_fame",{})
	check(saved.get("unova_"+era,[]).size()==12,"all 12 partners in "+era)
	check(int(g._flags().get("u%d_hall_entries"%(1 if era=="bw" else 2),0))==1,"registered once")
	g.save_data.party=original
	check(campaign.prompt(g,{"unova_repeat_hall":era}),"repeat hall")
	g._close_all_dialogs()
	check(saved.get("unova_"+era,[]).size()==12,"first clear preserved")
	await process_frame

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
	side=load("res://core/unova_side.gd")
	party=load("res://core/party.gd")
	field=load("res://core/unova_field.gd")
	fac=load("res://core/unova_side_facilities.gd")
	g.save_data.party=[party.make(445,100,[89,242,337]),party.make(9,100,[57,58,70,15]),
		party.make(25,100,[85,98]),party.make(398,100,[413,332])]
	for era in ["bw","b2"]:
		g._flags().merge({"u1_started":true,"u1_ghetsis":era=="b2","u2_started":era=="b2"},true)
		for line in ([0,1] if era=="bw" else [2,3]):
			if failures.is_empty():await subway(era,line)
		if failures.is_empty():await show(era)
	for which in ["hollow","tower"]:
		if failures.is_empty():await tower(which)
	g.queue_free()
	await process_frame
	Save.clear_test_slot()
	print("UNOVA VISITS ", "PASS" if failures.is_empty() else "FAIL"," checks=",checks,
			" routes=",routes," rooms=",legs," ",failures)
	quit(int(not failures.is_empty()))
