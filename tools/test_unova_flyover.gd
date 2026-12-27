extends "res://tools/test_unova_tides.gd"
## Walk from the gate to each address, through both underpasses, out
## onto the desert and back. Verify all four walls, the cutaway and
## persistence halfway through each vault in each period.
const Span=preload("res://core/unova_viaduct.gd")
var walls:=0
var views:=0
var rooms:=0
var upper_floors:=0

func inspect_notice()->void:
	var notes:Array=world.objects.filter(func(o):return o.get("street_notice",false))
	if notes.is_empty():report("missing note");return
	var desk:=vec(notes[0].at)
	if not seek(desk.x,desk.y+1):return
	world.facing="up"
	game._on_action()
	if game._dialogs.is_empty() or not str(game._dialogs[-1].lines).contains(str(notes[0].text).left(6)):
		report("unreadable note at "+str(desk));return
	game._close_all_dialogs()

func lens(active:bool)->void:
	if not issues.is_empty():return
	var deck
	for layer in world.get_children():
		if layer.is_queued_for_deletion():continue
		for n in layer.get_children():
			if n is Span:deck=n
	if not deck:report("no raised deck");return
	deck._process(.1)
	if active:
		if deck.open!=1.0 or deck.left>=world.player_pos.x*16 or deck.right<=world.player_pos.x*16:
			report("hidden path at "+str(world.player_pos))
		var a:Vector2=deck.sliding[0][0].position
		var b:Vector2=deck.sliding[-1][0].position
		deck._process(.2)
		if deck.sliding[0][0].position.x<=a.x or deck.sliding[-1][0].position.x>=b.x:report("stopped traffic")
	elif deck.open!=0.:report("disappearing bridge")
	views+=1

func vault(lo:int,hi:int)->void:
	for y in [49,44,39]:
		for x in [lo,hi]:
			if not seek(x,y):return
			if world.step(Vector2i.LEFT if x==lo else Vector2i.RIGHT):report("entered traffic");return
			walls+=1
		if y==44:
			if not seek(lo+2,44):return
			lens(true)
			await preload("walk_photo.gd").save(self,era+"-vault-"+str(lo))
			resume()
			lens(true)
	seek(lo+1,35)
	lens(false)
	await preload("walk_photo.gd").save(self,era+"-north-"+str(lo))

func visit_house(x:int,y:int,face:Vector2i,id:int,inside:int)->void:
	if not seek(x,y):return
	leave(face,zone(id),inside,9)
	if not seek(inside,8):return
	if era=="b2" and id in [327,520,522,524]:
		inspect_notice()
		if not seek(7,2):return
		leave(Vector2i.RIGHT,zone(519 if id==327 else id+1),11,2)
		inspect_notice()
		if id==520:
			seek(3,5)
			if not world._npc_at(Vector2i(7,6)).get("room_partner",false):report("absent partner")
		if not seek(11,2):return
		leave(Vector2i.LEFT,zone(id),7,2)
		upper_floors+=1
	seek(inside,9)
	leave(Vector2i.DOWN,"4",x,y)
	rooms+=1

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_badge_3":true,"u1_ghetsis":true,
		"u2_started":late,"u2_badge_3":late,"u2_colress":late,"u2_champion":late},true)
	db.set_unova_era(era)
	load_walk("castelia_gate_north",Vector2i(4,2))
	leave(Vector2i.UP,"4",45,118)
	if late:
		visit_house(49,87,Vector2i.RIGHT,327,6)
		visit_house(49,78,Vector2i.RIGHT,520,6)
		visit_house(43,68,Vector2i.LEFT,522,6)
		visit_house(49,57,Vector2i.RIGHT,524,6)
	else:visit_house(38,98,Vector2i.UP,327,4)
	seek(46,54)
	lens(false)
	await preload("walk_photo.gd").save(self,era+"-crossing")
	await vault(43 if late else 40,49 if late else 46)
	if late:
		seek(45,11)
		leave(Vector2i.UP,zone(490),11,77)
		leave(Vector2i.DOWN,"4",45,11)
	else:
		await preload("walk_photo.gd").save(self,era+"-stop")
		seek(45,10)
		leave(Vector2i.UP,zone(90),4,13)
		leave(Vector2i.DOWN,"4",45,10)
	seek(44 if late else 42,43)
	seek(18,55)
	visit_house(10,57,Vector2i.UP,328,3)
	await vault(15,19)
	for i in 5:
		if not seek(15+i,32):return
		arrival(Vector2i.UP,"desert",47+i,31,false)
		arrival(Vector2i.DOWN,"4",15+i,32,false)
		shore_checks+=1
	seek(18,42)
	seek(16,54)
	seek(45,118)
	leave(Vector2i.DOWN,"castelia_gate_north",4,2)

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
	await tour("bw")
	if issues.is_empty():await tour("b2")
	Save.clear_test_slot()
	if walls!=24 or views!=14 or restores!=4 or rooms!=7 or upper_floors!=4 or transitions!=50 or shore_checks!=10:
		report("incomplete circuit")
	print("UNOVA FLYOVER ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transfers=",transitions,
		" doors=",rooms," upper=",upper_floors," side walls=",walls," cutaways=",views," saves=",restores," desert=",shore_checks)
	quit(0 if issues.is_empty() else 1)
