extends "res://tools/field_visit.gd"
## Roster order must never determine who gets a tea stall, lectern or pier.
var Side
var snapshots_checked:=0
var stationary:=0
var reloads:=0
var found:={}
var role_places:={}
var costumes:={}
var directed:={}

func appearance(person:Dictionary)->void:
	var id:String=person.alola_side
	if costumes.has(id):return
	var body:=Sprite2D.new()
	var item:String=person.get("field_prop",person.get("unova_prop",""))
	var named:=preload("res://core/alola_cast.gd").character(person)
	var job:=preload("res://core/field_neighbours.gd").job(person,"alola")
	if item:
		body.texture=preload("res://core/emerald_field.gd").prop_texture(item)
	elif named:
		preload("res://core/alola_cast.gd").draw(body,named,"down")
	elif job:
		for side in ["down","left","up","right"]:
			body.texture=null
			preload("res://core/field_neighbours.gd").face(body,job,side)
			if not body.texture:issue("undrawn "+str([id,job,side]))
		directed[id]=job
	elif person.gfx=="expert_m":issue("generic visitor "+id)
	else:body.texture=preload("res://core/npc_appearance.gd").texture_for(person)
	if not body.texture or body.texture.get_image().get_used_rect().size==Vector2i.ZERO:issue("no art "+id)
	if id=="photo_return" and named!="哈普乌的祖母":issue("different grandmother")
	if id=="lost_trainer" and item!="alola_mon_759":issue("wrong companion")
	if id=="ash_pika" and job!="PIKACHU":issue("wrong valley guide")
	costumes[id]=true
	body.free()

func record(m:Dictionary,f:Dictionary)->Dictionary:
	var actors:Array=Side.roster(m,f,m.npcs)
	snapshots_checked+=1
	var result:={}
	for person in actors:
		if not person.has("alola_side"):continue
		appearance(person)
		var id:String=person.alola_side
		var cell:=vec(person.at)
		if role_places.has(id) and role_places[id]!=cell:issue("mobile role "+id)
		role_places[id]=cell
		if result.values().has(cell):issue("two tasks at "+str(cell))
		result[id]=cell
	return result

func distribution()->void:
	Side=load("res://core/alola_side.gd")
	Side.rows()
	for v in ["sun","moon","ultra_sun","ultra_moon"]:
		for mid in Side.by_map:
			current=mid
			var m:Dictionary=db.load_map("alola",mid)
			var base:={"a_started":true,"a_version":v}
			var lit:=base.duplicate()
			for row in Side.by_map[mid]:
				for req in row.require:lit[req]=true
			for phase in [false,true]:
				lit.a_reverse_world=phase
				var full:=record(m,lit)
				for row in Side.by_map[mid]:
					if Side.eligible(row,lit)!=full.has(row.id):issue("lost role "+str(row.id))
					var single:=base.duplicate()
					for req in row.require:single[req]=true
					single.a_reverse_world=phase
					if not Side.eligible(row,single):continue
					var solo:=record(m,single)
					if not solo.has(row.id):issue("no solo "+row.id)
					else:found[row.id]=true
				for who in full:
					var after:=lit.duplicate()
					after["as_"+who]=true
					var next:=record(m,after)
					for key in next:
						if full.has(key):
							if next[key]!=full[key]:issue("changed place "+key)
							else:stationary+=1
	if found.size()!=Side.rows().size():issue("incomplete placements "+str(found.size()))

func reload_once()->void:
	var pos:Vector2i=world.player_pos
	if not game._persist():issue("save");return
	game._restore_from_save()
	if current!=world.map_data.id or world.player_pos!=pos:issue("moved on reload")
	else:reloads+=1
	travel=flood(PackedByteArray(),{})

func present(id:String)->bool:
	return world.npcs.any(func(n):return n.get("alola_side","")==id)

func address(id:String)->bool:
	var at:Vector2i=role_places[id]
	for d in DIR:
		var tile:Vector2i=at-d
		if not travel.has(tile):continue
		if not stand(tile.x,tile.y,DIR[d]):return false
		world.step_interact()
		if world.last_npc.get("alola_side","")==id:return true
	issue("unreachable "+id)
	return false

func album()->void:
	const BOOK="alola_malie_library_2f"
	enter(BOOK,{"a_starter":722,"a_malie":false})
	if present("photo_book"):issue("too early")
	const TOWN="alola_malie"
	const LOWER="alola_malie_library"
	enter(TOWN,{"a_malie":true,"a_rotom":true})
	if not walk(Vector2i(15,13)):return
	await photo("street")
	if not go_across(Vector2i.UP,LOWER,Vector2i(14,19)):return
	if not walk(Vector2i(11,20)):return
	world.step_interact()
	if world.last_npc.get("name","")!="图书管理员":issue("service desk");return
	await photo("service")
	if not walk(Vector2i(3,5)) or not go_across(Vector2i.UP,BOOK,Vector2i(3,5)):return
	for x in [8,21]:
		if not walk(Vector2i(x,10)):return
		game._on_action()
		if not str(game._last_dialog_lines()).contains("守护神" if x==8 else "太阳"):issue("shelf "+str(x))
		game._close_all_dialogs()
		await photo("stack"+str(x))
	if not walk(Vector2i(8,6)):return
	world.step_interact()
	if world.last_npc.get("alola_side","")!="photo_book":issue("photo missing");return
	await photo("shelf")
	game._on_action()
	if game._bag_count("泛黄的照片")!=1 or present("photo_book"):issue("photo not taken")
	game._close_all_dialogs()
	reload_once()
	if game._bag_count("泛黄的照片")!=1 or present("photo_book"):issue("photo respawn")
	game._on_action()
	if game._bag_count("泛黄的照片")!=1:issue("repeated copy")
	game._close_all_dialogs()
	await photo("after")
	if not walk(Vector2i(3,5)) or not go_across(Vector2i.UP,LOWER,Vector2i(3,5)):return
	if not walk(Vector2i(14,19)) or not go_across(Vector2i.DOWN,TOWN,Vector2i(15,13)):return
	if not walk(Vector2i(25,20)):return
	enter("alola_hapu_home",{"a_flute1":true,"a_machamp":false})
	if present("photo_return"):issue("grandmother still at the gate")
	enter("alola_ancient_path",{"a_machamp":true})
	if present("photo_return"):issue("two grandmothers")
	if not walk(Vector2i(22,22)) or not go_across(Vector2i.UP,"alola_hapu_home",Vector2i(8,11)):return
	if not address("photo_return"):return
	var old:int=game._bag_count("心之鳞片")
	await photo("family")
	game._on_action()
	game._close_all_dialogs()
	reload_once()
	if present("photo_return") or game._bag_count("泛黄的照片")!=0 or game._bag_count("心之鳞片")!=old+1:
		issue("return")
	enter(BOOK,{})
	if present("photo_book"):issue("repeat after handover")

func run()->void:
	await begin("alola","ultra_sun")
	distribution()
	if problems.is_empty():await album()
	if reloads!=2 or transitions!=5:issue("missing saves or doors")
	print("ISLAND CAST ","PASS" if problems.is_empty() else "FAIL"," roles=",found.size()," costumes=",costumes.size()," directional=",directed.size()," rosters=",snapshots_checked,
		" retained=",stationary," doors=",transitions," steps=",steps," saves=",reloads," errors=",problems.size())
	await done()
