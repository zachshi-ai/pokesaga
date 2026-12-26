extends "res://tools/island_route.gd"

var stops:=0
var denied:=0
var cancelled:=0
var sights:=0
var saves:=0

func ride(to:String,mode:int,v:String)->bool:
	var pickup:=vec(world.map_data.bus_stop)
	if not walk(pickup):return false
	var label:="上山去天文台" if to=="alola_hokulani" else "下山到10号道路"
	game._on_action()
	if not choose("我想步行" if mode==0 else label):return false
	if mode<2:
		if world.map_data.id!=current or world.player_pos!=pickup:issue("early transit");return false
		if mode==0:
			if game.panel_open:issue("trap")
			cancelled+=1
		else:
			if game._dialogs.is_empty():issue("no gate message");return false
			game._close_all_dialogs()
			denied+=1
		return true
	current=world.map_data.id
	if current!=to or world.player_pos!=vec(world.map_data.bus_stop) or world.facing!="down":
		issue("bad stop "+str([to,current,world.player_pos]));return false
	if game.held_dir!="" or game.run_held or world.bike:issue("keep moving");return false
	stops+=1
	if not game._persist():issue("save");return false
	var point:Vector2i=world.player_pos
	game._restore_from_save()
	if world.player_pos!=point or world.is_blocked(point):issue("lost at stop");return false
	saves+=1
	if v=="ultra_moon":await photo(current+"-bus")
	travel=flood(PackedByteArray(),{})
	return true

func scope(obj:Dictionary,v:String)->void:
	var at:=vec(obj.at)
	var found:=false
	for d in DIR:
		if not travel.has(at-d):continue
		if not walk(at-d):return
		world.facing=DIR[d]
		world.finish_walk()
		game._on_action()
		found=true
		break
	if not found:issue("blocked telescope");return
	for n in 2:await process_frame
	var lens=game.menu_layer.get_node_or_null("FieldGlass")
	if not lens or lens.points.size()!=2:issue("viewer "+str(at));return
	for j in 2:
		for n in 2:await process_frame
		if lens.index!=j or not lens.lens.is_current() or world.get_meta("lookout_cell")!=vec(lens.points[j]):issue("lens")
		if lens.caption.get_combined_minimum_size().x>lens.size.x-113:issue("text "+str(at))
		if v=="moon":await photo("view"+str(at.x)+"-"+str(j))
		lens.get_node("Next").pressed.emit()
		sights+=1
	game._on_back()
	for n in 2:await process_frame
	if not world.cam.is_current() or world.has_meta("lookout_cell"):issue("camera")

func test(v:String)->void:
	enter("alola_10",{"a_started":true,"a_version":v,"a_starter":722,"a_rotom":true,"a_hala":true,
		"a_water":true,"a_nihilego":false,"a_garden":true})
	if not await ride("alola_hokulani",0,v):return
	if not await ride("alola_hokulani",1,v):return
	world.taken.a_nihilego=true
	if not await ride("alola_hokulani",2,v):return
	if not await encounter("a_hokulani"):return
	if not through("observatory",Vector2i.UP):return
	if not through("hokulani",Vector2i.DOWN):return
	if v in ["sun","ultra_moon"]:await photo("plaza-"+v)
	if not through("center_hokulani",Vector2i.UP):return
	if not through("hokulani",Vector2i.DOWN):return
	if not await ride("alola_10",2,v):return
	if not through("hokulani",Vector2i.UP):return
	for target in [Vector2i(113,147),Vector2i(65,113),Vector2i(104,106),Vector2i(121,86),Vector2i(91,35)]:
		if walk(target) and v=="moon":await photo("trail"+str(target.x))
	for obj in world.map_data.objects:
		if obj.has("lookout"):await scope(obj,v)
	if not walk(Vector2i(78,83)):return
	if not through("10",Vector2i.DOWN):return

func run()->void:
	await begin("alola","sun")
	var f:Dictionary=game._flags().duplicate(true)
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		game.save_data.flags=f.duplicate(true)
		await test(v)
	if transitions!=24 or stops!=8 or saves!=8 or denied!=4 or cancelled!=4 or sights!=32 or retired!=4:issue("coverage")
	print("SUMMIT BUS ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," crossings=",transitions," rides=",stops,
		" denied=",denied," cancelled=",cancelled," actors=",retired," views=",sights," saved=",saves," issues=",problems.size())
	await done()
