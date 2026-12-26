extends "res://tools/test_unova_soundings.gd"
## Restore every former surfing save inside a fixed hull or stilt.
## The nearest water must be reachable inside the very same basin.
var recovered:=0
var edges:=0
var laps:=0
var longest:=0

func nearest(q:Vector2i,footprint:Dictionary)->int:
	var queue:=[q]
	var cost:={q:0}
	for here in queue:
		for d in DIR:
			var next:Vector2i=here+d
			if cost.has(next):continue
			if footprint.has(next):
				cost[next]=int(cost[here])+1
				queue.append(next)
			elif world.is_water(next) and world._npc_at(next).is_empty() and world.warp_at(next).is_empty():
				return int(cost[here])+1
	return -1

func survey_harbour(key:String,expected:int,perimeter:int)->void:
	var start_edges:=edges
	if not issues.is_empty():return
	current="unova_"+key
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	var cells:Array=world.map_data.get("unova_moorings",[])
	if cells.size()!=expected:report("missing footprint "+key);return
	var footprint:={}
	for r in cells:footprint[vec(r)]=true
	for row in cells:
		if not issues.is_empty():return
		var at:=vec(row)
		if world.is_water(at) or not world.blocked_by_terrain(at):
			report("invalid hull "+str(at));return
		var frame:Dictionary=game.save_data.duplicate(true)
		frame.region="unova"
		frame.map=current
		frame.pos=[at.x,at.y]
		frame.surfing=true
		frame.diving=false
		frame.street_plan_revision=1
		if not Save.save(frame):report("fixture write");return
		game._restore_from_save()
		game._close_all_dialogs()
		var landed:Vector2i=world.player_pos
		var delta:=landed-at
		var length:=absi(delta.x)+absi(delta.y)
		if world.map_data.id!=current or not world.surfing or world.diving or world.is_blocked(landed):
			report("invalid restore "+str(at)+" -> "+str(landed));return
		if length!=nearest(at,footprint) or length>3:
			report("crossed barrier "+str(at)+" -> "+str(landed));return
		longest=maxi(length,longest)
		recovered+=1
		resume()
		# Do not just sample collision from the recorded coordinates.
		# Approach from every open side while still riding the surf mount.
		for d in DIR:
			var q:Vector2i=at+d
			if not world.is_water(q):continue
			world.warp_to(q)
			world.surfing=true
			if world.can_step(-d) or world.step(-d):
				report("passed hull from "+str(q));return
			edges+=1

	if edges-start_edges!=perimeter:report("changed water perimeter "+key+" "+str(edges-start_edges))

func channel(key:String,ring:Array)->void:
	if not issues.is_empty():return
	current="unova_"+key
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	world.warp_to(vec(ring[0]))
	world.surfing=true
	world.finish_walk()
	var sea_only:=PackedByteArray()
	sea_only.resize(ceili(world.tile_size.x*world.tile_size.y/8.))
	for dest in ring.slice(1):
		if not go(vec(dest),sea_only,true):return
		if not world.surfing or world.diving:report("unseated "+str(dest))
	laps+=1

func run()->void:
	db=root.get_node("Data")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57])]
	era="b2"
	db.set_unova_era(era)
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_memory":false,"u2_started":true,
		"u2_champion":true,"u2_badge_8":true,"u2_shadow":true,"u2_hm_3":true},true)
	world=game.world
	world.taken=game._flags()
	survey_harbour("pwt",63,36)
	survey_harbour("humilau",40,52)
	channel("pwt",[[17,34],[19,31],[33,31],[33,38],[18,38],[17,34]])
	channel("humilau",[[0,5],[0,0],[31,0],[24,3],[4,0],[0,5]])
	channel("driftveil",[[61,42],[53,44],[43,44],[43,41],[62,42]])
	# Traverse the full single-lane bank, including the bends that
	# used to look like the foot of a cliff. Reload while on the water.
	channel("pwt",[[0,13],[0,29],[10,31],[0,30],[0,23]])
	resume()
	channel("film",[[57,22],[57,10],[57,22],[57,15]])
	resume()
	channel("4",[[6,100],[6,104],[10,104],[10,107],[10,114],[14,115],[15,117],[7,104]])
	resume()
	channel("b2_zone_240",[[21,47],[21,46],[30,46],[38,52],[44,52],[45,51],[48,51]])
	resume()
	Save.clear_test_slot()
	if recovered!=103 or restores!=107 or edges!=88 or laps!=7:report("partial harbour circuit")
	print("UNOVA BERTHS ","PASS" if issues.is_empty() else "FAIL"," old saves=",recovered,
		" farthest=",longest," checked edges=",edges," reloads=",restores," laps=",laps," strokes=",steps)
	quit(0 if issues.is_empty() else 1)
