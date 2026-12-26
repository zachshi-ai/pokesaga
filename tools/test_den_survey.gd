extends "res://tools/galar_visit.gd"
## Max Lair expedition. Check branching, retreat, autosave and re-entry.
## Both West-East-West and East-West-East combat are covered in the
## corresponding expansion journey, with a separate party integrity check.
const Trail=preload("res://core/galar_adventure_rooms.gd")
var automatic:=0
var sides:=0
var barred:=0
var rescued:=0
var returns:=0
var notes:=0

func loaded(mid:String,spot:Vector2i)->bool:
	current=mid
	passage={}
	world.finish_walk()
	if world.map_data.id!=mid or world.player_pos!=spot or world.is_blocked(spot):
		issue("position "+str([world.map_data.id,world.player_pos,spot]));return false
	travel=flood(PackedByteArray(),{})
	game._refresh_hud()
	return true

func autosave()->bool:
	var disk:=Save.load_game()
	var at:Vector2i=world.player_pos
	if disk.get("map","")!=current or vec(disk.pos)!=at:issue("stale disk position "+str([disk.get("map"),disk.pos]));return false
	var stage:int=game._flags().get("dlc_field_adventure",{}).get("stage",-1)
	game._restore_from_save()
	if game._flags().get("dlc_field_adventure",{}).get("stage",-1)!=stage:issue("lost stage");return false
	automatic+=1
	return loaded(current,at)

func trip(i:int,want:String,spot:Vector2i)->bool:
	var row:Dictionary=world.map_data.warps[i]
	var dir:=Vector2i.UP if row.trigger=="door" else Vector2i.DOWN
	if not walk(vec(row.at)-dir):return false
	passage={}
	if not world.step(dir):issue("no step");return false
	world.tick_walk(1.)
	steps+=1
	if passage.is_empty():
		if not world.step(dir):issue("no outward step");return false
		world.tick_walk(1.)
		steps+=1
	if passage.get("map")!=row.to.map:issue("wrong opening");return false
	game._on_warp_ready(passage)
	passage={}
	if want=="barrier":
		if world.map_data.id!=current or not game.toast.visible:issue("stage bypass");return false
		game.toast.hide()
		barred+=1
		return true
	if want=="confirm":return true
	transitions+=1
	return loaded(want,spot) and autosave()

func start_run()->bool:
	game._flags().clear()
	enter(Trail.CAMP,{"g_started":true,"g_version":"sword","g_starter":813,"dlc_peony":true,"dlc_pass":true,"g_water_bike":true})
	if not read_at(18,11,"每层") or not read_at(11,15,"租借须知"):return false
	notes+=2
	if not walk(Vector2i(14,10)):return false
	await photo("camp")
	if not trip(1,"barrier",Vector2i.ZERO):return false
	if not walk(Vector2i(14,9)):return false
	world.facing="up"
	game._on_action()
	game._close_all_dialogs()
	await process_frame
	if not choose("巨沼怪"):return false
	await process_frame
	return loaded(Trail.PREFIX+"fork_1",Vector2i(12,15)) and autosave()

func bends()->void:
	if not await start_run():return
	for i in range(1,4):
		var mid:=Trail.PREFIX+"fork_"+str(i)
		for x in [10,14]:
			if not read_at(x,15,"西" if x==10 else "东"):return
			notes+=1
		if not walk(Vector2i(12,7)):return
		await photo("fork"+str(i))
		for number in 2:
			var id:=Trail.PREFIX+str(i)+("_right" if number else "_left")
			if not trip(1+number,id,Vector2i(13,16)):return
			if not walk(Vector2i(13,9)):return
			var npc:Dictionary=world._npc_at(Vector2i(13,8))
			var species:int=Trail.PATHS[i-1][number]
			if npc.get("field_art","")!="galar_venue_"+str(species):issue("wrong sprite")
			await photo("room"+str(i)+str(number))
			if not trip(1,"barrier",Vector2i.ZERO):return
			if not trip(0,mid,Vector2i(19 if number else 5,4)):return
			sides+=1
		var state:Dictionary=game._flags().dlc_field_adventure
		state.defeated=Trail.PREFIX+str(i)+"_left"
		if not trip(2,"barrier",Vector2i.ZERO):return
		if not trip(1,state.defeated,Vector2i(13,16)):return
		if not walk(Vector2i(13,9)):return
		world.facing="up"
		game._on_action()
		await process_frame
		if not choose("保留租借伙伴"):return
		await process_frame
		if not loaded(Trail.PREFIX+("nest" if i==3 else "fork_"+str(i+1)),Vector2i(13,16) if i==3 else Vector2i(12,15)) or not autosave():return
	if not walk(Vector2i(13,9)):return
	await photo("last")
	if not trip(0,"confirm",Vector2i.ZERO):return
	await process_frame
	if not choose("继续调查"):return
	await process_frame
	if not loaded(Trail.PREFIX+"nest",Vector2i(13,17)):return
	if not trip(0,"confirm",Vector2i.ZERO):return
	await process_frame
	if not choose("返回营地"):return
	await process_frame
	if not loaded(Trail.CAMP,Vector2i(14,5)) or not autosave():return
	if game._flags().has("dlc_field_adventure"):issue("rental leaked")
	returns+=1


func rescue()->void:
	if not await start_run():return
	Trail.advance(game,324,true)
	if not loaded(Trail.PREFIX+"fork_2",Vector2i(12,15)) or not autosave():return
	game._do_warp({"region":"crown","map":"crown_slippery","at":[29,11]})
	if not loaded("crown_slippery",Vector2i(29,11)) or not autosave():return
	if not door(Trail.CAMP,Vector2i.UP):return
	if not trip(1,Trail.PREFIX+"fork_2",Vector2i(12,15)):return
	if int(game._flags().dlc_field_adventure.rental.species_id)!=324:issue("lost rental")
	rescued+=1
	if not trip(0,"confirm",Vector2i.ZERO):return
	await process_frame
	if not choose("返回"):return
	await process_frame
	if not loaded(Trail.PREFIX+"fork_2",Vector2i(12,16)):return
	# Interrupted retreat in an older save. The owner should be restored
	# to camp, without creating a new rental or clearing the earlier story.
	game._flags().erase("dlc_field_adventure")
	if not game._persist():issue("save");return
	game._restore_from_save()
	if not loaded(Trail.CAMP,Vector2i(14,5)):return
	if not game._flags().get("dlc_peony",false):issue("story lost")
	rescued+=1

func run()->void:
	await begin("galar")
	await bends()
	if not problems:await rescue()
	if notes!=10 or sides!=6 or barred!=11 or rescued!=2 or returns!=1 or automatic<20:issue("coverage")
	print("DEN SURVEY ","PASS" if not problems else "FAIL"," steps=",steps," trips=",transitions," sides=",sides," barred=",barred,
		" notes=",notes," exits=",returns," autosave=",automatic," recover=",rescued," issues=",problems)
	await done()
