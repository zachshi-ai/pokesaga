extends "res://tools/test_fieldcraft.gd"
## Replay old return tickets through arrive(), including the second visit
## with the current revision. A subsequent warp must never remap it again.
var moves:=0
var originals:=0
var crossings:=0
var revised:=0
var water:=0

func probe(m:Dictionary)->void:
	current=m.id
	world.taken={"a_started":true,"a_version":"ultra_moon","g_started":true,"g_water_bike":true}
	world.load_map(m)
	world.finish_walk()
	var seen:={}
	var blocked:={}
	for xy in m.get("street_actors",[]):blocked[vec(xy)]=true
	for pair in m.street_relocations:
		var before:=vec(pair[0])
		var to:=vec(pair[1])
		if before==to:originals+=1
		else:moves+=1
		if seen.has(before) and seen[before]!=to:issue("conflicting exits "+str(pair));continue
		seen[before]=to
		var wet:bool=world.is_water(to)
		world.bike=wet and m.region!="alola"
		if wet:water+=1
		var spot:Vector2i=world.street_landing(before,wet)
		if spot!=to:issue("saved gate "+str([before,to,spot]));continue
		for version in [0,1]:
			var source:Vector2i=before if version==0 else to
			world.arrive({"region":m.region,"map":m.id,"at":[source.x,source.y],
				"return_revision":version,"surf_arrival":wet,"alola_native":true})
			if world.player_pos!=to or blocked.has(to) or not world.warp_at(to).is_empty():
				issue("ticket "+str([source,to,world.player_pos,version]));continue
			if version==0:crossings+=1
			else:revised+=1
		if not DIR.keys().any(func(d):return not blocked.has(to+d) and world.warp_at(to+d).is_empty() and world.can_enter(to+d,d)):
			issue("no onward step "+str([before,to]))

func run()->void:
	db=root.get_node("Data")
	world=Walker.new()
	root.add_child(world)
	for region in ["alola","galar","armor","crown"]:
		for mid in db.load_region(region).map_ids:
			var m:Dictionary=db.load_map(region,mid)
			if m.has("street_relocations"):probe(m)
	if moves<390 or moves+originals!=revised or crossings!=revised:issue("coverage")
	print("LANDINGS ","PASS" if problems.is_empty() else "FAIL"," moved=",moves," retained=",originals,
		" old=",crossings," current=",revised," water=",water," issues=",problems.size())
	world.queue_free()
	quit(int(not problems.is_empty()))
