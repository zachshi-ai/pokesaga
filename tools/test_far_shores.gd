extends "res://tools/island_route.gd"
## Exercise the actual sign handler, blackout boundary, return gates and version split.
const Field=preload("res://core/alola_field.gd")
const Props=preload("res://core/emerald_field.gd")
const SITES={"ultra_forest":798,"ultra_jungle":794,"ultra_ruin":799,"ultra_plant":796,
	"ultra_crater":797,"ultra_desert":795,"ultra_deep_sea":793,"ultra_space_wilds":0}
var reloads:=0
var visits:=0
var samples:=0
var journals:=0
var grants:=0
var terrain_cells:=0
var arcs:=0

func file_point(id:String,expected:String)->bool:
	var target:Dictionary={}
	for o in world.map_data.objects:
		if o.get("light_survey","")==id:target=o
	if target.is_empty():issue("no record "+id);return false
	var at:=vec(target.at)
	for d in DIR:
		if not travel.has(at-d):continue
		if not walk(at-d):return false
		world.facing=DIR[d]
		world.finish_walk()
		game._on_action()
		var lines:=str(game._last_dialog_lines())
		if not lines.contains(expected):issue(id+" "+lines);return false
		game._close_all_dialogs()
		journals+=1
		return true
	issue("can't read "+id)
	return false

func observe()->void:
	var m:Dictionary=world.map_data
	var route:={}
	var deck:={}
	for o in m.light_groves:
		for sid in o.species:
			if deck.has(sid) or db.species_of(int(sid)).is_empty():issue("species")
			deck[sid]=true
	if deck.size()!=20:issue("table")
	var before:int=game._bag_count("究极球")
	if not file_point("log","竹林"):return
	for y in m.size[1]:
		for x in m.size[0]:
			if not m.physics.grass[y][x]:continue
			var pt:=Vector2i(x,y)
			var k:=0 if x<32 else 1
			if y>=25:k+=2
			var set_here:Array=m.light_groves[k].species.map(func(x):return int(x))
			var group:=Field.habitat(m,world.taken,"walk",pt)
			if group.size()!=5 or group.any(func(r):return r.species not in set_here or r.min!=60 or r.max!=60):
				issue("crossed habitat "+str([pt,group,set_here,world.taken.a_version,world.taken.get("a_ultra_necrozma")]));return
			if not route.has(k) and travel.has(pt):route[k]=pt
			terrain_cells+=1
	for k in [1,0,2,3]:
		if not route.has(k) or not walk(route[k]) or not world.wild_tile_here():issue("empty field "+str(k));return
		if world.taken.a_version=="ultra_sun":await photo("grove"+str(k))
		if not file_point(m.light_groves[k].key,"观测记录"):return
		if k==0:
			game._restore_from_save()
			if not game._flags().get("as_grove_seen_blue",false) or not game._flags().get("as_grove_seen_green",false):issue("forgot data");return
			reloads+=1
			if not file_point("log","沙丘"):return
			if game._bag_count("究极球")!=before:issue("early handout");return
		samples+=1
	if not file_point("log","究极球"):return
	if not game._flags().get("as_grove_survey",false):issue("missing record");return
	game._restore_from_save()
	reloads+=1
	if not file_point("log","存档"):return
	if game._bag_count("究极球")!=before+5:issue("duplicate gift")
	else:grants+=1

func check_lines()->void:
	for f in world.get_children():
		if not f is Props or f.is_queued_for_deletion():continue
		for frames in f.cycles.values():
			if "condenser_" not in frames.front().resource_path:continue
			if frames.size()!=12:issue("incomplete arc")
			arcs+=frames.size()
			return
	issue("no generator")

func trace(v:String)->void:
	game._flags().clear()
	var ultra:=v.begins_with("ultra")
	var sun:=v.ends_with("sun")
	enter("alola_poni_wormhole",{"a_version":v,"a_started":true,"a_starter":722,"a_rotom":true,
		"a_wormhole":true,"a_tower":true,"a_altar":true,"a_dragon":true})
	check_gate("poni_wormhole",true)
	world.taken.a_ultra_necrozma=true
	check_gate("poni_wormhole",not ultra)
	for name in SITES:
		var sid:int=SITES[name]
		var locked:bool=not ultra or (sun and sid in [795,797]) or (not sun and sid in [794,798])
		# The deep sea also has its own story visit in Sun and Moon.
		if ultra or sid!=793:check_gate(name,locked)
		if locked:continue
		world.taken.erase("a_credits")
		if not through(name,Vector2i.UP):return
		if sid:
			var at:=vec(world.map_data.alola_anchors.side1)
			if world._npc_at(at).has("alola_side"):issue("before credits")
			world.taken.a_credits=true
			world.refresh_story_actors(world.taken)
			travel=flood(PackedByteArray(),{})
			if not speak(at,"alola_side","warp"+str(sid)):return
			game._on_action()
			if not choose("离开"):return
			if world._npc_at(at).get("alola_side","")!="warp"+str(sid):issue("lost route")
			if sid==796:check_lines()
			if v=="ultra_sun" or sid in [795,797]:await photo(str(sid))
			visits+=1
		else:await observe()
		if not through("poni_wormhole",Vector2i.UP):return

func run()->void:
	await begin("alola","sun")
	game.save_data.party=[load("res://core/party.gd").make(722,45,[33])]
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		await trace(v)
		if problems:break
	if locks!=38 or transitions!=24 or grants!=2 or journals!=16 or visits!=10 or reloads!=4 or arcs!=24 or samples!=8:issue("coverage")
	print("ULTRA PATHS ","PASS" if problems.is_empty() else "FAIL"," gates=",locks," steps=",steps," trips=",transitions,
		" creatures=",visits," fields=",samples," grass=",terrain_cells," logs=",journals," grants=",grants," arcs=",arcs," reloads=",reloads)
	await done()
