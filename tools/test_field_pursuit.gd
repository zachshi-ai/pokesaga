extends "res://tools/field_visit.gd"
## Walk from the actual last battle square when the actors change.
## Advance only the completed event flags, not the player's position.
const CITY="galar_wyndon"
const TARGETS:=[Vector2i(15,17),Vector2i(24,12),Vector2i(10,14)]
var notes:=0
var sightings:=0
var guests:=0

func read_at(point:Vector2i,want:String)->void:
	if not walk(point+Vector2i.DOWN):return
	game._on_action()
	var lines:=str(game._last_dialog_lines())
	if not lines.contains(want):issue("wrong message "+str([point,want,lines]))
	else:notes+=1
	game._close_all_dialogs()

func trace()->void:
	var f:Dictionary=game._flags()
	for book in [load("res://core/galar_campaign.gd").data(),load("res://core/galar_later.gd").data()]:
		for row in book.events:
			if row.get("version","sword")!="sword":continue
			if row.id=="g_staff_1":break
			for req in row.require:f[req]=true
			f[row.id]=true
	enter(CITY,f.duplicate())
	const CABIN:=Vector2i(9,14)
	const TOWER:=Vector2i(14,5)
	await read_at(CABIN,"过桥右转")
	for i in TARGETS.size():
		var who:="g_staff_"+str(i+1)
		var here:Vector2i=TARGETS[i]
		var cast:Array=world.npcs.filter(func(n):return n.get("role","").begins_with("g_staff_"))
		if cast.size()!=3:issue("cast "+str(cast));return
		for n in cast:
			if n.role==who:
				if vec(n.at)!=here:issue("wrong location")
				else:sightings+=1
			elif n.role.begins_with(who+"_guest_"):guests+=1
			else:issue("old actor "+str(n))
		if not walk(here+Vector2i.DOWN):return
		world.step_interact()
		if world.last_npc.get("role","")!=who:issue("wrong target "+str(world.last_npc));return
		await photo("street"+str(i+1))
		if i==2:await read_at(CABIN,"话筒")
		f[who]=true
		world.refresh_story_actors(f)
		if world.is_blocked(world.player_pos):issue("trapped after battle")
	if world.npcs.any(func(n):return n.get("role","").begins_with("g_staff_")):issue("staff not gone")
	await read_at(CABIN,"洛兹大厦")
	await read_at(TOWER,"洛兹大厦入口")
	f.g_champion=true
	enter(CITY,{"g_champion":true})
	await read_at(TOWER,"对战塔入口")
	await read_at(CABIN,"直达对战塔")

func run()->void:
	await begin("galar")
	await trace()
	if sightings!=3 or guests!=6 or notes!=6:issue("coverage")
	print("PURSUIT ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," found=",sightings,
		" companions=",guests," messages=",notes," errors=",problems.size())
	await done()
