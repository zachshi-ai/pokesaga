extends "res://tools/galar_course_walk.gd"
## Walk marked streets with every possible story position reserved. Then exercise
## A at each actual resident, notice and pickup. No saved player data is read.
var problems := PackedStringArray()
var approaches := 0
var visited_residents := 0
var signs := 0
var items := 0
var afloat := 0
var printed := 0
var stairs := 0
var columns := 0
var passage: Dictionary = {}

func issue(what: String) -> void:
	problems.append(current+" "+what)
	if problems.size() <= 24: print(problems[-1])

func emitted(row: Dictionary) -> void:
	passage=row

func flood(roads: PackedByteArray, reserve: Dictionary, origin:=Vector2i(-1,-1)) -> Dictionary:
	var start:=vec(world.map_data.spawn) if origin.x<0 else origin
	var previous:={start:null}
	var q: Array[Vector2i]=[start]
	var index:=0
	while index<q.size():
		var here:=q[index]
		index+=1
		for direction in DIR:
			var cell: Vector2i=here+direction
			if previous.has(cell) or reserve.has(cell) or not world.warp_at(cell).is_empty():continue
			if not world.can_enter(cell,direction):continue
			if not roads.is_empty():
				var n: int=cell.y*world.tile_size.x+cell.x
				if not roads[n>>3] & (1 << (n & 7)):continue
			previous[cell]=here
			q.append(cell)
	return previous

func replay(previous: Dictionary, goal: Vector2i) -> bool:
	if not previous.has(goal):
		issue("no approach "+str(goal))
		return false
	var start:=vec(world.map_data.spawn)
	var here:=goal
	var directions: Array[Vector2i]=[]
	while here!=start:
		var from_cell: Vector2i=previous[here]
		directions.push_front(here-from_cell)
		here=from_cell
	world.finish_walk()
	world.warp_to(start)
	world.surfing=false
	passage={}
	for direction in directions:
		if not world.step(direction):
			issue("obstruction "+str(world.player_pos)+" "+str(direction))
			return false
		steps+=1
		if world.is_water(world.player_pos):afloat+=1
		world.tick_walk(1.0)
		if not passage.is_empty():
			issue("early exit "+str(world.player_pos))
			return false
	return world.player_pos==goal

func interact(previous: Dictionary, row: Dictionary, person: bool) -> void:
	var at:=vec(row.at)
	for direction in DIR:
		var stand: Vector2i=at-direction
		if not previous.has(stand) or world.is_water(stand):continue
		if not replay(previous,stand):return
		world.facing=DIR[direction]
		world.last_npc={}
		world.last_obj={}
		world.step_interact()
		if person:
			if world.last_npc.get("at",[])!=row.at:
				issue("no resident at "+str(at))
			else:visited_residents+=1
		elif world.last_obj.get("at",[])!=row.at:
			issue("no interaction at "+str(at))
		elif row.get("wayside",false):
			world.mark_taken(world.last_obj)
			if not world.object_at(at).is_empty():issue("repeat pickup "+str(at))
			items+=1
		elif row.get("kind","")=="sign":
			if world.last_obj.get("text","").is_empty() and not row.has("alola_club") and not row.has("alola_pelago"):issue("blank sign "+str(at))
			signs+=1
		return
	issue("no dry interaction "+str(at))

func swim_to(wanted: Vector2i) -> bool:
	var dir := Vector2i(signi(wanted.x-world.player_pos.x),0)
	if wanted.y!=world.player_pos.y or dir==Vector2i.ZERO:
		issue("unexpected reef alignment")
		return false
	world.facing=DIR[dir]
	while world.player_pos!=wanted:
		var next: Vector2i=world.player_pos+dir
		if world.is_water(next) and not world.surfing:
			world.toggle_surf()
		elif not world.step(dir):
			issue("tidal channel blocked at "+str(next))
			return false
		steps+=1
		if world.is_water(next):afloat+=1
		world.tick_walk(1.0)
		if world.player_pos!=next:
			issue("surf step "+str(next))
			return false
	return true

func reef_trip(walking: Dictionary, rock: Dictionary) -> void:
	var shore:=vec(rock.surf_from)
	var at:=vec(rock.at)
	var prize: Dictionary=world.map_data.objects.filter(func(o):return o.get("behind_reef","")==rock.flag).front()
	var dry:=vec(prize.at)+Vector2i.RIGHT
	if walking.has(dry):issue("dry reef bypass")
	if not replay(walking,shore) or not swim_to(at+Vector2i.RIGHT):return
	if not world.surfing or world.can_enter(at,Vector2i.LEFT):
		issue("missing reef")
		return
	world.step_interact()
	if not world.last_obj.get("alola_reef",false):
		issue("reef not interactive")
		return
	world.mark_taken(world.last_obj)
	if not swim_to(dry):return
	world.step_interact()
	if world.surfing or world.last_obj.get("flag","")!=prize.flag:
		issue("sealed cove prize")
		return
	world.mark_taken(world.last_obj)
	items+=1
	if not swim_to(shore) or world.surfing:issue("no return to dry beach")

