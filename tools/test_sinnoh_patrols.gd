extends "res://tools/test_sinnoh_shores.gd"
## Registered joggers and night patrols have a challenge and a casual
## appearance at one stand. Verify both in place and on fresh arrival.
const Field=preload("res://core/sinnoh_field.gd")
var hour:=0
var shifts:=0
var chats:=0
var patrols:=0

func inspect_shift()->void:
	var expected:={}
	for row in world.map_data.npcs:
		if row.has("road_duty"):expected[vec(row.at)]=row.road_duty
	var visited:={}
	for row in world.npcs:
		if not row.has("road_duty"):continue
		var at:=vec(row.at)
		if at in visited or not expected.has(at):
			report("two faces at "+str(at))
			continue
		visited[at]=true
		var morning:=hour>=4 and hour<10
		var night:=hour>=20 or hour<4
		var fight:bool=morning if expected[at]=="JOGGER" else night
		var reachable:=false
		for d in DIR:
			if world.is_blocked(at-d):continue
			world.player_pos=at-d
			world.facing=DIR[d]
			world.step_interact()
			if world.last_npc==row and world.last_event.begins_with("talk:"):
				reachable=true
				break
		if not reachable:report("no way to speak at "+str(at))
		if row.has("battle")!=fight or row.has("platinum_trainer")!=fight:report("shift "+str([hour,row.local_id]))
		if fight:patrols+=1
		else:
			chats+=1
			if row.get("lines",[]).is_empty():report("silent pedestrian "+row.local_id)
	if visited.size()!=expected.size():report("missing patrol")
	shifts+=1

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	Field.watch=func():return hour
	for mid in ["209","210","212","route_212_south","215","222"]:
		hour=3
		var m:Dictionary=db.load_map("sinnoh","sinnoh_"+mid)
		begin(mid,vec(m.spawn))
		inspect_shift()
		for h in [4,9,10,19,20,0]:
			hour=h
			Field.refresh_shift(game)
			inspect_shift()
	Field.watch=Callable()
	begin("206",Vector2i(16,1))
	for deck in [true,false,true,false]:
		world.arrive({"at":[16,1] if deck else [13,113],"cycling_deck":deck,"platinum_native":true})
		world.finish_walk()
		if world._npc_at(Vector2i(14,2)).is_empty()==deck:report("bridge sign on wrong level")
		if world._npc_at(Vector2i(11,35)).is_empty()==deck:report("cyclist on wrong level")
		if world.object_at(Vector2i(22,72)).is_empty()!=deck:report("honey tree on wrong level")
		if world.object_at(Vector2i(22,114)).is_empty()!=deck:report("tree on wrong level")
		if world.object_at(Vector2i(25,71)).is_empty()!=deck:report("pickup on wrong level")
	if shifts!=42 or patrols+chats!=77:report("incomplete survey")
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	print("SINNOH PATROLS ","PASS" if issues.is_empty() else "FAIL"," shifts=",shifts," battles=",patrols," chats=",chats," issues=",issues.size())
	quit(int(not issues.is_empty()))
