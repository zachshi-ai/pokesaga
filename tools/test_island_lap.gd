extends "res://tools/field_visit.gd"
## Exercise the scenic oval through the same NPC, B and movement handlers as touch.
const Lap=preload("res://core/island_lap.gd")
var legs:=0
var laps:=0

func ready_up()->bool:
	if not walk(Vector2i(33,30)):return false
	world.facing="down"
	game._on_action()
	await process_frame
	if not choose("开始计时"):return false
	game._close_all_dialogs()
	if not world.has_meta(Lap.RUN):issue("registration");return false
	return true

func leg(x:int,y:int)->bool:
	var dest:=Vector2i(x,y)
	for j in 48:
		var from:Vector2i=world.player_pos
		if from==dest:legs+=1;return true
		var move:Vector2i=(dest-from).sign()
		game._move(DIR[move])
		if world.player_pos!=from+move:issue("snag at "+str(from)+" "+str(game._last_dialog_lines()));return false
		world.tick_walk(1.)
		steps+=1
		if not passage.is_empty():issue("left course");return false
		if world.running:await process_frame
	issue("leg too long")
	return false

func loop(fast:bool)->void:
	if not await ready_up():return
	if fast:game._btn_b.button_down.emit()
	await process_frame
	for row in [[33,29],[18,29],[18,27],[16,27],[16,20],[18,20],[18,18],[37,18],[37,20],[39,20],[39,27],[37,27],[37,29],[29,29]]:
		if not await leg(row[0],row[1]):return
		if row==[18,29] and not fast:
			# Simulate a rest on the slower attempt.
			if world.has_meta(Lap.RUN):world.get_meta(Lap.RUN).start-=8000
		if fast:
			if not world.running:issue("B")
			if row in [[16,20],[37,18],[39,27]]:await photo("gate"+str(row[0]))
	if fast:game._btn_b.button_up.emit()
	if world.has_meta(Lap.RUN) or not game._flags().has(Lap.BEST):issue("not finished");return
	laps+=1
	await photo("goal"+str(laps))

func run()->void:
	await begin("alola","ultra_sun")
	enter("alola_11",{"a_version":"ultra_sun","a_started":true,"a_starter":722})
	await walk_to_start()
	var badges=game._flags().duplicate(true)
	if await ready_up():
		await leg(33,29)
		await leg(28,29)
		await leg(28,27)
		if world.has_meta(Lap.RUN) or game._flags().has(Lap.BEST):issue("shortcut")
	if await ready_up():
		world.bike=true
		await leg(33,29)
		world.bike=false
		if world.has_meta(Lap.RUN):issue("cycling")
	if await ready_up():
		await leg(33,29)
		await leg(29,29)
		await leg(30,29)
		await leg(29,29)
		if not world.has_meta(Lap.RUN) or world.get_meta(Lap.RUN).index!=1:issue("repeat line")
		enter("alola_malie",{})
		if world.has_meta(Lap.RUN) or game._flags().has(Lap.BEST):issue("travel")
		enter("alola_11",{})
	await loop(false)
	var mark:=int(game._flags().get(Lap.BEST,0))
	await loop(true)
	var best:=int(game._flags().get(Lap.BEST,0))
	if best<1 or best>=mark or laps!=2:issue("best "+str([mark,best]))
	var saved:Dictionary=Save.load_game()
	if int(saved.get("flags",{}).get(Lap.BEST,0))!=best:issue("lost record")
	if game._flags().has("ks_cycle_best"):issue("shared record")
	for k in badges:
		if game._flags().get(k)!=badges[k]:issue("changed "+str(k))
	print("ISLAND LAP ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," legs=",legs,
		" laps=",laps," issues=",problems.size())
	await done()

func walk_to_start()->void:
	if not walk(Vector2i(33,30)):return
	await photo("start")
