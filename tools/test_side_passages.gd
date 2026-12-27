extends "res://tools/field_visit.gd"
## Use the running game's interaction handlers in both optional loops.
## Each itinerary starts at one real landing. Subsequent steps, room exits
## and changes of direction have to follow the field's collision data.

var visits:=0
var counters:=0
var chart_count:=0
var copies:=0
var sightings:=0
var seen:={}

func cross_to(mid:String,arrival:Vector2i,offset:=0)->bool:
	var warp:Dictionary={}
	for row in world.map_data.warps:
		if row.to.map==mid and not row.get("lane",false):
			warp=row
			break
	if warp.is_empty():issue("no gate to "+mid);return false
	var edge:=vec(warp.at)
	var direction:=Vector2i.UP
	if edge.x==0:direction=Vector2i.LEFT
	elif edge.x==world.tile_size.x-1:direction=Vector2i.RIGHT
	elif edge.y==world.tile_size.y-1:direction=Vector2i.DOWN
	var stand_at:=edge-direction+Vector2i(direction.y,direction.x)*offset
	if not walk(stand_at):return false
	world.running=transitions%2==1
	if not go_across(direction,mid,arrival):return false
	if world.walking or world.surfing or not world.pending_warp.is_empty():
		issue("arrival state");return false
	seen[mid]=true
	return true

func look_at(x:int,y:int,face:String,hint:String)->bool:
	if not walk(Vector2i(x,y)):return false
	world.facing=face
	game._on_action()
	var text:=str(game._last_dialog_lines())
	if not text.contains(hint):issue(str([x,y,hint,text]))
	else:sightings+=1
	game._close_all_dialogs()
	return text.contains(hint)

func chart(x:int,y:int)->void:
	if not walk(Vector2i(x,y)):return
	world.facing="right"
	game._on_action()
	await process_frame
	if game.panel_open!=1 or not game.menu_layer.get_child_count():issue("no map");return
	var ui=game.menu_layer.get_child(-1)
	if not ui.get_script().resource_path.ends_with("world_atlas.gd"):issue("wrong panel");return
	for i in 3:
		if not game.panel_open:break
		ui.handle_back()
		await process_frame
	if game.panel_open:issue("navigator return")
	else:chart_count+=1

func village_services()->void:
	# The centre of the arrivals apron remains clear of the navigator.
	if not walk(Vector2i(20,14)):return
	await chart(20,13)
	if not walk(Vector2i(24,11)):return
	game.save_data.party[0].hp=1
	game._on_action()
	if not game._dialogs.is_empty() and game._dialogs[-1].ask_mode:game._dialogs[-1].answered.emit(true)
	game._close_all_dialogs()
	if int(game.save_data.party[0].hp)!=int(game.save_data.party[0].max_hp):issue("nurse")
	else:counters+=1
	if not walk(Vector2i(26,16)):return
	world.facing="right"
	game.save_data.money=1000
	var have:int=game._bag_count("精灵球")
	game._on_action()
	await process_frame
	if game.panel_open!=1 or not game.menu_layer.get_child_count():issue("no merchant");return
	var shop=game.menu_layer.get_child(-1)
	if not shop.get_script().resource_path.ends_with("shop_ui.gd"):issue("shop type");return
	for button in shop.rows.get_children():
		if button is Button and button.text=="200 元":
			button.pressed.emit()
			if not shop.overlay or int(game.save_data.money)!=1000:issue("payment before confirmation");return
			shop.purchase.pressed.emit()
			break
	if int(game.save_data.money)!=800 or game._bag_count("精灵球")!=have+1:issue("payment")
	else:counters+=1
	choose("返回")
	await process_frame
	if game.panel_open:issue("market return")

func cottage()->bool:
	if not cross_to("dream_cottage",Vector2i(7,10)):return false
	if world.street_landing(Vector2i(3,6),false)!=Vector2i(7,10):issue("old mat")
	if world.street_landing(Vector2i(4,6),false)!=Vector2i(8,10):issue("old side")
	await photo("cottage")
	if not look_at(7,4,"up","小册子"):return false
	if not walk(Vector2i(9,4)):return false
	game._on_action()
	await process_frame
	if game.panel_open!=1 or not game.menu_layer.get_child_count():issue("computer");return false
	var ui=game.menu_layer.get_child(-1)
	if not ui.get_script().resource_path.ends_with("pc_ui.gd"):issue("PC dialogue");return false
	ui.closed.emit()
	ui.queue_free()
	await process_frame
	counters+=1
	if not look_at(11,9,"up","花茶"):return false
	if not cross_to("dream_village",Vector2i(9,10)):return false
	if not cross_to("dream_cottage",Vector2i(7,10)):return false
	return cross_to("dream_village",Vector2i(9,10),1)

