extends "res://tools/test_kalos_parfum.gd"
## Enter each detour from the arrival road, sit, talk and return to
## another entrance. Verify all former saves at the new footprints.
const TRAILS={
	"4":[[82,124],[61,82],[40,53,"seat"],[43,54,"写生的少女","down"],[80,53,"seat"],[61,12]],
	"16":[[115,6],[107,28],[114,25,"seat"],[111,27,"露营的少年","up"],[94,7]],
	"21":[[84,60],[58,44,"notice"],[39,43]],
	"8":[[99,94],[94,71,"巡滩人","up"],[90,29,"补网的渔夫","up"],[89,29,"glass"],[88,29,"glass"],[87,29,"glass"],[99,7]],
	"ambrette":[[75,25],[63,51,"海岸调查员","up"],[68,23]],
	"cyllage":[[97,123],[92,116],[87,116,"seat"],[87,117,"观赛的小孩","right"],[78,113],[93,93]],
	"shalour":[[83,117],[67,101],[72,96],[67,87,"捡贝壳的小孩","right"],[51,117]]}
var rests:=0
var recovered:=0
var greetings:=0
var notices:=0
var vistas:=0

func sit_here()->void:
	var member:Dictionary=game.save_data.party[0]
	member.hp=3
	member.status="poison"
	for yes in [false,true]:
		action("up")
		if not press("和伙伴休息" if yes else "继续赶路"):return
		game._close_all_dialogs()
		member=game.save_data.party[0]
		if not check(int(member.hp)==(int(member.max_hp) if yes else 3) and
				(member.get("status","")=="poison")!=yes,"rest changed wrong state"):return
	reload_walk()
	if not check(int(game.save_data.party[0].hp)>3,"did not keep rest"):return
	rests+=1

func glass()->void:
	var pos:Vector2i=world.player_pos
	var story:Dictionary=game._flags().duplicate(true)
	var facing:Vector2i=pos+U
	if not check(world.is_blocked(facing) and world.object_at(facing).has("lookout"),"disconnected glass"):return
	world.facing="up"
	world._sync_player()
	await shot("deck%d"%pos.x)
	game._on_action()
	if not check(game.panel_open==1 and game._dialogs.is_empty(),"no telescope"):return
	var view=game.menu_layer.get_children().back()
	if not check(view.has_method("turn") and view.is_visible_in_tree(),"wrong panel"):return
	var delta:=-1 if pos.x==89 else 1
	for j in range(4):
		var idx:=posmod(j*delta,4)
		var point:Vector2i=[Vector2i(70,56),Vector2i(88,21),Vector2i(92,41),Vector2i(95,70)][idx]
		if not check(view.index==idx and view.lens.is_current() and
				view.lens.position.distance_to(Vector2(point*16+Vector2i(8,8)))<18.,"wrong view"):return
		for wait in 2:await process_frame
		for f in world._tile_nodes:
			if f.get_script()!=preload("res://core/emerald_field.gd"):continue
			if not check(f.current==f._chunk(point),"scenery stayed on shore"):return
		if pos.x==88:await shot("look%d"%j)
		if not check(view.caption.get_combined_minimum_size().x<=view.size.x-120,"overlong label"):return
		view.get_node("Previous" if delta<0 else "Next").pressed.emit()
		vistas+=1
	if pos.x==88:
		for child in view.get_children():
			if child is Button and child.text=="返回":child.pressed.emit()
	else:game._on_back()
	await process_frame
	if not check(game.panel_open==0 and not world.has_meta("lookout_cell") and world.cam.is_current() and world.player_pos==pos and
			game._flags()==story and world.map_data.id==current,"view moved player or changed story"):return
	reload_walk()

func trail(key:String)->void:
	if not issues.is_empty():return
	var route:Array=TRAILS[key]
	place(key,route[0][0],route[0][1])
	if not check(not world.is_blocked(world.player_pos),"bad entry"):return
	for point in route.slice(1):
		if not seek(point[0],point[1]):return
		if point.size()<3:
			if key=="4" and point[1]==82:await shot("lake")
			continue
		if point[2]=="glass":
			await glass()
			if not issues.is_empty():return
			continue
		if point[2]=="seat":
			await shot("seat"+str(point[0]))
			sit_here()
			continue
		if point[2]=="notice":
			if not check("流星小屋" in str(world.object_at(world.player_pos+U).get("text","")),"notice"):return
			world.facing="up"
			game._on_action()
			if not check(not game._dialogs.is_empty(),"could not read"):return
			notices+=1
		else:
			world.facing=point[3]
			var who:Dictionary=world._npc_at(world.player_pos+world._dir_vec())
			if not check(who.get("name","")==point[2],"absent "+point[2]):return
			await shot(key)
			game._on_action()
			if not check(not game._dialogs.is_empty(),"cannot speak "+point[2]):return
			greetings+=1
		game._close_all_dialogs()

func recover(key:String)->void:
	if not issues.is_empty():return
	current="kalos_"+key
	var m:Dictionary=db.load_map("kalos",current)
	var found:={}
	for row in m.get("street_refuges",[]):
		var q:=vec(row)
		if found.has(q):continue
		found[q]=true
		var frame:Dictionary=game.save_data.duplicate(true)
		frame.region="kalos"
		frame.map=current
		frame.pos=[q.x,q.y]
		frame.surfing=false
		frame.street_plan_revision=1
		if not Save.save(frame):report("old save");return
		game._restore_from_save()
		game._close_all_dialogs()
		var allowed:=Vector2i(int(row[2]),int(row[3]))
		if not check(world.map_data.id==current and world.player_pos==allowed and
				not world.is_blocked(allowed) and world.warp_at(allowed).is_empty(),"wrong refuge "+str(q)):return
		reload_walk()
		recovered+=1
		if recovered%10==0:await process_frame

func run()->void:
	db=root.get_node("Data")
	var args:=OS.get_cmdline_user_args()
	if not args.is_empty() and args[0].is_absolute_path():snapshots=args[0]
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	game.snd.music_on=false
	game.snd.sfx_on=false
	game.snd.stop_music()
	await preload("regional_start.gd").enter(game,"kalos")
	game._close_all_dialogs()
	world=game.world
	game._flags().merge({"k_starter":656,"k_rules":true,"k_dressed":true,
		"k_dex_helpers":true,"k_plant":true,"k_giant":true,"k_prism":true,"k_parade":true},true)
	game.save_data.party=[load("res://core/party.gd").make(130,56,[33,57,127])]
	for key in TRAILS:await trail(key)
	for key in TRAILS:await recover(key)
	game.queue_free()
	for wait in 6:await process_frame
	Save.clear_test_slot()
	if rests!=4 or greetings!=7 or notices!=1 or recovered!=95 or vistas!=12:report("incomplete detour")
	print("KALOS VERGES ","PASS" if issues.is_empty() else "FAIL"," walked=",steps," rests=",rests,
		" views=",vistas," greetings=",greetings," signs=",notices," old=",recovered," reloads=",saves)
	quit(0 if issues.is_empty() else 1)
