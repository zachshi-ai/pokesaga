extends "res://tools/island_route.gd"
## From the fishing piers, find all three harvests and return to the pier
## after the succession at the ruins. The second flute unlocks the canyon.
var branches:=0
var saved:=0
var fruit:=0
var bells:=0

func reopen()->void:
	var at:Vector2i=world.player_pos
	if not game._persist():issue("save");return
	game._restore_from_save()
	if world.player_pos!=at or world.map_data.id!=current:issue("reopen");return
	travel=flood(PackedByteArray(),{})
	saved+=1

func trees(v:String)->void:
	for at in [Vector2i(27,17),Vector2i(55,46),Vector2i(76,28)]:
		if not walk(at+Vector2i.DOWN):return
		if v=="sun":await photo("tree"+str(at.x))
		for i in 2:
			if i:reopen()
			game._on_action()
			if not str(game._last_dialog_lines()).contains("明天再来" if i else "拾到了"):
				issue("harvest "+str([at,game._last_dialog_lines()]))
			else:fruit+=1
			game._close_all_dialogs()
	for y in [40,41,42]:
		for x in range(55,68):
			if not walk(Vector2i(x,y)):return
			if x==61 and y==41 and v=="moon":await photo("deck")
		branches+=1

func ranch(v:String)->void:
	if not walk(Vector2i(24,35)):return
	world.step_interact()
	if not world.last_obj.get("pen_bell",false):issue("missing bell");return
	game._on_action()
	if not str(game._last_dialog_lines()).contains("重泥挽马"):issue("silent bell");return
	for t in 180:
		world.ranch_layer._process(1./60)
		for n in world.ranch_layer.occupants:
			if not world.is_blocked(Vector2i(n.position/16.)):issue("escape");return
	if world.ranch_layer.occupants.filter(func(n):return n.arrived).size()!=2:issue("herd")
	else:bells+=1
	game._close_all_dialogs()
	if v=="moon":await photo("pen")

func tour(v:String)->void:
	game._flags().clear()
	enter("alola_seafolk",{"a_started":true,"a_version":v,"a_starter":722,"a_flute1":true,
		"a_mudsdale":true,"a_sharpedo":true,"a_nihilego":true})
	if not await encounter("a_seafolk"):return
	if not through("wilds",Vector2i.UP):return
	if not through("poni_wilds_beach",Vector2i.LEFT):return
	if not through("wilds",Vector2i.RIGHT):return
	await trees(v)
	if not through("ancient_path",Vector2i.RIGHT):return
	check_gate("canyon",true)
	check_gate("poni_grove",true)
	if not await encounter("a_machamp"):return
	if not through("hapu_home",Vector2i.UP):return
	reopen()
	if not through("ancient_path",Vector2i.DOWN):return
	if world.player_pos!=Vector2i(22,22):issue("home exit")
	if v=="sun":await photo("home")
	await ranch(v)
	if not through("poni_breaker_coast",Vector2i.DOWN):return
	if not through("hope",Vector2i.UP):return
	if not await encounter("a_hapu_chosen"):return
	if not through("poni_breaker_coast",Vector2i.DOWN):return
	if not through("ancient_path",Vector2i.UP):return
	check_gate("canyon",true)
	if not through("wilds",Vector2i.LEFT):return
	if not through("seafolk",Vector2i.DOWN):return
	if not through("exeggutor",Vector2i.DOWN):return
	if v=="moon" and walk(Vector2i(16,28)):await photo("pier")
	if not await encounter("a_flute2"):return
	if not walk(Vector2i(23,50)):return
	if v=="moon":await photo("ring")
	if not through("seafolk",Vector2i.LEFT):return
	if not through("wilds",Vector2i.UP):return
	if not through("ancient_path",Vector2i.RIGHT):return
	check_gate("canyon",false)
	if not await encounter("a_skull_apology"):return
	reopen()

func run()->void:
	await begin("alola","sun")
	game.save_data.party=[load("res://core/party.gd").make(722,51,[33])]
	for v in ["sun","moon","ultra_sun","ultra_moon"]:await tour(v)
	if transitions!=64 or bells!=4 or fruit!=24 or branches!=12 or locks!=16 or retired!=20 or saved!=20:issue("coverage")
	print("PONI WILDS ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions,
		" bells=",bells," harvests=",fruit," bridges=",branches," cast=",cast_count," retired=",retired," locks=",locks,
		" reloads=",saved," issues=",problems.size())
	await done()