func snapshot()->void:
	var at:Vector2i=world.player_pos
	if not game._persist():issue("write");return
	var old:Dictionary=Save.load_game()
	if old.map!=current or vec(old.pos)!=at or old.get("street_plan_revision",0)!=1:issue("stored position");return
	if world.resume_footing(at,world.surfing,1)!=at:issue("reload")
	else:copies+=1

func dream()->void:
	enter("dream_village",{})
	seen[current]=true
	await village_services()
	if not await cottage():return
	if not cross_to("dream_oak",Vector2i(33,13),1):return
	if not look_at(19,13,"up","许愿笺"):return
	await photo("oak")
	snapshot()
	if not cross_to("dream_sky",Vector2i(1,13),-1):return
	if not look_at(27,6,"up","风向袋"):return
	if not cross_to("dream_sea",Vector2i(33,15),1):return
	if not look_at(10,12,"up","灯塔"):return
	if not walk(Vector2i(12,27)):return
	snapshot()
	if not cross_to("dream_manor",Vector2i(15,29),1):return
	if not look_at(8,11,"up","花房"):return
	if not walk(Vector2i(15,10)):return
	await photo("clock")
	snapshot()
	if not cross_to("dream_village",Vector2i(17,25)):return
	if not cross_to("unova_pass_dream_village",Vector2i(33,11),-1):return
	if not walk(Vector2i(4,11)):return
	if not cross_to("dream_village",Vector2i(26,25)):return
	visits+=1

func rift()->void:
	enter("distortion_threshold",{})
	seen[current]=true
	if not walk(Vector2i(21,15)):return
	await chart(22,16)
	if not look_at(19,12,"up","星仪"):return
	if not cross_to("distortion_pillars",Vector2i(1,13),1):return
	if not look_at(33,10,"right","箭头"):return
	if not walk(Vector2i(31,19)):return
	if not cross_to("distortion_cascade",Vector2i(19,1),-1):return
	if not walk(Vector2i(28,17)):return
	if not walk(Vector2i(12,11)):return
	await photo("cascade")
	snapshot()
	if not cross_to("distortion_altar",Vector2i(33,15),1):return
	if not look_at(15,13,"up","祭台"):return
	if not cross_to("distortion_threshold",Vector2i(19,29),1):return
	if not cross_to("sinnoh_pass_distortion_threshold",Vector2i(15,1)):return
	if not walk(Vector2i(17,19)):return
	if not cross_to("distortion_threshold",Vector2i(37,7),-1):return
	visits+=1


func roads()->void:
	for era in ["bw","b2","bw"]:
		db.set_unova_era(era)
		enter("unova_pass_alola_hauoli",{"u2_started":era=="b2"})
		seen[current]=true
		var early:bool=era=="bw"
		if not look_at(4,12,"up","飞云市" if early else "立涌市"):return
		if not walk(Vector2i(15,25)):return
		var town:="unova_castelia" if early else "unova_virbank"
		var mat:=Vector2i(78,27) if early else Vector2i(63,30)
		if not cross_to(town,mat):return
		if world.facing!="left":issue("port facing")
		if not go_across(Vector2i.RIGHT,"unova_pass_alola_hauoli",Vector2i(1,13)):return
		if world.facing!="right":issue("walk onto pier")
		visits+=1
	for entry in [
		["unova_pass_blueberry_academy",12,6,15,15],
		["unova_pass_galar_wedgehurst",9,25,19,25],
		["kalos_pass_paldea_n3",1,11,15,1],
		["sinnoh_pass_hisui_jubilife",17,21,1,11]]:
		enter(entry[0],{})
		seen[current]=true
		if not walk(Vector2i(entry[1],entry[2])):return
		if current.ends_with("academy") and not look_at(12,6,"up","鳐鱼"):return
		if not walk(Vector2i(entry[3],entry[4])):return
		visits+=1

func run()->void:
	await begin("galar")
	game.save_data.party=[load("res://core/party.gd").make(813,9,[33])]
	await dream()
	await rift()
	roads()
	var covered:=0
	for k in seen:
		if k.begins_with("dream_") or k.begins_with("distortion_") or "_pass_" in k:covered+=1
	if visits!=9 or covered!=17 or counters!=3 or chart_count!=2 or sightings!=13 or copies!=4:issue("coverage")
	print("SIDE PASSAGES ","PASS" if problems.is_empty() else "FAIL"," maps=",covered,
		" itineraries=",visits," steps=",steps," transfers=",transitions," counters=",counters,
		" atlases=",chart_count," text=",sightings," writes=",copies," errors=",problems.size())
	await done()
