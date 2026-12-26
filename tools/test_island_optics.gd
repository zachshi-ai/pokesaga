extends "res://tools/field_visit.gd"
const Clock=preload("res://core/island_clock.gd")
var studio
var cams:=0
var albums:=0
var times:=0
var files:Array[String]=[]

func settle()->void:
	for i in 3:await process_frame

func open(mid:String,xy:Vector2i,v:String,other:=false)->bool:
	enter("alola_"+mid,{"a_version":v,"a_started":true,"a_reverse_world":other})
	if not walk(xy):return false
	await settle()
	return true

func visit_clock(v:String,reverse:bool)->void:
	if not await open("heahea",Vector2i(46,25),v,reverse):return
	var hands=world.find_child("IslandClock",true,false)
	var raw:=Time.get_time_dict_from_system()
	var expected:=(int(raw.hour)+(12 if v.ends_with("moon")!=reverse else 0))%24
	if hands==null or hands.h!=expected or hands.m!=int(raw.minute):issue("hands "+v);return
	var reading:=Clock.read(game._flags())
	if not reverse:await photo("clock-"+v)
	game._on_action()
	await settle()
	if not str(game._last_dialog_lines()).contains(reading.substr(0,10)):issue("wrong clock "+reading)
	game._close_all_dialogs()
	await settle()
	times+=1

func observe(mid:String,at:Vector2i,v:String,n:int,tag:String)->void:
	if not await open(mid,at,v):return
	var original:Dictionary=game._flags().duplicate(true)
	await photo(tag)
	game._on_action()
	await settle()
	var lens=game.menu_layer.get_node_or_null("FieldGlass")
	if lens==null or lens.points.size()!=n:issue("viewer");return
	for i in n:
		await settle()
		var tile:=vec(lens.points[i])
		if lens.index!=i or not lens.lens.is_current() or world.get_meta("lookout_cell")!=tile:issue("camera")
		if lens.caption.get_combined_minimum_size().x>lens.size.x-113:issue("caption "+tag+str(i))
		await photo(tag+str(i))
		lens.get_node("Next").pressed.emit()
		cams+=1
	lens.get_node("Previous").pressed.emit()
	if lens.index!=n-1:issue("return")
	game._on_back()
	await settle()
	if not world.cam.is_current() or world.has_meta("lookout_cell") or original!=game._flags() or world.player_pos!=at:issue("changed on look")
	if game._bag_count("阿罗拉相册"):issue("early album")

func capture()->void:
	if not await open("konikoni",Vector2i(40,27),"ultra_moon"):return
	game._on_action()
	await settle()
	if not choose("和伙伴合照"):return
	await settle()
	var mon:Dictionary=game.save_data.party[0]
	if not choose("%s Lv.%d"%[mon.name,mon.level]):return
	await settle()
	var ui=game.menu_layer.get_children().back()
	if ui.get_script()!=studio:issue("no studio");return
	var pos:=0
	for bg in studio.STREETS:
		if not choose("背景"):return
		await settle()
		if not choose(bg):return
		await settle()
		if ui.bg!=bg or ui.picture.get_size()!=studio.SIZE:issue("backdrop "+bg)
		await photo("scene"+str(pos))
		if not choose("拍照"):return
		await settle()
		var rec:Dictionary=game.save_data.alola_photos[pos]
		var path:String=studio.FILES+rec.file
		files.append(path)
		if rec.bg!=bg or Image.load_from_file(path).get_data()!=ui.picture.get_data():issue("persist "+bg)
		pos+=1
	if not choose("返回"):return
	await settle()
	game._restore_from_save()
	await settle()
	if world.player_pos!=Vector2i(40,27) or game._bag_count("阿罗拉相册")!=1:issue("lost camera")
	game._on_action()
	await settle()
	if not choose("翻看相册"):return
	await settle()
	for i in 3:
		var viewer=game.menu_layer.get_children().back()
		if viewer.index!=2-i or viewer.picture.get_data()!=Image.load_from_file(files[2-i]).get_data():issue("album page")
		choose("上一张")
		await settle()
		albums+=1
	choose("返回")
	await settle()

func run()->void:
	await begin("alola","ultra_sun")
	studio=load("res://scenes/alola_photo_studio.gd")
	game.save_data.party=[load("res://core/party.gd").make(722,15,[33,45])]
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		for reverse in [false,true]:await visit_clock(v,reverse)
	await observe("malie_cape",Vector2i(38,9),"moon",3,"cape")
	await observe("8",Vector2i(21,103),"sun",4,"telescope")
	await observe("konikoni",Vector2i(24,12),"ultra_sun",3,"tower")
	await observe("konikoni",Vector2i(40,27),"moon",3,"camera")
	await observe("poni_coast",Vector2i(33,21),"sun",4,"breakers")
	await capture()
	for path in files:DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	if times!=8 or albums!=3 or cams!=17:issue("incomplete")
	print("ISLAND OPTICS ","PASS" if problems.is_empty() else "FAIL"," steps=",steps," clocks=",times,
		" views=",cams," albums=",albums," issues=",problems.size())
	await done()
