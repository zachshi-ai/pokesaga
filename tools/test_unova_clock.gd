extends "res://tools/test_unova_mall.gd"
## Shop on the east and north sides, read the service plaques, and
## inspect the escapement again after reloading in the public aisle.
var seconds:=0
var ticks:=0

func pendulum()->void:
	if not seek(13,20):return
	var field
	for n in world.get_children():
		if n.get_script()==preload("res://core/emerald_field.gd") and not n.is_queued_for_deletion():field=n
	if not field:report("no field");return
	field._process(0.0)
	if field.animated.size()!=1:report("no pendulum");return
	var prop:Sprite2D=field.animated.keys()[0]
	var clips:={}
	var frame:Texture2D=prop.texture
	for i in 16:
		field._process(.125)
		if not prop.visible or prop.position!=Vector2(177,191):report("clock moved");return
		clips[prop.texture.resource_path]=true
		ticks+=1
	if clips.size()!=16 or prop.texture!=frame:report("clock stopped");return
	seconds+=2

func tour(period:String)->void:
	era=period
	var late:=era=="b2"
	game._flags().merge({"u1_started":true,"u1_ghetsis":true,"u1_memory":false,
		"u2_started":late,"u2_champion":late},true)
	db.set_unova_era(era)
	world.taken=game._flags()
	current="unova_black_city"
	world.load_map(db.load_map("unova",current))
	world.refresh_story_actors(game._flags())
	var door:=43 if late else 39
	world.warp_to(Vector2i(27,door))
	world.finish_walk()
	leave(Vector2i.UP,zone(5),13,23)
	pedestal()
	label_at(5,14,"right","钟表修理处")
	for ball in ["TIMER_BALL","QUICK_BALL","DUSK_BALL"]:
		if late:buy(8,6,ball,"up",false)
		else:buy(24,13,ball,"right",false)
		if not issues.is_empty():return
	seek(23,16)
	pendulum()
	seek(13,23)
	leave(Vector2i.DOWN,"black_city",27,door)

func label_at(x:int,y:int,face:String,text:String)->void:
	if not seek(x,y):return
	world.facing=face
	game._on_action()
	if game._dialogs.is_empty() or not str(game._dialogs[-1].lines).contains(text):
		report("missing clock plaque "+text)
	else:signs+=1
	game._close_all_dialogs()

func pedestal()->void:
	pendulum()
	if world.step(Vector2i.UP):report("walked through clock")
	if era=="bw":
		world.facing="up"
		world.step_interact()
		if world.last_npc.get("name","")!="店员":report("lost desk clerk")
	label_at(15,20,"up","铜片")

func run()->void:
	db=root.get_node("Data")
	Field=load("res://core/unova_field.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"unova")
	game._close_all_dialogs()
	game.save_data.party=[load("res://core/party.gd").make(130,55,[33,57,127])]
	game.save_data.money=500000
	world=game.world
	tour("bw")
	if issues.is_empty():tour("b2")
	Save.clear_test_slot()
	if purchases!=6 or signs!=4 or seconds!=8 or ticks!=64 or restores!=6 or transitions!=4:report("incomplete")
	print("UNOVA CLOCK ","PASS" if issues.is_empty() else "FAIL"," steps=",steps," transitions=",transitions,
		" purchases=",purchases," signs=",signs," seconds=",seconds," ticks=",ticks," saves=",restores)
	quit(0 if issues.is_empty() else 1)
