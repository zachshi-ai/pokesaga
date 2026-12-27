extends "res://tools/test_unova_tides.gd"
## Try the actual A input at the labelled furniture and make a return trip
## from the street, including the upper rooms in the northern apartments.
var read_count:=0
var duplex:=0
var appearances:=0
var contacts:=0
var gate_desks:=0

func contact(x:int,key:String)->void:
	if not seek(x,6):return
	if not present(x,5,era+"_"+key):return
	world.facing="up"
	world.step_interact()
	if not world.last_event.begins_with("talk:") or world.last_npc.get("unova_side","")!=era+"_"+key:
		report("wrong greeting "+key);return
	world.last_event=""
	world.last_npc={}
	contacts+=1

func room(mid:String,above:=0)->void:
	if not issues.is_empty():return
	var m:Dictionary=db.load_map("unova","unova_"+mid)
	var front:Dictionary=m.warps[0].to
	var pavement:=vec(front.at)
	var street:String=front.map.trim_prefix("unova_")
	load_walk(street,pavement)
	var address:Dictionary=world.warp_at(pavement+Vector2i.UP)
	if address.get("to",{}).get("map","")!=m.id:report("misplaced door "+mid);return
	var landing:=vec(address.to.at)
	leave(Vector2i.UP,mid,landing.x,landing.y)
	if not issues.is_empty():return
	if above:
		if not seek(9,4):return
		leave(Vector2i.RIGHT,zone(above),10,4)
		seek(10,12)
		seek(10,4)
		leave(Vector2i.LEFT,mid,9,4)
		duplex+=1
	else:
		var cases:Array=m.objects.filter(func(o):return o.get("street_notice",false))
		if cases.size()!=1:report("exhibits "+str(cases.size()));return
		var note:Dictionary=cases[0]
		var desk:=vec(note.at)
		if not seek(desk.x,desk.y+1):return
		if world.can_step(Vector2i.UP):report("walked through desk");return
		world.facing="up"
		game._on_action()
		if game._dialogs.is_empty() or not str(game._dialogs[-1].lines).contains(note.text.left(7)):
			report("unreadable detail "+str(desk));return
		game._close_all_dialogs()
		read_count+=1
		if mid==zone(343):
			contact(4,"trade_26" if era=="b2" else "trade_emolga")
			if era=="bw":contact(9,"thunder_link")
		if mid==zone(415):contact(2 if era=="b2" else 9,"appraise" if era=="b2" else "trade_munchlax")
	if not seek(landing.x,landing.y):return
	leave(Vector2i.DOWN,street,pavement.x,pavement.y)

func gate_desk(mid:String,vertical:bool)->void:
	if not issues.is_empty():return
	load_walk(mid,Vector2i(5,4) if vertical else Vector2i(5,5))
	var face:=Vector2i(9,12) if vertical else Vector2i(13,2)
	var side:=mid==zone(375)
	if side:face=Vector2i(8,11)
	var from_tile:=face+(Vector2i.LEFT if side else Vector2i.DOWN)
	if not seek(from_tile.x,from_tile.y):return
	if not world.is_desk(face):report(mid+" no desk");return
	world.facing="right" if side else "up"
	world.step_interact()
	if world.last_npc.get("name","")!="关口值班员":
		report(mid+" unreachable gate post "+str(world.last_event));return
	world.last_event=""
	world.last_npc={}
	game._on_action()
	if game._dialogs.is_empty():report(mid+" silent post");return
	game._close_all_dialogs()
	gate_desks+=1

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_badge_5":true,"u1_ghetsis":true,"u1_memory":false,
		"u1_bridge":true,"u1_surf":true,"u1_light_stone":true,"u1_dragons":true,
		"us_bw_roamer_caught":true,"u2_badge_5":late,"u2_started":late,"u2_undella":late,"u2_champion":late,"u2_frigate_port":late,
		"u2_charles":late,"u2_ghetsis":late,"u2_zinzolin":late,"u2_splicers":late,"u2_flight":late},true)
	db.set_unova_era(era)
	for i in [117,256,257,258,259,260,261,336,343,344,415,416]+([476,477] if late else [106,417]):
		room(zone(i))
	room("opelucid_house",124)
	for i in [125,127,129,134]:room(zone(i),i+1)
	for i in [27,91,92,131,133,318,320,366,369,379]+([447] if late else []):gate_desk(zone(i),false)
	for i in [159,372,375]+([438,453] if late else [90,132]):gate_desk(zone(i),true)
	gate_desk("castelia_gate_north",true)

func portraits()->void:
	var cast=load("res://core/unova_cast.gd")
	var sprite:=Sprite2D.new()
	for i in [20,21,26,31,36,101,111,126,128,129,130,131]:
		var row:Dictionary=JSON.parse_string('{"unova_gfx":%d,"name":"居民"}'%i)
		var identity:String=cast.character(row)
		if identity!=str(i):report("wrong model "+str(i));break
		if cast.COMPANIONS.has(i) and cast.resident(row).name=="居民":report("unnamed partner")
		for face in DIR.values():
			for stride in 3:
				var j:int=cast.pose_index(identity,face,stride)
				cast.draw(sprite,identity,face,stride)
				var sheet:Array=cast.records[identity]
				if sprite.texture.region.position!=Vector2(sheet[0]+j*sheet[2],sheet[1]):report("model collision "+identity)
				if i==31:
					var rect:=sprite.texture.get_image().get_used_rect()
					if rect.size.y<20 or rect.end.y!=32 or j!=cast.DIRECTIONS[face][stride]:report("trainer pose "+face)
				appearances+=1
	sprite.free()

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57])]
	world=game.world
	tour("bw")
	if issues.is_empty():tour("b2")
	portraits()
	Save.clear_test_slot()
	if gate_desks!=33 or read_count!=28 or duplex!=10 or transitions!=96 or contacts!=5 or appearances!=144:report("incomplete visit")
	print("UNOVA HOMES ", "PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" gates=",gate_desks," exhibits=",read_count," upper floors=",duplex," poses=",appearances," visits=",contacts)
	quit(0 if issues.is_empty() else 1)
