extends "res://tools/field_visit.gd"
var loops:=0
var views_seen:=0
var saves:=0
var displays:=0

func finish_dialog()->void:
	for i in 14:
		if game._dialogs.is_empty():return
		game._on_action()
		await process_frame
	issue("dialog stayed open")

func mural(version:String)->void:
	enter("galar_stow",{"g_started":true,"g_version":version,"g_starter":810,"g_badge_4":true,
		"g_gym_4_ready":true,"g_mural":false})
	if not walk(Vector2i(22,12)):return
	if not world.npcs.any(func(n):return n.get("role","")=="g_mural"):issue("cast")
	if world.terrain_phase!="":issue("open too early")
	await photo(version+"_sun")
	if not walk(Vector2i(22,11)):return
	game._on_action()
	await process_frame
	if not str(game._last_dialog_lines()).contains("圆盘"):issue("tablet")
	await finish_dialog()
	# Only change the story flag here. The campaign suite fights Bede.
	world.taken.g_mural=true
	world.refresh_story_actors(world.taken)
	await process_frame
	if world.terrain_phase!="g_mural" or world.npcs.any(func(n):return n.get("role","").begins_with("g_mural")):issue("late cast")
	await photo(version+"_opened")
	game._on_action()
	await process_frame
	if not str(game._last_dialog_lines()).contains("英雄"):issue("no relief")
	await finish_dialog()
	if not game._persist():issue("save");return
	game._restore_from_save()
	if world.terrain_phase!="g_mural" or world.player_pos!=Vector2i(22,11):issue("restored")
	if not walk(Vector2i(14,9)):return
	if not go_across(Vector2i.UP,"galar_stow_hall_room",Vector2i(11,12)):return
	if not walk(Vector2i(11,4)):return
	if not go_across(Vector2i.UP,"galar_gym_4_mission",Vector2i(14,40)):return
	if not walk(Vector2i(14,41)):return
	if not go_across(Vector2i.DOWN,"galar_stow_hall_room",Vector2i(11,4)):return
	if not walk(Vector2i(11,12)):return
	if not go_across(Vector2i.DOWN,"galar_stow",Vector2i(14,9)):return
	if world.terrain_phase!="g_mural":issue("mural on return")
	displays+=1
	saves+=1

func loop(reverse:bool)->void:
	enter("galar_ballonlea",{"g_started":true,"g_version":"sword","g_starter":810,
		"g_mural":true,"g_gym_5_ready":reverse})
	var path:=[Vector2i(18,18),Vector2i(26,18),Vector2i(26,22),Vector2i(29,22),
		Vector2i(29,25),Vector2i(29,29),Vector2i(27,29),Vector2i(19,29),
		Vector2i(19,25),Vector2i(18,20),Vector2i(18,18)]
	if reverse:path.reverse()
	for at in path:
		if not walk(at):return
		if world.surfing:issue("wet deck")
		if at==Vector2i(29,25):
			world.facing="right"
			world.finish_walk()
			world.step_interact()
			if world.last_npc.get("name","")!="守灯人":issue("lamp keeper")
			if reverse:await photo("lights")
			views_seen+=1
		elif at==Vector2i(27,29):
			world.facing="down"
			world.finish_walk()
			game._on_action()
			if world.seat.offset!=Vector2i.DOWN:issue("seat")
			if not reverse:await photo("lilies")
			if not game._persist():issue("save");return
			game._restore_from_save()
			if world.player_pos!=at or world.surfing or world.seat.offset!=Vector2i.ZERO:issue("reload bench")
			saves+=1
	if not walk(Vector2i(15,26)):return
	if not reverse:await photo("clinic")
	loops+=1

func run()->void:
	await begin("galar")
	for version in ["sword","shield"]:await mural(version)
	for reverse in [false,true]:await loop(reverse)
	if loops!=2 or views_seen!=2 or saves!=4 or displays!=2:issue("coverage")
	print("LANTERN WALK ","PASS" if problems.is_empty() else "FAIL"," displays=",displays,
		" loops=",loops," steps=",steps," saves=",saves," issues=",problems.size())
	await done()
