extends "res://tools/test_world_walks.gd"
## Walk the actual marked passages with normal collision and live actors.
## The pavement grid constrains pathfinding, never the field controller.
var issues:=PackedStringArray()
var sections:=0
var segments:=0
var approaches:=0
var afloat:=0
var ferries:=0
var emitted:={}
var era:=""

func report(reason:String)->void:
	issues.append(era+"/"+current+" "+reason)
	if issues.size()<=32:print(issues[-1])

func marked(tile:Vector2i, grid:PackedByteArray)->bool:
	if not Rect2i(Vector2i.ZERO,world.tile_size).has_point(tile):return false
	var i:int=tile.y*world.tile_size.x+tile.x
	return (grid[i>>3]&(1<<(i&7)))!=0

func press_step(direction:Vector2i)->bool:
	return world.step(direction)

func go(goal:Vector2i, grid:PackedByteArray, sailing:=false)->bool:
	var icy:bool=world.map_data.has("unova_cold_floor") or world.map_data.has("frozen_floor")
	var afloat_at_start:bool=world.surfing
	var start:Vector2i=world.player_pos
	var layered:bool=not world.overpass.is_empty()
	var level:int=world.last_elevation
	var origin:=Vector3i(start.x,start.y,level if layered else 0)
	var last:=origin
	var previous:={origin:null}
	var queue:Array[Vector3i]=[origin]
	var index:=0
	while index<queue.size():
		last=queue[index]
		var p:=Vector2i(last.x,last.y)
		if p==goal:break
		index+=1
		world.player_pos=p
		if layered:world.last_elevation=last.z
		for direction in DIR:
			var q:Vector2i=p+direction
			var height:int=world.elevation_at(q) if layered else 0
			var state:=Vector3i(q.x,q.y,last.z if height==15 else height)
			if not world._warp_from(p,direction).is_empty():continue
			if previous.has(state) and not icy:continue
			if not marked(q,grid) and not (sailing and world.is_water(q)):continue
			var target:Dictionary=world.warp_at(q)
			if not target.is_empty() and target.get("trigger","step") not in world.WARP_DIR:continue
			if sailing:
				if world.is_waterfall(q):continue
				world.surfing=world.is_water(p) or world.is_water(q)
			elif world.is_water(q):continue
			if not world.can_step(direction) or world.hop_wanted(direction):continue
			if icy:
				while world.is_ice(q) and world.can_enter(q+direction,direction):q+=direction
				state=Vector3i(q.x,q.y,0)
				if previous.has(state) or not (marked(q,grid) or (sailing and world.is_water(q))):continue
			previous[state]=last
			queue.append(state)
	world.player_pos=start
	world.surfing=afloat_at_start
	world.last_elevation=level
	if Vector2i(last.x,last.y)!=goal:
		var border:={}
		for tile in queue:
			for direction in DIR:
				var other:Vector2i=Vector2i(tile.x,tile.y)+direction
				if previous.has(Vector3i(other.x,other.y,0)) or not marked(other,grid):continue
				var person:Dictionary=world._npc_at(other)
				border[other]=person.get("local_id",person.get("name",world.object_at(other).get("kind","blocked")))
		print("blocked on route ",str(border).left(410))
		var actor:Dictionary=world._npc_at(goal)
		report("%s -> %s unreachable (%d visited) %s"%[start,goal,queue.size(),actor.get("local_id",actor.get("name",""))])
		return false
	var walk_dirs:Array[Vector2i]=[]
	while last!=origin:
		var parent:Vector3i=previous[last]
		var delta:=Vector2i(last.x-parent.x,last.y-parent.y)
		for i in absi(delta.x)+absi(delta.y):walk_dirs.push_front(delta.sign())
		last=parent
	emitted={}
	for direction in walk_dirs:
		var next:Vector2i=world.player_pos+direction
		if sailing and world.is_water(next) and not world.surfing:
			if world.can_step(direction):report("walk onto the water "+str(next))
			world.facing=DIR[direction]
			world.toggle_surf()
		elif not press_step(direction):
			report("cannot step at "+str(world.player_pos))
			return false
		steps+=1
		world.tick_walk(1.0)
		if world.cam != null:
			var center:=Vector2i(world.player_pos)*16+Vector2i(8,8)
			if center.x < world.cam.limit_left or center.y < world.cam.limit_top or center.x >= world.cam.limit_right or center.y >= world.cam.limit_bottom:
				report("walk outside camera at "+str(world.player_pos))
				return false
		if world.player_pos!=next or not emitted.is_empty() or (not sailing and world.is_water(world.player_pos)):
			report("unexpected trigger "+str(next))
			return false
		if sailing:
			if world.is_water(next):afloat+=1
			if world.surfing!=world.is_water(next):report("surf state "+str(next))
	approaches+=1
	return true

