extends "res://tools/field_visit.gd"
var rounds:=0
var towers:=0
var before:=0
var after:=0
var saves:=0

func settle()->void:
	for i in 6:await process_frame

func setup(mid:String,f:Dictionary={})->void:
	enter(mid,{"g_started":true,"g_version":"sword","g_champion":true,"g_water_bike":true,
		"dlc_pass":true,"dlc_clues":true,"dlc_applin":true,"dlc_reins":true}.merged(f,true))
	if mid in ["armor_honey_island","galar_axew_eye","galar_riverbank"]:world.bike=true
	await settle()

func roots(mid:String,path:Array,locked:Vector2i,tag:String)->void:
	await setup(mid)
	for turn in 2:
		for cell in path:
			if not walk(vec(cell)):return
			if world.surfing:issue("crossed water at "+str(cell));return
		if world.can_enter(locked,Vector2i.UP):issue("crossed roots");return
		if turn==0:await photo(tag)
		rounds+=1
		path.reverse()

func tower()->void:
	await setup("galar_watchtower")
	var at:=Vector2i(23,14)
	if not walk(at):return
	await photo("tower")
	game._on_action()
	await settle()
	var lens=game.menu_layer.get_node_or_null("FieldGlass")
	if lens==null or lens.points.size()!=3:issue("tower");return
	for i in 3:
		await settle()
		if not lens.lens.is_current() or lens.index!=i or world.player_pos!=at:issue("view shifted")
		if lens.caption.get_combined_minimum_size().x>lens.size.x-113:issue("caption")
		await photo("tower"+str(i))
		lens.get_node("Next").pressed.emit()
		towers+=1
	game._on_back()
	await settle()
	if not world.cam.is_current() or world.has_meta("lookout_cell"):issue("no return")
	for cell in [[21,11],[16,15],[16,18],[24,19],[27,17],[31,16]]:
		if not walk(vec(cell)):return

func use_relic(mid:String,key:String,token:String,at:Vector2i,panel:Vector2i)->void:
	await setup(mid,{key:false,"dlc_ice":key!="dlc_ice","dlc_rock":key!="dlc_rock","dlc_steel":key!="dlc_steel","dlc_split":false})
	if not walk(at+Vector2i.DOWN):return
	world.step_interact()
	if world.last_npc.get("role","")!=key or world.last_npc.get("field_prop","")!=token:issue("missing "+key);return
	if not ResourceLoader.exists("res://assets/emerald/field/"+token+".png"):issue("token asset");return
	await photo(key)
	before+=1
	if panel!=Vector2i.ZERO:
		if not walk(panel+Vector2i.DOWN):return
		world.step_interact()
		if not world.last_obj.get("reading",false):issue("hidden inscription");return
	world.taken[key]=true
	if key=="dlc_split":world.taken.dlc_last_giant=895
	world.refresh_story_actors(world.taken)
	await settle()
	if world.npcs.any(func(n):return n.get("role","")==key):issue("late actor");return
	if not walk(at):return
	if not game._persist():issue("save")
	game._restore_from_save()
	await settle()
	if world.player_pos!=at or world.npcs.any(func(n):return n.get("role","")==key):issue("late after reload")
	if panel!=Vector2i.ZERO:
		if not walk(panel+Vector2i.DOWN):return
		game._on_action()
		await settle()
		var line:=str(game._last_dialog_lines())
		if line=="[]" or (key=="dlc_split" and not "龙首" in line):issue("record "+line)
		game._close_all_dialogs()
		await settle()
	after+=1
	saves+=1

func river()->void:
	await setup("galar_riverbank")
	for point in [[17,13],[29,13]]:
		var where:=vec(point)
		if not walk(where):return
		if not world.surfing:issue("dry pier edge")
		if world.can_enter(where+Vector2i.RIGHT*(1 if where.x==17 else -1),Vector2i.RIGHT):issue("inside pier")
		await photo("pier"+str(where.x))

func run()->void:
	await begin("galar")
	game._give_bag_item("洛托姆自行车","key")
	await roots("galar_axew_eye",[[23,16],[20,15],[21,14],[23,12],[25,14],[26,15],[23,16]],Vector2i(23,15),"lake")
	await roots("armor_honey_island",[[23,17],[20,14],[22,10],[27,13],[27,16],[23,17]],Vector2i(23,15),"hive")
	await roots("crown_tree",[[20,12],[16,10],[15,7],[20,3],[25,7],[24,10],[20,12]],Vector2i(20,10),"fruit")
	await setup("crown_peak")
	if walk(Vector2i(16,10)):await photo("summit")
	await tower()
	await river()
	await use_relic("crown_tree","dlc_tree","feathers",Vector2i(20,11),Vector2i(19,10))
	await use_relic("armor_honey_island","dlc_honey","comb",Vector2i(23,16),Vector2i(24,15))
	await use_relic("crown_ruins","dlc_split","seal_lock",Vector2i(18,8),Vector2i(17,7))
	for kind in ["rock","iron","ice"]:
		var lock:String={"iron":"bell","rock":"stone","ice":"frost"}[kind]
		await use_relic("crown_"+kind+"_temple","dlc_"+("steel" if kind=="iron" else kind),lock+"_lock",Vector2i(11,5),Vector2i.ZERO)
	if before!=6 or after!=6 or towers!=3 or rounds!=6 or saves!=6:issue("coverage")
	print("TREE PATHS ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," circuits=",rounds,
		" live=",before," retired=",after," reloads=",saves," views=",towers," issues=",problems.size())
	await done()