func climb(flight:Array,prior:Dictionary,avoid:Dictionary)->void:
	var a:=vec(flight)
	var b:=Vector2i(flight[2],flight[3])
	var d:=Vector2i.RIGHT if int(flight[4]) else Vector2i.DOWN
	var cross:=Vector2i(d.y,d.x)
	var extent:=b-a
	stairs+=1
	for col in range(extent.x*cross.x+extent.y*cross.y+1):
		var toe:=a+cross*col-d
		if not replay(prior,toe):continue
		for signum in [1,-1]:
			for i in range(extent.x*d.x+extent.y*d.y+2):
				var to:Vector2i=world.player_pos+d*signum
				if avoid.has(to) or not world.step(d*signum):
					issue("blocked stair "+str(to))
					return
				world.tick_walk(1.)
				steps+=1
				if not passage.is_empty() or world.player_pos!=to or world.is_water(to):
					issue("stair diverted "+str(to))
					return
		if world.player_pos!=toe:issue("missed stair foot")
		columns+=1

func ride_leg(goal:Vector2i)->bool:
	var start:Vector2i=world.player_pos
	var via:={start:null}
	var queue:Array[Vector2i]=[start]
	var cursor:=0
	var riding:bool=world.surfing
	while cursor<queue.size() and not via.has(goal):
		var at:=queue[cursor]
		cursor+=1
		for d in DIR:
			var cell:Vector2i=at+d
			if via.has(cell) or not world.warp_at(cell).is_empty():continue
			world.surfing=world.is_water(cell)
			if not world.can_enter(cell,d):continue
			via[cell]=at
			queue.append(cell)
	world.surfing=riding
	if not via.has(goal):issue("no ride to "+str(goal));return false
	var next:=goal
	var legs:Array[Vector2i]=[]
	while next!=start:
		legs.push_front(next)
		next=via[next]
	for cell in legs:
		var d:Vector2i=cell-world.player_pos
		if world.is_water(cell) and not world.surfing:
			world.facing=DIR[d]
			world.toggle_surf()
		elif not world.step(d):issue("ride blocked "+str(cell));return false
		steps+=1
		if world.is_water(cell):afloat+=1
		world.tick_walk(1.)
		if world.player_pos!=cell or not passage.is_empty():issue("ride diverted");return false
	return true

func tide_cave(walking:Dictionary)->void:
	# The three rewards are on separate banks. Test all of them by moving
	# from one bank to the next, finishing back at the cave entrance.
	if not replay(walking,vec(world.map_data.spawn)):return
	for q in [Vector2i(16,13),Vector2i(16,8),Vector2i(16,3),Vector2i(28,14),Vector2i(28,20)]:
		if walking.has(q):issue("dry bypass to "+str(q));return
		if not ride_leg(q):return
		world.facing="down" if q.x==28 and q.y==14 else "up"
		world.last_obj={}
		world.step_interact()
		var o:Dictionary=world.last_obj
		if q==Vector2i(16,8):
			if o.get("kind")!="boulder" or not world.push_object(world.object_ref(q+Vector2i.UP),Vector2i.UP) or not world.hole_filled(Vector2i(16,6)):
				issue("unfilled hole");return
		elif q==Vector2i(28,14):
			if not world.surfing or not o.get("alola_reef",false) or world.can_enter(q+Vector2i.DOWN,Vector2i.DOWN):
				issue("unsealed channel");return
			world.mark_taken(o)
		else:
			if o.get("kind")!="item" or vec(o.at)!=q:issue("missing treasure "+str(q));return
			world.mark_taken(o)
			items+=1
	if ride_leg(vec(world.map_data.spawn)) and world.surfing:issue("still surfing")