func clear_gate(stand:Vector2i,dir:Vector2i,kind:String,grid:PackedByteArray)->bool:
	if not go(stand,grid):return false
	if world.can_step(dir):
		report("premature access before "+kind)
		return false
	world.facing=DIR[dir]
	world.last_obj={}
	world.step_interact()
	if world.last_obj.get("kind","")!=kind:
		report("missing "+kind+" at "+str(stand+dir))
		return false
	world.mark_taken(world.last_obj)
	if not world.can_step(dir):
		report("closed after "+kind)
		return false
	return true

func examine(m:Dictionary)->void:
	current=m.id
	world.bike=false
	world.taken={"u2_started":era=="b2"}
	if m.get("platinum_flower","")=="open":world.taken.s_flower_path=true
	if current=="sinnoh_210":world.taken.s_started=true
	# Walk the fully assembled bridges. Puzzle tests verify every partial state.
	if current=="kalos_gym_shalour":world.taken.k_badge_3=true
	if current=="kalos_gym_snowbelle":world.taken.k_badge_8=true
	world.load_map(m)
	world.finish_walk()
	sections+=1
	var length:=ceili((world.tile_size.x*world.tile_size.y)/8.0)
	var grid:=Marshalls.base64_to_raw(m.footpaths).decompress(length,FileAccess.COMPRESSION_DEFLATE)
	if grid.size()!=length or (m.pedestrian_routes.is_empty() and not m.has("sea_routes")):
		report("missing path data")
		return
	for pair in m.get("kalos_sockets",[]):
		var stone:=vec(pair[0])
		var pit:=vec(pair[1])
		var dir:=pit-stone
		world.warp_to(stone-dir)
		world.finish_walk()
		if world.is_blocked(stone-dir) or world.can_step(dir) or world.can_enter(pit,dir,true):report("socket before push")
		world.facing=DIR[dir]
		world.step_interact()
		if world.last_obj.get("kind","")!="boulder" or not world.push_object(world.object_ref(stone),dir):report("rock not pushed")
		if not world.can_step(dir) or not world.hole_filled(pit) or not world.can_enter(pit,dir,true):report("socket still shut")
	for gate in m.get("objects",[]):
		if not gate.has("street_gate") or gate.kind=="boulder":continue
		world.warp_to(vec(gate.get("street_from",m.spawn)))
		world.finish_walk()
		var stand:=vec(gate.street_gate)
		clear_gate(stand,vec(gate.at)-stand,gate.kind,grid)
	for line in m.pedestrian_routes:
		var origin:=vec(line.front())
		if m.has("platinum_cycling"):
			var deck:=origin.y==1
			var gate:String="north" if deck else "south"
			var gatehouse:Dictionary=db.load_map("sinnoh","sinnoh_route_206_cycling_road_"+gate+"_gate")
			var incoming:Array=gatehouse.warps.filter(func(w):return w.to.map==m.id and w.to.get("cycling_deck",false)==deck)
			world.arrive(incoming[0].to)
			world.finish_walk()
			world.bike=deck
			if world.emerald_collision!=m.platinum_cycling["deck" if deck else "ground"]:report("wrong cycle layer")
			if world.can_enter(Vector2i(11,35),Vector2i.UP) and deck:report("cyclist missing on deck")
		if not marked(origin,grid) or world.is_blocked(origin):
			report("bad street origin "+str(origin))
			continue
		segments+=1
		world.warp_to(origin)
		world.finish_walk()
		for coord in line.slice(1):
			if m.has("unova_panels"):
				var board:Dictionary=m.unova_panels
				if int(coord[1])==int(board.gate[1]) and int(coord[0])==int(board.gate[0])+1:
					if not go(vec(coord)+Vector2i.DOWN,grid):break
					if world.can_step(Vector2i.UP):report("unopened panels")
					world.taken[board.key]=(1<<board.sensors.size())-1
			if current=="unova_bw_gym_striaton":
				var gate:Vector2i=vec(coord)
				var expected:= [34,24,14].find(gate.y)
				if expected>=0:
					if not go(gate+Vector2i.DOWN,grid):break
					if world.can_step(Vector2i.UP):report("unopened curtain")
					world.taken.u1_curtains=expected+1
			if current=="sinnoh_floaroma" and vec(coord)==Vector2i(2,33):
				for x in [2,3]:
					if not go(Vector2i(x,34),grid):break
					if world.can_step(Vector2i.UP):report("entered northern meadow before the guard left")
				world.taken.s_wind_guard=true
				world.refresh_story_actors(world.taken)
			if current in ["sinnoh_jubilife_city_pokecenter_1f","sinnoh_sandgem_town_pokecenter_1f"] and vec(coord)==Vector2i(13,10):
				if not go(Vector2i(12,10),grid):break
				world.facing="right"
				world.last_npc={}
				world.step_interact()
				if world.last_npc.get("source_script")!="CommonScript_BlockPokecenterBasement" or world.can_step(Vector2i.RIGHT):
					report("basement guard missing before Coal Badge")
				world.taken.s_badge_1=true
				world.refresh_story_actors(world.taken)
			if current=="sinnoh_230" and vec(coord)==Vector2i(10,14):
				for stage in [false,true]:
					world.taken.s_national_dex=stage
					world.refresh_story_actors(world.taken)
					for y in [14,15]:
						if not go(Vector2i(9,y),grid):break
						if world.can_step(Vector2i.RIGHT):report("open sea before tag battle")
				world.taken.s_fight_area_tag=true
				world.refresh_story_actors(world.taken)
			if current=="sinnoh_route_212_gate_to_hearthome_city" and vec(coord)==Vector2i(5,12):
				if not go(Vector2i(5,11),grid):break
				if world.can_step(Vector2i.DOWN):report("crossed through TV crew")
				world.taken.s_rival_pastoria=true
				world.refresh_story_actors(world.taken)
				if not world._npc_at(Vector2i(4,12)).is_empty():report("cameraman stayed behind")
			if current=="sinnoh_218" and vec(coord)==Vector2i(15,10):
				if not go(Vector2i(7,19),grid):break
				if world.can_step(Vector2i.RIGHT):report("canal gate before Surf")
				world.taken.s_surf=true
				world.refresh_story_actors(world.taken)
			if current=="sinnoh_221" and vec(coord)==Vector2i(83,13):
				for x in [82,83]:
					if not go(Vector2i(x,17),grid):break
					if world.can_step(Vector2i.UP):report("park open before national dex")
				world.taken.s_national_dex=true
				world.refresh_story_actors(world.taken)
			if current=="sinnoh_route_212_south" and vec(coord)==Vector2i(21,8):
				if not clear_gate(Vector2i(14,16),Vector2i.RIGHT,"cut",grid):break
			if current=="sinnoh_210" and vec(coord)==Vector2i(19,1):
				for has_remedy in [false,true]:
					world.taken.s_secret=has_remedy
					world.refresh_story_actors(world.taken)
					for x in [16,17]:
						if not go(Vector2i(x,44),grid):break
						if world.can_step(Vector2i.UP):report("duck blockade bypass")
				world.taken.s_ducks=true
				world.refresh_story_actors(world.taken)
			if current=="sinnoh_206" and vec(coord)==Vector2i(22,103):
				if not clear_gate(Vector2i(22,115),Vector2i.UP,"cut",grid):break
			if current=="sinnoh_forest" and vec(coord)==Vector2i(75,18):
				if not clear_gate(Vector2i(75,34),Vector2i.UP,"cut",grid):break
			if current=="sinnoh_eterna_forest_outside":
				if vec(coord)==Vector2i(33,49) and not clear_gate(Vector2i(23,55),Vector2i.RIGHT,"cut",grid):break
				if vec(coord)==Vector2i(63,21) and not clear_gate(Vector2i(55,29),Vector2i.UP,"cut",grid):break
			if current=="sinnoh_hearthome" and vec(coord)==Vector2i(57,54):
				if not go(Vector2i(56,54),grid):break
				if world.can_step(Vector2i.RIGHT):report("early exit to Route 209")
				world.taken.s_badge_3=true
				world.refresh_story_actors(world.taken)
			if current=="sinnoh_fight" and vec(coord)==Vector2i(22,6):
				if not go(Vector2i(22,14),grid):break
				if world.can_step(Vector2i.UP):report("early exit to Route 225")
				world.taken.s_national_dex=true
				world.taken.s_fight_area_tag=true
				world.refresh_story_actors(world.taken)
			if current=="sinnoh_eterna" and vec(coord)==Vector2i(17,8):
				# This is an intentional Cut gate. Walk to it before interacting,
				# verify the collision, then replay the successful field action.
				if not clear_gate(Vector2i(17,10),Vector2i.UP,"cut",grid):break
			if not go(vec(coord),grid):break
		if world.player_pos!=origin:go(origin,grid)

	for route in m.get("sea_routes",[]):
		var origin:=vec(route[0])
		world.warp_to(origin)
		world.finish_walk()
		world.surfing=world.is_water(origin)
		if world.is_blocked(origin):report("invalid sailing start "+str(origin))
		var before:=afloat
		for waypoint in route.slice(1):
			if not go(vec(waypoint),grid,true):break
		if afloat==before:report("sailing route missed water")
		if world.player_pos!=origin:go(origin,grid,true)
		ferries+=1

