extends "res://tools/field_visit.gd"
const TOWN="crown_freezington"
var visits:=0

func active(role:String)->bool:
	return world.npcs.any(func(n):return n.get("role","")==role)

func read_plinth(crown:bool,from_right:bool)->void:
	var flags:={"g_started":true,"g_version":"sword","dlc_pass":true,"dlc_clues":true,
		"dlc_crown":crown,"dlc_king":false}
	enter(TOWN,flags)
	for i in 4:await process_frame
	if active("dlc_king")!=crown or world.terrain_phase!="":issue("before")
	for via in [Vector2i(14,6),Vector2i(20,6),Vector2i(17,12)]:
		if not walk(via):return
	if not walk(Vector2i(18 if from_right else 17,11 if from_right else 10)):return
	if not crown:await photo("plinth")
	elif not from_right:await photo("returned")
	game._on_action()
	await process_frame
	if game._dialogs.is_empty():issue("quiet square "+str([world.player_pos,world.last_event,game.panel_open]));return
	if crown and game.cur_story.get("id","")!="dlc_king":issue("no king")
	for i in 10:
		if game._dialogs.is_empty():break
		game._on_action()
		await process_frame
	if crown!=bool(game._flags().get("dlc_king",false)) or crown!=(world.terrain_phase=="dlc_king"):
		issue("bad repair");return
	if active("dlc_king") or active("dlc_seeds")!=crown:issue("after")
	if crown:
		if from_right:await photo("returned2")
		else:await photo("restored")
		game._restore_from_save()
		if world.terrain_phase!="dlc_king" or not active("dlc_seeds"):issue("reload")
		if not walk(Vector2i(17,10)):return
		game._on_action()
		await process_frame
		if game._dialogs.is_empty() or game.cur_story.get("id","")=="dlc_king":issue("repeat")
		game._close_all_dialogs()
		await process_frame
		if not walk(Vector2i(8,10)):return
		world.step_interact()
		if world.last_npc.get("role","")!="dlc_seeds":issue("sower missing")
	visits+=1

func run()->void:
	await begin("galar")
	await read_plinth(false,false)
	await read_plinth(true,false)
	await read_plinth(true,true)
	await read_plinth(false,false)
	if visits!=4:issue("missing visits")
	print("FROST SQUARE ","PASS" if problems.is_empty() else "FAIL"," visits=",visits," steps=",steps," errors=",problems.size())
	await done()
