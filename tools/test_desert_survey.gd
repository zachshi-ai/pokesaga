extends "res://tools/island_route.gd"
const Field=preload("res://core/alola_field.gd")
const Props=preload("res://core/emerald_field.gd")
var rests:=0
var dunes:=0
var bottles:=0
var quests:=0
var dynamos:=0

func rest_here(v:String)->void:
	for o in world.map_data.objects:
		if not o.get("camp_shelter",false):continue
		var mat:=vec(o.at)+Vector2i.DOWN
		if not walk(mat):return
		var mon:Dictionary=game.save_data.party[0]
		mon.hp=1
		mon.pp[0]=0
		if v=="ultra_sun":await photo("rest"+str(mat.x))
		game._on_action()
		if not choose("离开"):return
		if mon.hp!=1:issue("free heal")
		game._on_action()
		if not choose("休息"):return
		if not str(game._last_dialog_lines()).contains("沙漠"):issue("wrong shelter")
		game._close_all_dialogs()
		game._restore_from_save()
		mon=game.save_data.party[0]
		if world.player_pos!=mat or mon.hp!=mon.max_hp or mon.pp[0]==0:issue("not restored");return
		rests+=1

func drifts(x:int,y:int,v:String)->void:
	if not walk(Vector2i(x,y)):return
	if not world.wild_tile_here() or Field.habitat(world.map_data,world.taken,"walk").is_empty():
		issue("inactive sand");return
	if v=="sun":await photo("drifts"+str(x))
	dunes+=1

func deliver(v:String)->void:
	var pos:=vec(world.map_data.alola_anchors.side7)
	if not v.begins_with("ultra"):
		if world._npc_at(pos).get("alola_side","")=="thirsty":issue("wrong version")
		return
	if not speak(pos,"alola_side","thirsty"):return
	var before: int=game._bag_count("美味之水")
	await photo("hiker"+v)
	game._on_action()
	if not game._flags().get("as_thirsty",false) or game._bag_count("美味之水")!=before-1:
		issue("delivery "+str(game._last_dialog_lines()));return
	game._close_all_dialogs()
	game._restore_from_save()
	if world._npc_at(pos).get("alola_side","")=="thirsty":issue("still thirsty");return
	quests+=1

func hike(v:String)->void:
	enter("alola_12",{"a_started":true,"a_version":v,"a_starter":722,"a_nihilego":true,
		"a_ghost":true,"a_electric":true,"as_lost_trainer":true,"a_mudsdale":false})
	for k in ["blush_mountain","13","haina","haina_100","abundance"]:check_gate(k,true)
	world.taken.a_mudsdale=true
	for k in ["blush_mountain","13","haina","haina_100","abundance"]:check_gate(k,false)
	if not through("blush_mountain",Vector2i.RIGHT):return
	if not walk(Vector2i(43,29)):return
	game._on_action()
	if not str(game._last_dialog_lines()).contains("蒸汽"):issue("plant")
	game._close_all_dialogs()
	for child in world.get_children():
		if not child is Props or child.is_queued_for_deletion():continue
		var seen:={}
		for s in 12:
			child._process(.125)
			for sp in child.animated:
				var key:String=sp.texture.resource_path.get_file()
				if key.begins_with("turbine_"):seen[key]=true
		dynamos+=seen.size()
	if v.ends_with("sun") and walk(Vector2i(44,29)):await photo("power"+v)
	if not walk(Vector2i(58,42)) or not walk(Vector2i(47,66)):return
	if not through("12",Vector2i.LEFT):return
	if not through("13",Vector2i.DOWN):return
	if not through("haina",Vector2i.UP):return
	for mark in [Vector2i(161,53),Vector2i(169,33),Vector2i(201,32),Vector2i(223,13)]:
		if walk(mark):
			if world.wild_tile_here():issue("unsafe trail")
			if v=="ultra_moon":await photo("stone"+str(mark.x))
	if not through("abundance",Vector2i.UP):return
	if not through("haina",Vector2i.DOWN):return
	await drifts(196,46,v)
	if not through("haina_100",Vector2i.RIGHT):return
	await drifts(100,46,v)
	if not walk(Vector2i(44,48)):return
	var before:int=game._bag_count("美味之水")
	game._on_action()
	if game._bag_count("美味之水")!=before+1:issue("no water");return
	game._close_all_dialogs()
	bottles+=1
	for x in [52,118,208,280]:
		if walk(Vector2i(x,{52:36,118:35,208:35,280:20}[x])) and v=="ultra_sun":await photo("rib"+str(x))
	await rest_here(v)
	if not through("haina",Vector2i.LEFT):return
	await rest_here(v)
	await deliver(v)
	if not walk(Vector2i(21,36)):return
	if v=="moon":await photo("hall")
	if not through("13",Vector2i.DOWN):return

func run()->void:
	await begin("alola","sun")
	var f:Dictionary=game._flags().duplicate(true)
	game.save_data.party=[load("res://core/party.gd").make(722,15,[33,45])]
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		game.save_data.flags=f.duplicate(true)
		await hike(v)
	if transitions!=36 or rests!=16 or dynamos!=48 or locks!=40 or quests!=2 or bottles!=4 or dunes!=8:issue("coverage")
	print("DESERT SURVEY ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," crossings=",transitions," rests=",rests,
		" gates=",locks," drinks=",bottles," tasks=",quests," wild=",dunes," fans=",dynamos," issues=",problems.size())
	await done()