func run()->void:
	var selected:=PackedStringArray()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--street="):selected.append(arg.trim_prefix("--street="))
	db=root.get_node("Data")
	world=Walker.new()
	root.add_child(world)
	world.warp_ready.connect(func(to):emitted=to)
	for pair in [["sinnoh","sinnoh"],["unova","bw"],["unova","b2"],["kalos","kalos"]]:
		var region:String=pair[0]
		era=pair[1]
		if region=="unova":db.set_unova_era(era)
		for mid in db.load_region(region).map_ids:
			if not selected.is_empty() and mid not in selected:continue
			var m:Dictionary=db.load_map(region,mid)
			if m.has("footpaths"):examine(m)
			if m.get("platinum_flower","")=="closed":
				var opened:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://content/platinum_native/flower/%s.json"%m.id))
				preload("res://core/sinnoh_field.gd").populate(opened)
				if opened.has("footpaths"):examine(opened)
	if sections<(7 if selected.is_empty() else selected.size()):report("missing walks")
	print("NATIVE STREETS ", "PASS" if issues.is_empty() else "FAIL",
		" maps=",sections," circuits=",segments," legs=",approaches,
		" walked=",steps," channels=",ferries," surf=",afloat," failures=",issues.size())
	quit(int(not issues.is_empty()))
