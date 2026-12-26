extends "res://tools/field_visit.gd"
## Approach both ends of every bench from the map's real spawn. Check the
## touch action, the facing, the save coordinate and the first return step.
var tested:=0
var reloaded:=0
var moved:=0
var examples:={}

func try_it(row:Array)->void:
	var bench:=Vector2i(row[0],row[1])
	var direction:=Vector2i(row[2],row[3])
	var spot:=bench+direction
	if not stand(spot.x,spot.y,DIR[-direction]):return
	if not world.is_blocked(bench) or not world.warp_at(spot).is_empty():issue("obstruction "+str(row));return
	game._on_action()
	if world.seat.offset!=-direction or game.panel_open:
		issue("cannot sit "+str([row,world.last_event,game._last_dialog_lines(),world.player_pos,world.walking,world.facing,world.spin_vector,world.surfing,world.bike,game.panel_open,world.seat.offset,game._dialogs.size(),world.object_at(spot)]))
		game._close_all_dialogs()
		return
	if world.walking or world.player_pos!=spot or world._player_shadow.visible:issue("wrong pose")
	var sprite:Sprite2D=world._player_sprite
	if (sprite.position-Vector2(bench*16+Vector2i(8,0))).length()>4.0:issue("off seat "+str(row))
	var tag:String=current.get_slice("_",0)+"_"+DIR[direction]
	if world.map_data.hoenn_art.get("indoor_light",false):tag+="_sofa"
	if not examples.has(tag):
		examples[tag]=true
		await photo(tag)
		if not game._persist():issue("save refused")
		var saved:Dictionary=Save.load_game()
		if saved.get("map","")!=current or vec(saved.get("pos",[-1,-1]))!=spot:issue("changed save position")
		world.warp_to(vec(saved.pos))
		reloaded+=1
	elif tested%4==0:game._on_back()
	elif tested%4==1:game._on_action()
	elif tested%4==2:
		game._btn_b.button_down.emit()
		game._btn_b.button_up.emit()
	else:
		var open:=DIR.keys().filter(func(v):return travel.has(spot+v))
		if open.is_empty():issue("no way off seat");return
		if not world.step(open.front()):issue("stuck "+str(row))
		world.tick_walk(1.)
		if world.player_pos!=spot+open.front():issue("extra step "+str(row))
		else:moved+=1
	if world.seat.offset!=Vector2i.ZERO or sprite.material!=null or not world._player_shadow.visible:issue("pose not cleared")
	tested+=1

func run()->void:
	await begin("galar")
	var seen:=0
	for region in ["galar","armor","crown","alola","aether","ultra","dream","distortion","sinnoh","unova","kalos"]:
		for mid in db.load_region(region).map_ids:
			var m:Dictionary=db.load_map(region,mid)
			if not m.has("walkways") or not m.hoenn_art.has("seats"):continue
			enter(mid,{"a_started":true,"a_version":"ultra_sun","a_starter":722})
			seen+=1
			for row in m.hoenn_art.seats:await try_it(row)
	if tested<442 or reloaded<12 or moved<95:issue("coverage")
	print("SEATS ","PASS" if problems.is_empty() else "FAIL"," maps=",seen," seats=",tested," steps=",steps,
		" saves=",reloaded," walking=",moved," screenshots=",shots," errors=",problems.size())
	await done()
