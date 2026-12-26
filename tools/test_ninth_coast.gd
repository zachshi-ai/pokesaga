extends "res://tools/field_visit.gd"
## Check the piers, the upgraded bike and an imported Surf user in all three districts.
var shores:=0
var refusals:=0
var rides:=0
var saves:=0
var trainers:=0
const ROAD="galar_9"
const BAY="galar_circhester_bay"
const BIKE="洛托姆自行车"

func move_one(d:Vector2i)->bool:
	if not world.step(d):issue("stuck "+str([world.player_pos,d]));return false
	world.tick_walk(1.)
	steps+=1
	if not passage.is_empty():issue("stray exit");return false
	return true

func test_boundary(mid:String)->void:
	enter(mid,{"g_started":true,"g_version":"sword","g_bridge_yell":true,"g_water_bike":false,
		"g_starter":810,"g_hero_bath":true,"g_badge_1":true,"dlc_pass":true})
	var spot:Vector2i
	var dir:Vector2i
	for here in travel:
		for d in DIR:
			if not world.is_water(here+d) or not world.warp_at(here+d).is_empty():continue
			spot=here
			dir=d
			break
		if dir!=Vector2i.ZERO:break
	if dir==Vector2i.ZERO or not walk(spot):issue("no shore");return
	world.facing=DIR[dir]
	world.finish_walk()
	if not game._party_has_move("SURF"):issue("missing imported move");return
	if game._party_can_move("SURF"):issue("imported Surf available")
	game._on_action()
	await process_frame
	for b in game.menu_layer.find_children("*","Button",true,false):
		if not b.is_visible_in_tree() or b.is_queued_for_deletion():continue
		if b.text=="冲浪" or b.text=="好":
			issue("offered Surf")
			break
	if game.panel_open:game._on_back()
	game._close_all_dialogs()
	await process_frame
	if world.step(dir):issue("entered on foot");return
	else:refusals+=1
	game._use_bag_item(BIKE)
	if not world.bike:issue("land bike missing");return
	if world.step(dir):issue("rode before upgrade");return
	else:refusals+=1
	world.surfing=true
	if world.can_enter(spot+dir,dir):issue("stale Surf flag admitted")
	else:refusals+=1
	world.surfing=false
	world.bike=false
	world.taken.g_water_bike=true
	if world.step(dir):issue("walking on water");return
	else:refusals+=1
	game._on_action()
	await process_frame
	if not choose("返回"):return
	if world.bike or world.surfing or world.player_pos!=spot:issue("cancel")
	await process_frame
	game._on_action()
	await process_frame
	if not choose("骑车下水"):return
	world.tick_walk(1.)
	steps+=1
	if not world.bike or world.player_pos!=spot+dir or not world.surfing:issue("bike refused water");return
	if not move_one(-dir) or world.surfing:issue("dismount");return
	shores+=1

func talk(target:Vector2i)->bool:
	for d in DIR:
		var approach:Vector2i=target-d
		if not travel.has(approach):continue
		if not walk(approach):return false
		world.facing=DIR[d]
		world.finish_walk()
		world.step_interact()
		if world.last_npc.has("at") and vec(world.last_npc.at)==target:return true
	issue("bad address "+str(target))
	return false

func coast()->void:
	enter(ROAD,{"g_started":true,"g_version":"sword","g_bridge_yell":true,"g_water_bike":false,
		"g_starter":810,"g_hero_bath":true,"g_badge_1":true})
	if not talk(Vector2i(17,14)):return
	if world.last_npc.get("role","")!="g_water_bike":issue("wrong doctor");return
	await photo("rescue")
	for n in world.npcs:
		if not n.has("battle"):continue
		var p:=vec(n.at)
		if not talk(p):return
		if n.name.contains("泳者") or n.name.contains("垂钓者"):
			if not DIR.keys().any(func(d):return world.is_water(p+d)):issue("inland "+n.name)
			await photo("jetty"+str(trainers))
		trainers+=1
	if not walk(Vector2i(19,41)):return
	if not go_across(Vector2i.DOWN,BAY,Vector2i(12,1)):return
	if not walk(Vector2i(12,7)):return
	game._use_bag_item(BIKE)
	if world.step(Vector2i.DOWN):issue("crossed too early");return
	await photo("shore")
	load("res://core/galar_later.gd").action(game,{"galar_water_bike":true})
	for v in [1,-1]:
		for j in 7:
			if not move_one(Vector2i(0,v)):return
			if j<6 and not world.surfing:issue("no float")
			if j==3:
				var pt:Vector2i=world.player_pos
				if not game._persist():issue("save");return
				game._restore_from_save()
				if pt!=world.player_pos or not world.surfing or not world.bike:issue("lost on reload");return
				saves+=1
				await photo("cross"+str(v))
		if world.surfing:issue("floats on land")
		rides+=1
	if not walk(Vector2i(12,1)) or not go_across(Vector2i.UP,ROAD,Vector2i(19,41)):return
	if world.npcs.any(func(n):return str(n.get("role","")).begins_with("g_water_bike")):issue("group remained")
	if not walk(Vector2i(17,14)):return
	await photo("clear")

func run()->void:
	await begin("galar")
	game.save_data.party=[load("res://core/party.gd").make(9,52,[57,33])]
	game._give_bag_item(BIKE,"key")
	for k in [BAY,"armor_fields","crown_lake"]:await test_boundary(k)
	await coast()
	if shores!=3 or refusals!=12 or rides!=2 or saves!=2 or trainers!=11:issue("missing leg")
	print("NINTH COAST ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," shores=",shores,
		" denied=",refusals," crossings=",rides," saves=",saves," trainers=",trainers," errors=",problems.size())
	await done()