func check_map(m: Dictionary) -> void:
	current=str(m.id)
	world.taken={}
	world.bike=false
	world.load_map(m)
	world.finish_walk()
	var wet: bool=m.get("galar_water_approach",false) or m.id=="galar_circhester_bay"
	var bounds:=Vector2i(int(m.size[0]),int(m.size[1]))
	var length:=ceili((bounds.x*bounds.y)/8.0)
	var roads:=Marshalls.base64_to_raw(m.walkways).decompress(length,FileAccess.COMPRESSION_DEFLATE)
	if roads.size()!=length:
		issue("missing lane grid")
		return
	var avoid:={}
	for a in m.street_actors:avoid[vec(a)]=true
	var spawn:=vec(m.spawn)
	if world.is_blocked(spawn) or not world.warp_at(spawn).is_empty():issue("spawn")
	if wet:
		var dry:=flood(PackedByteArray(),avoid)
		if m.has("street_shores") and not m.street_shores.is_empty():
			var home: Vector2i=world.restored_field_position(spawn,true)
			if world.is_blocked(home) or world.is_water(home) or dry.has(home):
				issue("old save stranded "+str(home))
		for w in m.warps:
			if dry.has(vec(w.at)+Vector2i.DOWN) and vec(w.at).y==0 and m.id!="galar_circhester_bay":
				issue("dry shortcut "+str(w.at))
		world.bike=true
		if flood(PackedByteArray(),avoid).size()!=dry.size():issue("unearned upgrade")
		world.taken.g_water_bike=true
		world.bike=false
		if flood(PackedByteArray(),avoid).size()!=dry.size():issue("unmounted crossing")
		world.bike=true
		var wet_start:=afloat
		var both:=flood(PackedByteArray(),avoid)
		for r in m.warps:
			var landing:=vec(r.at)
			for direction in DIR:
				if both.has(landing-direction):
					if replay(both,landing-direction):break
		if afloat==wet_start:issue("water never crossed")
	if m.has("stairways"):
		var allowed:=flood(PackedByteArray(),avoid)
		for flight in m.stairways:climb(flight,allowed,avoid)
	var network:=flood(PackedByteArray() if wet else roads,avoid)
	for row in m.warps:
		var at:=vec(row.at)
		if current=="galar_gym_4_mission" and row.to.map=="galar_gym_4_pitch":
			if network.has(at+Vector2i.DOWN):issue("walked around the track")
			if not replay(network,spawn) or not await ride_cups(m) or not walk(at):
				issue("spin course failed")
			elif passage!=row.to:issue("wrong track exit")
			else:approaches+=1
			continue
		var door: bool=row.get("trigger","")=="door"
		var completed:=false
		for direction in DIR:
			if door and direction!=Vector2i.UP:continue
			var stand: Vector2i=at-direction
			if not network.has(stand):continue
			if not replay(network,stand):break
			world.running=approaches%2==0
			if not world.step(direction):break
			steps+=1
			world.tick_walk(1.0)
			var trigger: String=row.get("trigger","")
			if passage.is_empty() and trigger in world.WARP_DIR:
				if not world.step(world.WARP_DIR[trigger]):break
				steps+=1
				world.tick_walk(1.0)
			if passage.get("map","")==row.to.map and passage.get("at",[])==row.to.at:
				completed=true
				approaches+=1
			break
		if not completed:issue("street to "+str(row.to.map)+" "+str(at))
	world.surfing=false
	var walking:=flood(PackedByteArray(),avoid)
	for npc in m.npcs:interact(walking,npc,true)
	if current=="alola_sandy_cave":tide_cave(walking)
	for obj in m.objects:
		if current=="alola_sandy_cave" and obj.kind in ["item","boulder","rock"]:continue
		if obj.has("surf_from"):reef_trip(walking,obj)
		elif not obj.has("behind_reef"):interact(walking,obj,false)
	var sockets:={}
	for slot in m.get("alola_swims",{}):
		var target:=vec(m.alola_anchors[slot])
		var launch:=vec(m.alola_swims[slot])
		var d:Vector2i=(target-launch).sign()
		sockets[target]=true
		if not replay(walking,launch):continue
		if world.can_enter(launch+d,d):issue("dry lake shortcut")
		if not ride_leg(target-d) or not world.surfing:issue("submerged actor")
		if not ride_leg(launch) or world.surfing:issue("cannot disembark")
	if current=="galar_gym_4_mission":
		for ride in m.galar_facility.cups:
			walking.merge(flood(roads,avoid,vec(ride.landing)))
	for a in m.street_actors:
		var pos:=vec(a)
		if sockets.has(pos):continue
		if not DIR.keys().any(func(d):return walking.has(pos+d) and not world.is_water(pos+d)):
			issue("no dry conversation "+str(pos))
	printed+=1

func run() -> void:
	db=root.get_node("Data")
	world=Walker.new()
	root.add_child(world)
	gym=GymVisit.new()
	root.add_child(gym)
	gym.world=world
	world.warp_ready.connect(emitted)
	for region in ["galar","armor","crown","alola","aether","ultra","dream","distortion","sinnoh","unova","kalos"]:
		for id in db.load_region(region).map_ids:
			var m: Dictionary=db.load_map(region,id)
			if m.has("walkways"):await check_map(m)
	if printed<457 or visited_residents<611 or stairs<227 or columns<722 or approaches<2043 or items<86 or signs<1071:
		issue("missing street data")
	print("STREETS ", "PASS" if problems.is_empty() else "FAIL",
		" maps=",printed," exits=",approaches," residents=",visited_residents,
		" stairs=",stairs," columns=",columns," signs=",signs," pickups=",items," steps=",steps," water=",afloat," issues=",problems.size())
	quit(0 if problems.is_empty() else 1)
