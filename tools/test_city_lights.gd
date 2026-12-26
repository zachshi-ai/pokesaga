extends "res://tools/island_route.gd"
var checks:=0
var saved:=0
const Grid=preload("res://core/city_grid.gd")
const Field=preload("res://core/emerald_field.gd")

func lights(on:bool,tag:String)->void:
	for n in 9:await process_frame
	for f in world.get_children():
		if not f is Field or f.is_queued_for_deletion():continue
		for lamp in f.get_children():
			if not lamp is Grid:continue
			if lamp.powered!=on or lamp.eyes.is_empty() or lamp.lines.size()<5:issue("power "+tag);return
			var frame:int=lamp.frame
			for n in 8:await process_frame
			if lamp.frame==frame:issue("no current "+tag);return
			if world.taken.a_version=="ultra_sun":await photo(tag)
			checks+=1
			return
	issue("lights missing "+tag)

func city(v:String)->void:
	game._flags().clear()
	var sun:=v=="ultra_sun"
	var altar:="altar" if sun else "moone"
	enter("alola_"+altar,{"a_started":true,"a_version":v,"a_starter":722,"a_altar":true,"a_dragon":true})
	check_gate("megalopolis",true)
	world.taken.a_wormhole=true
	check_gate("megalopolis",false)
	if not through("megalopolis",Vector2i.UP):return
	check_gate("megalo_tower",true)
	check_gate("poni_wormhole",true)
	if not await encounter("a_tower"):return
	check_gate("megalo_tower",false)
	if not walk(Vector2i(29,17)):return
	await lights(false,"before")
	if not through("megalo_tower",Vector2i.UP):return
	if not walk(Vector2i(18,19)):return
	await lights(false,"summit")
	if not await encounter("a_ultra_necrozma"):return
	await lights(true,"daybreak")
	if not through("megalopolis",Vector2i.DOWN):return
	await lights(true,"after")
	check_gate("poni_wormhole",false)
	if not await encounter("a_poipole"):return
	if not game._persist():issue("save");return
	var at:Vector2i=world.player_pos
	game._restore_from_save()
	if world.player_pos!=at or world.map_data.id!=current:issue("reload");return
	saved+=1
	travel=flood(PackedByteArray(),{})
	await lights(true,"again")
	if not await encounter("a_poipole_return"):return
	check_gate(altar,false)
	check_gate("moone" if sun else "altar",true)
	if not through(altar,Vector2i.UP):return

func run()->void:
	await begin("alola","ultra_moon")
	for v in ["ultra_sun","ultra_moon"]:
		await city(v)
		if problems:break
	if transitions!=8 or locks!=16 or retired!=8 or checks!=10 or saved!=2:issue("coverage")
	print("RETURN OF LIGHT ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions,
		" gates=",locks," cast=",cast_count," retired=",retired," circuits=",checks," saves=",saved)
	await done()
