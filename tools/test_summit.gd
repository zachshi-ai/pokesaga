extends "res://tools/island_route.gd"
## Walk both directions and use the working lift from the NPC's dialogue.
## The full games replay the battles. Here we also test states before each.
var denied:=0
var rides:=0
var cancels:=0
var saved:=0
var landing_checks:=0
var finds:=0
const LOWER:="alola_lanakila"
const UPPER:="alola_lanakila_119"

func chair(mode:int,v:String)->bool:
	var up:=current==LOWER
	var to:=UPPER if up else LOWER
	var here:=vec(world.map_data.lift_stop)-Vector2i.DOWN
	if not walk(here):return false
	world.facing="up"
	world.finish_walk()
	game._on_action()
	if mode==2:
		game.run_held=true
		game.held_dir="up"
	if not choose("我想步行" if mode==0 else ("去山顶" if up else "回山脚")):return false
	if mode!=2:
		if world.map_data.id!=current or world.player_pos!=here:issue("unauthorised lift");return false
		if mode==1:
			if game._dialogs.is_empty():issue("no explanation");return false
			game._close_all_dialogs()
			denied+=1
		else:
			if game.panel_open:issue("cannot cancel")
			cancels+=1
		return true
	current=world.map_data.id
	if current!=to or world.player_pos!=vec(world.map_data.lift_stop) or world.facing!="down":
		issue("wrong end "+str([to,current,world.player_pos]));return false
	if game.held_dir!="" or game.run_held or world.bike:issue("kept running");return false
	rides+=1
	if not game._persist():issue("cannot save");return false
	var prev:Vector2i=world.player_pos
	game._restore_from_save()
	if world.player_pos!=prev or world.is_blocked(prev):issue("reload")
	else:saved+=1
	travel=flood(PackedByteArray(),{})
	if v=="sun":await photo(to+"-lift")
	return true

func revisit(back:bool)->void:
	for mid in ["lanakila_117","lanakila_118","lanakila_119","center_lanakila"]:
		check_gate(mid,back)
		var key:String="alola_"+mid
		if plot.old_road_landing(key,world.taken)!=(LOWER if back else key):issue("old save "+key)
		else:landing_checks+=1

func ascend(v:String)->void:
	game._flags().clear()
	var ultra:=v.begins_with("ultra")
	enter("alola_tapu",{"a_version":v,"a_started":true,"a_starter":722,"a_mudsdale":true,"a_rotom":true,
		"a_hapu":true,"a_nebby":not ultra,"a_dragon":true,"a_ride_charizard":true,"k_champion":true})
	if not through("lanakila",Vector2i.UP):return
	revisit(true)
	if not await chair(0,v):return
	if not await chair(1,v):return
	if not await encounter("a_gladion_last"):return
	if not await chair(1,v):return
	revisit(false)
	if not through("lanakila_117",Vector2i.UP):return
	if ultra:
		if not await encounter("a_mount_necrozma"):return
	elif world._npc_at(Vector2i(98,92)).get("role","")=="a_mount_necrozma":issue("wrong version")
	if not through("lanakila_118",Vector2i.UP):return
	if not walk(Vector2i(15,40)):return
	if v=="moon":await photo("ice")
	if not through("lanakila_119",Vector2i.UP):return
	game._mark_fly_visits()
	if not through("center_lanakila",Vector2i.UP):return
	if not through("lanakila_119",Vector2i.DOWN):return
	if v=="sun":await photo("clinic")
	if not ultra:
		check_gate("league",true)
		if not await encounter("a_hau_last","sun"):return
	check_gate("league",false)
	if not walk(Vector2i(57,46)):return
	if v=="ultra_moon":await photo("star")
	if not through("league",Vector2i.UP):return
	if not through("lanakila_119",Vector2i.DOWN):return
	if not await chair(0,v):return
	if not await chair(2,v):return
	if not await chair(2,v):return
	for dest in ["lanakila_118","lanakila_117","lanakila","tapu"]:
		for item in world.map_data.alola_item_tiles:
			if not walk(vec(item.at)):return
			finds+=1
		if not through(dest,Vector2i.DOWN):return

func run()->void:
	await begin("alola","sun")
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		await ascend(v)
		if problems:break
	if transitions!=48 or rides!=8 or cancels!=8 or denied!=8 or retired!=8 or finds!=20 or locks!=38 or landing_checks!=32 or saved!=8:issue("coverage")
	print("SNOW LINE ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions," rides=",rides,
		" denied=",denied," cancels=",cancels," cast=",cast_count," retired=",retired," gates=",locks,
		" items=",finds," old=",landing_checks," reloads=",saved)
	await done()
