extends "res://tools/audit_ds_fields.gd"
## Every corrected step, with live collision, accelerated movement and the
## actual return signal. No relocation at the receiving end.
var errors: Array=[]
var transfers:=0
var checks:=0
var directed:=0

func attempt(mid,w):
	var status=gate(w)
	if status!="pass":return status
	var goal=point(arrival.at)
	var door=point(arrival.arrival_from)
	if abs(goal.x-door.x)+abs(goal.y-door.y)!=1:return "distant door"
	var next_map=db.load_map(arrival.region,arrival.map)
	world.load_map(next_map)
	world.arrive(arrival)
	arrival={}
	if world.render_pos!=Vector2(door) or not world.walking:return "not at sill"
	if world.step(door-goal):return "interrupted on arrival"
	world.tick_walk(1.)
	if not arrival.is_empty() or world.walking or world.player_pos!=goal or world.render_pos!=Vector2(goal):return "animation"
	if not land(goal) or not world.warp_at(goal).is_empty() or not world._npc_at(goal).is_empty():return "occupied at "+str(goal)
	if world._dir_vec()!=goal-door:return "facing"
	var back=world.warp_at(door)
	if back.get("to",{}).get("map","")!=mid:return "return address"
	if not move(door-goal):return "exit refused"
	if arrival.get("map","")!=mid or point(arrival.at)!=point(back.to.at):return "wrong return"
	world.load_map(db.load_map(arrival.region,arrival.map))
	world.arrive(arrival)
	if world.walking:world.tick_walk(1.)
	if world.player_pos!=point(back.to.at) or not land(world.player_pos):return "return occupied "+str(world.player_pos)
	transfers+=2
	return ""

func stairs():
	world.taken={"s_started":true,"s_lucian":true}
	world.load_map(db.load_map("sinnoh","sinnoh_pokemon_league_elevator_to_champion_room"))
	var w=world.map_data.warps.filter(func(t):return t.to.map.ends_with("_champion_room"))[0]
	if gate(w)!="pass":errors.append("champion approach");return
	var camp=load("res://core/sinnoh_campaign.gd")
	world.load_map(db.load_map("sinnoh",arrival.map))
	world.arrive(arrival)
	for j in 6:
		if not move(Vector2i.UP) or world.player_pos!=Vector2i(8,17-j):errors.append("climb "+str(j));return
		directed+=1
	if world.step(Vector2i.UP):errors.append("walked through champion");return
	for j in 6:
		if not move(Vector2i.DOWN):errors.append("return from champion");return
		directed+=1
	if not arrival.get("map","").ends_with("_elevator_to_champion_room"):errors.append("return to elevator")
	if camp.gate(arrival,world.taken,world.map_data)=="":errors.append("league rear gate unlocked")
	var onward=world.map_data.warps[0].to
	if camp.gate(onward,world.taken,world.map_data)=="":errors.append("entered hall before battle")
	world.taken.s_cynthia=true
	if camp.gate(onward,world.taken,world.map_data)!="":errors.append("blocked after champion")

func run():
	db=root.get_node("Data")
	world=Walker.new()
	root.add_child(world)
	world.warp_ready.connect(func(to):arrival=to)
	for period in ["platinum","bw","b2"]:
		var rid=SETS[period][0]
		if rid=="unova":db.set_unova_era(period)
		var n=0
		for f in DirAccess.get_files_at("res://content/"+SETS[period][1]):
			if f.get_extension()!="json":continue
			var mid=f.get_basename()
			var map=db.load_map(rid,mid)
			for w in map.get("warps",[]):
				if not w.get("settled",false):continue
				for fast in [true,false]:
					world.taken={"s_started":true,"s_badge_1":true,"u1_started":true,"u2_started":period=="b2"}
					# Reproduce the state in which this edition of the
					# lake can lead into the room. Validate the actual return.
					for key in w.to.get("unova_requires",[]):world.taken[key]=true
					if mid=="unova_bw_zone_233":world.taken.u1_frozen_spring=true
					# All four decks share the same cabin. Approach only from
					# the berth where the ship is moored at this point in the story.
					match mid:
						"unova_frigate_seaside":world.taken.u2_mchn=true
						"unova_frigate_giant":world.taken.u2_ship_ice=true
						"unova_frigate_p2":world.taken.u2_champion=true
					world.load_map(map)
					world.running=fast
					var issue=attempt(mid,w)
					if issue!="":errors.append([mid,w.at,w.to.map,w.to.at,issue])
					checks+=1
				n+=1
		print(period," landings=",n)
		if n<{"platinum":82,"bw":136,"b2":166}[period]:errors.append(period+" missing routes")
	stairs()
	if not errors.is_empty():print(errors.slice(0,14))
	print("DS STEP RETURNS ", "PASS" if errors.is_empty() else "FAIL"," walks=",checks," transfers=",transfers," stairs=",directed," failed=",errors.size())
	quit(0 if errors.is_empty() else 1)
