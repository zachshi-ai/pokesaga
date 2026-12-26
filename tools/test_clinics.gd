extends "res://tools/test_sinnoh_ruins.gd"
## Enter each queue from the public floor. Use A, reply, walk to the
## escalator and go to the next room without replacing the world.
var cures:=0
var stores:=0
var vendors:=0
var computers:=0
var desks:=0

var speaker:=""
var feature:=""

func action(x:int,y:int)->bool:
	if not seek(x,y):return false
	world.facing="up"
	world.last_npc={}
	world.last_obj={}
	world.step_interact()
	speaker=Side.script_of(world.last_npc)
	feature=Side.script_of(world.last_obj)
	world.last_event=""
	game._on_action()
	return true

func pc(x:int,y:int)->void:
	if not action(x,y):return
	var ui=game.menu_layer.get_child(-1)
	if ui==null or ui.get_script()==null or ui.get_script().resource_path!="res://scenes/pc_ui.gd" or feature!="Platinum_StoragePC":
		report("storage terminal at "+str(Vector2i(x,y)))
		return
	ui.closed.emit()
	ui.queue_free()
	if game.panel_open:report("PC still open")
	computers+=1

func visit_counter(x:int,y:int)->void:
	if not action(x,y):return
	if game._dialogs.is_empty() or not speaker.contains("Common_Attendant"):
		report("missing receptionist "+str(x))
	game._close_all_dialogs()
	desks+=1

func cure(x:int,y:int)->void:
	game.save_data.party[0].hp=1
	if not action(x,y):return
	if not game._dialogs.is_empty() and game._dialogs[-1].ask_mode:
		game._dialogs[-1].answered.emit(true)
	game._close_all_dialogs()
	if int(game.save_data.party[0].hp)!=int(game.save_data.party[0].max_hp):
		report("not healed at "+str(Vector2i(x,y)))
	cures+=1

func buy(x:int,y:int)->void:
	var who:Dictionary=world._npc_at(Vector2i(x,y-2))
	if who.is_empty():return
	var script:String=Side.script_of(who)
	if not action(x,y):return
	if game.panel_open!=1 or not Side.data().sellers.has(script) or speaker!=script:
		report("wrong vendor "+script+" panel="+str(game.panel_open)+" catalog="+str(Side.data().sellers.has(script))+" last="+speaker+" dialogs="+str(game._dialogs.size()))
		return
	var shop=game.menu_layer.get_child(-1)
	var prices:=0
	var leave_button
	for btn in shop.find_children("*","Button",true,false):
		if str(btn.text).contains("₽"):prices+=1
		if str(btn.text).contains("离开商店"):leave_button=btn
	if not leave_button or prices==0:
		report("missing stock "+script)
		return
	leave_button.pressed.emit()
	if game.panel_open:report("shop still open")
	vendors+=1

func clinic(id:String)->void:
	var league:=id.begins_with("pokemon_league_north")
	var name:=id.trim_suffix("1f")
	var x:=3
	var y:=12 if league else 10
	var lower:=5 if league else 13
	var b:=14 if league else 10
	load_start(id,10 if league else 8,11)
	cure(4 if league else 8,3 if league else 6)
	pc(8 if league else 12,2 if league else 4)
	if league:
		buy(16,3)
		buy(17,3)
	leave(x,y,Vector2i.LEFT,name+"2f",3,10)
	pc(1,6)
	for i in [3,7,12]:visit_counter(i,6)
	leave(3,10,Vector2i.LEFT,id,x,y)
	leave(lower,b,Vector2i.RIGHT,name+"b1f",13,10)
	pc(15,6)
	for i in [4,8,12]:visit_counter(i,6)
	leave(13,10,Vector2i.RIGHT,id,lower,b)
	seek(11 if league else 8,11 if league else 12)

func run()->void:
	db=root.get_node("Data")
	Side=load("res://core/sinnoh_side.gd")
	Save.use_test_slot()
	game=load("res://scenes/boot.tscn").instantiate()
	root.add_child(game)
	await process_frame
	await preload("regional_start.gd").enter(game,"sinnoh")
	game._close_all_dialogs()
	world=game.world
	era="sinnoh"
	world.taken=game._flags()
	game._flags().s_started=true
	var members:=load("res://core/party.gd")
	game.save_data.js_repel=1000
	game.save_data.party=members.compact([members.make(392,82,[53,249,70,431]),members.make(395,79,[57,127,432])])
	game._flags().merge({"s_waterfall":true,"s_bike":true,"s_surf":true},true)
	for i in range(1,9):
		game._flags()["s_badge_"+str(i)]=true
		game._flags()["s_hm_"+str(i)]=true
	game._give_item("自行车",1,"key")
	game._flags().merge(load("res://core/platinum_door_audit.gd").completed_field(),true)
	for mid in db.load_region("sinnoh").map_ids:
		if not issues.is_empty():break
		var name:=str(mid).trim_prefix("sinnoh_")
		if name.ends_with("_pokecenter_1f"):clinic(name)
		elif name.ends_with("_mart"):
			load_start(name,3,10)
			buy(3,7)
			buy(2,7)
			seek(3,11)
			stores+=1
		else:continue
		await process_frame
	if issues.is_empty() and [cures,computers,desks,stores,vendors,transitions]!=[18,54,108,13,25,72]:report("incomplete survey")
	print("SINNOH CLINICS ","PASS" if issues.is_empty() else "FAIL"," cures=",cures," PCs=",computers," desks=",desks," stores=",stores," registers=",vendors," crossings=",transitions," steps=",steps)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
