extends "res://tools/field_visit.gd"
const Puzzle=preload("res://scenes/galar_ruin_lamps.gd")
var roster
var stones:=0
var checks:=0
var saved:=0

func settle()->void:
	for i in 6:await process_frame

func can_choose()->bool:
	return world.npcs.any(func(n):return n.get("role","")=="dlc_split")

func panel():
	for obj in game.menu_layer.get_children():
		if obj is Puzzle and not obj.is_queued_for_deletion():return obj
	return null

func open_gate()->void:
	game._on_action()
	await settle()
	for i in 4:
		if game._dialogs.is_empty():break
		game._on_action()
		await settle()

func map_lights(expected:Array)->bool:
	var floor_node=world.find_child("RuinLamps",true,false)
	var plates=world.find_child("RuinTablets",true,false)
	if floor_node==null or plates==null:issue("no tablets");return false
	if floor_node.lit!=expected or plates.lit!=expected:issue("wrong lights "+str(floor_node.lit));return false
	return true

func visit()->void:
	enter("crown_ruins",{"g_started":true,"g_version":"sword","dlc_pass":true,
		"dlc_steel":true,"dlc_ice":false,"dlc_rock":true,"dlc_split":false})
	await settle()
	if can_choose():issue("unlocked without ice")
	for i in Puzzle.SPOTS.size():
		if not walk(Vector2i(16,10)+Puzzle.SPOTS[i]):return
		stones+=1
	if not walk(Vector2i(18,8)):return
	if world.can_enter(Vector2i(18,7),Vector2i.UP):issue("passed through slab")
	if not map_lights([5]):return
	await photo("unlit")
	if not walk(Vector2i(18,9)):return
	world.taken.dlc_ice=true
	world.refresh_story_actors(world.taken)
	if not can_choose():issue("missing actor");return
	await open_gate()
	if panel()!=null or world.taken.has("dlc_last_giant"):issue("missing party check")
	await settle()
	for id in [377,378,379]:game.save_data.party.append(roster.make(id,70,[33,45]))
	await open_gate()
	var menu=panel()
	if menu==null:issue("missing lamp screen "+str([game._last_dialog_lines(),game.panel_open,game.cur_story]));return
	for i in 10:
		var b=menu.lamps[i]
		if not Rect2(Vector2.ZERO,Vector2(480,320)).encloses(b.get_global_rect()):issue("offscreen")
		if minf(b.size.x,b.size.y)<44:issue("small hit")
		for j in i:
			if b.get_global_rect().intersects(menu.lamps[j].get_global_rect()):issue("overlapping targets")
		b.button_pressed=true
	menu.check()
	if not menu.hint.text.contains("没有回应"):issue("wrong answer")
	for i in 10:menu.lamps[i].button_pressed=i in menu.DRAGON
	if not "7 / 7" in menu.count.text:issue("incorrect count")
	await photo("dragon")
	if not choose("离开"):return
	await settle()
	if panel()!=null or world.taken.has("dlc_last_giant") or not can_choose():issue("cancelling chose a path")
	# Simulate both persisted choices independently. The expedition journey
	# handles the actual catch, team changes and the other shrine battles.
	for id in [894,895]:
		world.taken.dlc_last_giant=id
		world.taken.dlc_split=true
		world.refresh_story_actors(world.taken)
		var expected:Array=Puzzle.DRAGON if id==895 else Puzzle.ELECTRIC
		await settle()
		if not map_lights(expected):return
		if can_choose():issue("ghost")
		if not game._persist():issue("failed save")
		game._restore_from_save()
		await settle()
		if world.player_pos!=Vector2i(18,9) or not map_lights(expected):issue("reload")
		await photo(str(id))
		saved+=1
		checks+=expected.size()

func run()->void:
	await begin("galar")
	roster=load("res://core/party.gd")
	game.save_data.party=[roster.make(810,50,[33,45])]
	await visit()
	if saved!=2 or stones!=10 or checks!=14:issue("coverage")
	print("RUIN RELIEF ","PASS" if problems.is_empty() else "FAIL"," steps=",steps,
		" floor=",stones," solved_lights=",checks," reloads=",saved," issues=",problems.size())
	await done()
