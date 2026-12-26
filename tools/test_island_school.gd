extends "res://tools/island_visit.gd"
## Bedroom atlas, early storage rules, campus access and every student.
var staff:=0
var screens:=0
var locked:=0
var readouts:=0
var saves:=0

func panel(where:Vector2i,script:String,tag:String)->void:
	if not walk(where):return
	game._on_action()
	await process_frame
	if not game.menu_layer.get_child_count():issue("missing "+script);return
	var ui=game.menu_layer.get_child(-1)
	if not ui.get_script() or not ui.get_script().resource_path.ends_with(script+".gd"):
		issue("wrong panel "+script)
		return
	if tag!="":await photo(tag)
	ui.closed.emit()
	ui.queue_free()
	await process_frame
	if game.panel_open:issue("open "+script)
	else:screens+=1

func stay()->void:
	var tile:Vector2i=world.player_pos
	if not game._persist():issue("unable to save");return
	game._restore_from_save()
	if world.map_data.id!=current or world.player_pos!=tile:issue("reload "+str(tile))
	else:saves+=1
	travel=flood(PackedByteArray(),{})

func morning()->void:
	enter("alola_home",{"a_started":true,"a_version":"ultra_sun","a_starter":0})
	if world.player_pos!=Vector2i(8,7):issue("wake position")
	await photo("wake")
	await panel(Vector2i(7,4),"world_atlas","atlas")
	if walk(Vector2i(5,4)):
		game._on_action()
		if str(game._last_dialog_lines()).contains("阿罗拉伙伴"):locked+=1
		else:issue("storage before starter")
		game._close_all_dialogs()
	world.taken.a_starter=722
	world.taken.a_festival=true
	await panel(Vector2i(5,4),"pc_ui","storage")
	if not through("home_1f",Vector2i.UP):return
	if world.player_pos!=Vector2i(4,6):issue("stairs")
	await photo("family")
	if not through("home",Vector2i.UP):return
	stay()
	if not through("home_1f",Vector2i.UP):return
	if not through("hauoli_outskirts",Vector2i.DOWN):return
	await photo("home")
	if walk(Vector2i(64,57)):await photo("lab")
	if not through("lab",Vector2i.UP):return
	await panel(Vector2i(13,4),"pc_ui","")
	if walk(Vector2i(11,9)):await photo("tank")
	if not through("hauoli_outskirts",Vector2i.DOWN):return
	stay()
	if walk(Vector2i(35,33)):await photo("outside")
	if not through("school",Vector2i.UP):return
	if walk(Vector2i(48,88)):await photo("gate")
	if walk(Vector2i(48,79)):await photo("court")
	for spot in [Vector2i(24,72),Vector2i(50,65),Vector2i(64,63),Vector2i(83,44),
			Vector2i(68,36),Vector2i(39,36),Vector2i(37,15),Vector2i(65,17)]:
		if walk(spot):await photo("building"+str(spot.x))
	stay()
	if not through("hauoli_outskirts",Vector2i.DOWN):return
	if not through("hauoli_beachfront",Vector2i.LEFT):return
	if not through("hauoli_outskirts",Vector2i.RIGHT):return
	if not through("home_1f",Vector2i.UP):return
	through("home",Vector2i.UP)

func daytime(v:String)->void:
	var flags:={"a_version":v,"a_starter":722,"a_school_intro":false,"a_home":true,"a_festival":true,
			"a_school":false,"a_rotom":true}
	for id in ["a_school_intro","a_student_athlete","a_student_joey","a_student_mia","a_student_joseph","a_school"]:
		for name in ["athlete","joey","mia","joseph"]:
			var key:String="a_student_"+name
			if not flags.has(key):flags[key]=false
		enter("alola_school",flags)
		var m:Dictionary=world.map_data
		var pose:Array=m.alola_staging[id][0]
		var at:=vec(m.alola_anchors[pose[0]])
		if world._npc_at(at).get("facing","")!=pose[1]:issue("facing "+id)
		if speak(at,"role",id):staff+=1
		if v=="sun":
			await photo(id)
		flags[id]=true
		if id=="a_student_joey" and world.npcs.any(func(n):return n.get("role","")=="a_student_joseph"):
			issue("final student early")
	enter("alola_school",flags)
	for o in world.map_data.objects:
		if not o.get("reading",false):continue
		var at:=vec(o.at)
		if not walk(at+Vector2i.DOWN):continue
		world.step_interact()
		if world.last_obj.get("kind","")!="sign":issue("missing text "+str(at))
		else:readouts+=1

func run()->void:
	await begin("alola","ultra_sun")
	await morning()
	for v in ["sun","moon","ultra_sun","ultra_moon"]:await daytime(v)
	if screens!=3 or locked!=1 or staff!=24 or transitions!=12 or saves!=3 or readouts!=16:issue("coverage")
	print("ISLAND SCHOOL ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," trips=",transitions,
		" screens=",screens," lock=",locked," staff=",staff," panels=",readouts," saves=",saves," issues=",problems.size())
	await done()
