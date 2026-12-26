extends "res://tools/island_route.gd"
## Land/water boundaries, the directional action and the lifetime of a school.
const Ring=preload("res://core/lake_ring.gd")
var saved_on_lake:=0
var frames:=0
var denied:=0
var landed:=0

func swim(slot:String,id:String,v:String)->bool:
	var m:Dictionary=world.map_data
	var start:=vec(m.alola_swims[slot])
	var school:=vec(m.alola_anchors[slot])
	var d:Vector2i=(school-start).sign()
	for step in DIR:
		if not world.is_water(school-step):issue("trivial shore "+slot);return false
	if not walk(start):return false
	world.facing=DIR[d]
	world.finish_walk()
	if v=="sun":await photo(slot+"_dock")
	if slot=="side1":
		game._on_action()
		if world.surfing or world.can_enter(start+d,d) or game._party_can_move("SURF"):
			issue("ride bypassed");return false
		denied+=1
		game._close_all_dialogs()
		world.taken.a_ride_lapras=true
	game._on_action()
	if not choose("好"):return false
	world.tick_walk(1.)
	if world.player_pos!=start+d or not world.surfing:issue("boarding "+slot);return false
	steps+=1
	if not walk(start+d*3):return false
	var here:Vector2i=world.player_pos
	if not game._persist():issue("water save");return false
	game._restore_from_save()
	if not world.surfing or world.player_pos!=here:issue("water restore "+str([here,world.player_pos]));return false
	saved_on_lake+=1
	var npc:Dictionary=world._npc_at(school)
	if npc.get("role","")!=id:issue("where is "+id);return false
	var shadow=world._npc_nodes[world.npcs.find(npc)*2]
	if not shadow.visible or shadow.get_child_count()!=1 or not shadow.get_child(0) is Ring:
		issue("no ripple");return false
	var ring=shadow.get_child(0)
	var seen:={}
	# Sample the centre of the frame, away from floating point step boundaries.
	ring.age=.05
	for n in 12:
		ring._process(.1)
		seen[ring.frame]=true
	frames+=seen.size()
	if not walk(school-d):return false
	world.facing=DIR[d]
	world.finish_walk()
	world.step_interact()
	if not world.surfing or world.last_npc.get("role","")!=id:issue("miss "+id);return false
	await photo(v+"_"+id)
	world.taken[id]=true
	world.refresh_story_actors(world.taken)
	if shadow.visible or not world._npc_at(school).is_empty():issue("ripple left");return false
	if not walk(school) or not walk(start) or world.surfing:issue("return "+slot);return false
	landed+=1
	travel=flood(PackedByteArray(),{})
	return true

func visit(v:String)->void:
	enter("alola_5",{"a_started":true,"a_version":v,"a_starter":722,"a_rotom":true,
		"a_hala":true,"a_sail":true,"a_gladion":true,"a_ride_lapras":false})
	if not through("brooklet",Vector2i.LEFT):return
	if not await encounter("a_brooklet"):return
	check_gate("brooklet_den",true)
	if not await swim("side1","a_splash0",v):return
	check_gate("brooklet_den",true)
	if not await swim("side2","a_splash1",v):return
	check_gate("brooklet_den",false)
	if not through("brooklet_den",Vector2i.DOWN):return
	if not await swim("story","a_water",v):return
	if not through("brooklet",Vector2i.UP):return
	if not through("5",Vector2i.RIGHT):return

func run()->void:
	await begin("alola","sun")
	var f:Dictionary=game._flags().duplicate(true)
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		game.save_data.flags=f.duplicate(true)
		await visit(v)
	if transitions!=16 or saved_on_lake!=12 or landed!=12 or denied!=4 or frames!=144 or locks!=12:issue("coverage")
	print("BROOKLET WALK ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," crossings=",transitions," lakes=",landed,
		" checks=",locks," denied=",denied," reloads=",saved_on_lake," ripple=",frames," issues=",problems.size())
	await done()
