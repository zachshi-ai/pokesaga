extends "res://tools/test_sinnoh_ruins.gd"
## Test roadside facilities via the same A button and the actual choice UI.
var naps:=0
var lists:=0
var prices:=0

func interact(x:int,y:int,facing:String)->bool:
	if not seek(x,y):return false
	world.facing=facing
	game._on_action()
	return true

func rest(x:int,y:int,face:String)->void:
	for decide in [false,true]:
		if not issues.is_empty():return
		var mon:Dictionary=game.save_data.party[0]
		mon.hp=1
		mon.pp[0]=0
		mon.status="poison"
		if not interact(x,y,face):return
		if game._dialogs.is_empty() or not game._dialogs[-1].ask_mode:
			report("no shelter choice "+str(Vector2i(x,y)))
			return
		game._dialogs[-1]._pick(decide)
		game._close_all_dialogs()
		mon=game.save_data.party[0]
		if decide:
			if int(mon.hp)!=int(mon.max_hp) or mon.has("status") or int(mon.pp[0])<1:report("incomplete rest")
			if Save.load_game().party[0].hp!=mon.max_hp:report("rest did not persist")
			naps+=1
		elif int(mon.hp)!=1 or not mon.has("status") or mon.pp[0]>0:report("rested despite cancelling")

func item()->void:
	var name:String=Side.item_name("ICICLE_PLATE")
	var before:int=game._bag_count(name)
	game._flags().s_verity_mars=true
	game._flags().erase("s_hm_8")
	load_start("217",5,56)
	crossing(Vector2i.UP,"route_217_west_house",4,8)
	if not interact(4,6,"up"):return
	game._close_all_dialogs()
	if game._bag_count(name)!=before:report("received plate before HM")
	leave(4,8,Vector2i.DOWN,"217",5,56)
	take(8,50,Vector2i.UP,"HM08")
	leave(5,56,Vector2i.UP,"route_217_west_house",4,8)
	for i in 2:
		if not interact(4,6,"up"):return
		game._close_all_dialogs()
		if game._bag_count(name)!=before+1 or not Save.load_game().flags.get("s_icicle_plate",false):
			report("wrong reward or count")
	leave(4,8,Vector2i.DOWN,"217",5,56)

func read(name:String,area:String)->void:
	load_start(name,4,8)
	if not interact(4,3,"up"):return
	if game.panel_open!=1:report("price board offline");return
	var content=game.menu_layer.get_child(-1)
	var cancel
	var total:=0
	for b in content.find_children("*","Button",true,false):
		if b.text.contains("收起"):cancel=b
		elif b.text.contains("/"):total+=1
	var expected:int=Side.data().tutors.values().filter(func(n):return n.location==area).size()
	if not cancel or total==0 or total!=expected:
		report("wrong price board "+str(total)+"/"+str(expected))
		return
	cancel.pressed.emit()
	if game.panel_open!=0:report("board stuck")
	lists+=1
	prices+=total
	seek(4,8)

func fruit()->void:
	load_start("route_208_house",4,8)
	var total:=func():
		var n:=0
		for row in game.bag_items:
			if row.category=="berry":n+=int(row.count)
		return n
	var initial:int=total.call()
	for i in 2:
		if not interact(5,6,"up"):return
		game._close_all_dialogs()
		if total.call()!=initial+1 or Save.load_game().flags.get("s_berry_visit","")!=Time.get_date_string_from_system():report("daily trees")
	if not interact(4,7,"up"):return
	if game._dialogs.is_empty():report("no book")
	game._close_all_dialogs()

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
	load_start("route_205_house",4,8)
	rest(6,6,"up")
	rest(8,5,"up")
	load_start("route_216_house",4,8)
	rest(7,6,"right")
	rest(8,8,"up")
	load_start("route_227_house",4,8)
	rest(3,4,"down")
	rest(6,6,"right")
	item()
	fruit()
	read("route_212_house","ROUTE_212")
	read("snowpoint_city_east_house","SNOWPOINT_CITY")
	read("survival_area_north_house","SURVIVAL_AREA")
	if issues.is_empty() and (naps!=6 or lists!=3 or prices!=Side.data().tutors.size() or transitions!=4):report("coverage")
	print("SINNOH SHELTERS ","PASS" if issues.is_empty() else "FAIL"," rest=",naps," cancelled=",naps," boards=",lists," prices=",prices," items=",finds," steps=",steps," doors=",transitions)
	Save.clear_test_slot()
	game.queue_free()
	await process_frame
	quit(int(not issues.is_empty()))
